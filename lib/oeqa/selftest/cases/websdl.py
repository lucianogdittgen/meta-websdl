#
# SPDX-License-Identifier: MIT
#
# Checks on what the Kiosk Image contains and when it can be built.
# Run with: oe-selftest -r websdl
#
# oe-selftest refuses a build directory that inherits buildhistory; with a
# distro that does, run it from a build directory whose local.conf has
# INHERIT:remove = "buildhistory".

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
            found.update(os.listdir(rprovides))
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
        self.assertEqual(users['websdl'][6], '/sbin/nologin')

        groups = [l.split(':')[0] for l in self.image_file('/etc/group').splitlines()]
        self.assertIn('websdl', groups, 'no websdl group in /etc/group')

