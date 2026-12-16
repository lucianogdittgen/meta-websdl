#
# SPDX-License-Identifier: MIT
#
# Checks on what the Kiosk Image contains and when it can be built.
# Run with: oe-selftest -r websdl
#
# oe-selftest refuses a build directory that inherits buildhistory or sets
# SANITY_TESTED_DISTROS; with a distro that does, run it from a build
# directory whose local.conf adds INHERIT:remove = "buildhistory" and
# SANITY_TESTED_DISTROS = "".

import os

from oeqa.selftest.case import OESelftestTestCase
from oeqa.utils.commands import bitbake, get_bb_var, get_bb_vars, runCmd

IMAGE = 'websdl-image-kiosk'


class KioskImageContents(OESelftestTestCase):
    """What a built Kiosk Image contains, read from its manifest and rootfs."""

    def build_image(self):
        self.write_config('DISTRO_FEATURES:append = " opengl"\n')
        bitbake(IMAGE)
        bb_vars = get_bb_vars(['DEPLOY_DIR_IMAGE', 'IMAGE_LINK_NAME', 'IMAGE_ROOTFS'], IMAGE)
        manifest = os.path.join(bb_vars['DEPLOY_DIR_IMAGE'],
                                bb_vars['IMAGE_LINK_NAME'] + '.manifest')
        with open(manifest) as f:
            self.installed = {l.split()[0] for l in f if l.strip()}
        self.rootfs = bb_vars['IMAGE_ROOTFS']

    def image_file(self, path):
        with open(os.path.join(self.rootfs, path.lstrip('/'))) as f:
            return f.read()

    def package_names(self, recipe_packages):
        """Map packages to their names in the image (after debian renaming)."""
        result = runCmd('oe-pkgdata-util lookup-pkg %s' % ' '.join(recipe_packages))
        return result.output.split()

    def providers(self, name):
        """Packages that are, or RPROVIDE, the given run-time name."""
        pkgdata = get_bb_var('PKGDATA_DIR')
        rprovides = os.path.join(pkgdata, 'runtime-rprovides', name)
        found = {name}
        if os.path.isdir(rprovides):
            # Entries are package names before renaming; the manifest has them after.
            found.update(self.package_names(os.listdir(rprovides)))
        return found

    def setUp(self):
        super().setUp()
        self.build_image()

    def test_has_launcher_engine_sdl3_and_fonts(self):
        for pkg in self.package_names(['websdl-launcher', 'websdl', 'libsdl3',
                                       'liberation-fonts']):
            self.assertIn(pkg, self.installed, '%s is not in the Kiosk Image' % pkg)

    def test_has_egl_and_gles2_providers(self):
        for name in ['libegl', 'libgles2']:
            self.assertTrue(self.providers(name) & self.installed,
                            'nothing in the Kiosk Image provides %s' % name)

    def test_has_no_display_server_or_package_manager(self):
        forbidden = ('libx11', 'libxcb', 'xserver-', 'libwayland', 'wayland',
                     'weston', 'opkg', 'rpm', 'dnf', 'dpkg', 'apt')
        unwanted = sorted(p for p in self.installed if p.startswith(forbidden))
        self.assertEqual(unwanted, [],
                         'the Kiosk Image has X11, Wayland or package manager packages')

    def test_has_websdl_system_user_and_group(self):
        users = {f[0]: f for f in
                 (l.split(':') for l in self.image_file('/etc/passwd').splitlines())}
        self.assertIn('websdl', users, 'no websdl user in /etc/passwd')
        self.assertTrue(users['websdl'][6].endswith('/nologin'),
                        'the websdl user can log in')

        groups = [l.split(':')[0] for l in self.image_file('/etc/group').splitlines()]
        self.assertIn('websdl', groups, 'no websdl group in /etc/group')


class OpenglBuildGate(OESelftestTestCase):
    """Without the opengl distro feature the Launcher can't draw (ADR 0003),
    so whatever would ship it must fail to build, with a clear message."""

    def assertNeedsOpengl(self, target, skipped=None, extra_config=''):
        """Building target fails because recipe skipped (default: target
        itself) requires the opengl distro feature."""
        self.write_config('DISTRO_FEATURES:remove = "opengl"\n' + extra_config)
        # A dry run: the gate must stop the build before any task runs.
        result = bitbake('-n %s' % target, ignore_status=True)
        self.assertNotEqual(result.status, 0,
                            '%s built without the opengl distro feature' % target)
        # features_check's message, worded either way it words it.
        self.assertRegex(result.output,
                         r"%s was skipped: .*missing required "
                         r"(distro feature|DISTRO_FEATURES).*'opengl'" % (skipped or target))

    def test_kiosk_image_needs_opengl(self):
        self.assertNeedsOpengl(IMAGE)

    def test_launcher_needs_opengl(self):
        self.assertNeedsOpengl('websdl-launcher')

    def test_packagegroup_needs_opengl(self):
        self.assertNeedsOpengl('packagegroup-websdl')

    def test_product_image_with_packagegroup_needs_opengl(self):
        self.assertNeedsOpengl('core-image-minimal', skipped='packagegroup-websdl',
                               extra_config='CORE_IMAGE_EXTRA_INSTALL:append = '
                                            '" packagegroup-websdl"\n')
