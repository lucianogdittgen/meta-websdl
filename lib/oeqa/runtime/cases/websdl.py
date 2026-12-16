#
# SPDX-License-Identifier: MIT
#
# Runtime checks of the Kiosk Image on a device: the Launcher service and
# what it reports. Select with TEST_SUITES += "websdl".

import re
import time

from oeqa.runtime.case import OERuntimeTestCase
from oeqa.core.decorator.depends import OETestDepends
from oeqa.core.decorator.data import skipIfNotDataVar, skipIfNotFeature
from oeqa.runtime.decorator.package import OEHasPackage

SERVICE = 'websdl-launcher'


class LauncherTest(OERuntimeTestCase):

    def run_ok(self, cmd):
        status, output = self.target.run(cmd)
        self.assertEqual(status, 0, '%s failed:\n%s' % (cmd, output))
        return output.strip()

    def main_pid(self):
        """The Launcher's PID once the service is active, or 0 if it isn't."""
        status, output = self.target.run(
            'systemctl show -p MainPID --value %s' % SERVICE)
        return int(output.strip()) if status == 0 and output.strip().isdigit() else 0

    def wait_for_launcher(self, previous_pid=0, timeout=20):
        """Wait until the service runs a Launcher other than previous_pid."""
        deadline = time.time() + timeout
        while time.time() < deadline:
            pid = self.main_pid()
            if pid and pid != previous_pid:
                return pid
            time.sleep(0.5)
        self.fail('the Launcher was not running within %ds:\n%s' % (
            timeout, self.target.run('systemctl status --no-pager %s' % SERVICE)[1]))

    def launcher_log(self, timeout=20):
        """Log of the running service invocation, once it has logged its display."""
        invocation = self.run_ok('systemctl show -p InvocationID --value %s' % SERVICE)
        deadline = time.time() + timeout
        while True:
            log = self.run_ok('journalctl --no-pager -o cat _SYSTEMD_INVOCATION_ID=%s'
                              % invocation)
            if re.search(r'^display ', log, re.M) or time.time() > deadline:
                return log
            time.sleep(0.5)

    def restart_launcher(self):
        previous = self.main_pid()
        self.run_ok('systemctl restart %s' % SERVICE)
        return self.wait_for_launcher(previous_pid=previous)

    def uid_of(self, user):
        return self.run_ok("grep '^%s:' /etc/passwd | cut -d: -f3" % user)

    def gid_of(self, group):
        return self.run_ok("grep '^%s:' /etc/group | cut -d: -f3" % group)

    def active_mode(self, connector):
        """The mode (WxH) the connector is driven at now, from the DRM
        atomic state in debugfs, or None if that isn't available."""
        status, state = self.target.run('cat /sys/kernel/debug/dri/*/state')
        if status != 0:
            return None
        connector_crtc, crtc_modes, block = None, {}, None
        for line in state.splitlines():
            m = re.match(r'(connector|crtc)\[\d+\]: (\S+)', line)
            if m:
                block = m.groups()
            elif block == ('connector', connector):
                m = re.match(r'\s+crtc=(\S+)', line)
                if m:
                    connector_crtc = m.group(1)
            elif block and block[0] == 'crtc':
                m = re.match(r'\s+mode: "([^"]*)"', line)
                if m:
                    crtc_modes[block[1]] = m.group(1)
        return crtc_modes.get(connector_crtc)

    # The other cases depend on this one, so these skips apply to them too.
    @skipIfNotFeature('systemd', 'The Launcher service tests use systemd')
    @skipIfNotDataVar('VIRTUAL-RUNTIME_init_manager', 'systemd',
                      'The Launcher service tests use systemd')
    @OEHasPackage(['websdl-launcher'])
    @OETestDepends(['ssh.SSHTest.test_ssh'])
    def test_launcher_service_enabled_and_active(self):
        self.assertEqual(self.run_ok('systemctl is-enabled %s' % SERVICE), 'enabled')
        self.wait_for_launcher()
        self.assertEqual(self.run_ok('systemctl is-active %s' % SERVICE), 'active')

    @OETestDepends(['websdl.LauncherTest.test_launcher_service_enabled_and_active'])
    def test_launcher_runs_as_websdl(self):
        pid = self.wait_for_launcher()
        status = self.run_ok('cat /proc/%d/status' % pid)
        fields = dict(l.split(':', 1) for l in status.splitlines() if ':' in l)
        uids = set(fields['Uid'].split())
        gids = set(fields['Gid'].split())
        groups = set(fields['Groups'].split())

        self.assertEqual(uids, {self.uid_of('websdl')}, 'the Launcher does not run as websdl')
        self.assertEqual(gids, {self.gid_of('websdl')}, 'the Launcher group is not websdl')
        for group in ['video', 'render', 'input']:
            self.assertIn(self.gid_of(group), groups,
                          'the Launcher is not in the %s group' % group)

    @OETestDepends(['websdl.LauncherTest.test_launcher_service_enabled_and_active'])
    def test_launcher_draws_through_kmsdrm_and_gles2(self):
        self.wait_for_launcher()
        log = self.launcher_log()
        self.assertRegex(log, r'video driver kmsdrm, renderer opengles2',
                         'the Launcher does not draw through KMS/DRM and GLES2')

        m = re.search(r'^display (\S+): (\d+)x(\d+) @ [\d.]+ Hz, output (\d+)x(\d+)',
                      log, re.M)
        self.assertTrue(m, 'the Launcher did not log its display:\n%s' % log)
        connector, w, h, out_w, out_h = m.groups()
        self.assertEqual((out_w, out_h), (w, h),
                         'the Launcher output does not fill the display mode')

        mode = '%sx%s' % (w, h)
        active = self.active_mode(connector)
        if active is not None:
            self.assertEqual(mode, active,
                             'the Launcher mode is not the current mode of %s' % connector)
        else:
            # Without debugfs, settle for a mode the connector offers.
            modes = self.run_ok('cat /sys/class/drm/card*-%s/modes' % connector).split()
            self.assertIn(mode, modes, 'the Launcher mode is not a mode of %s' % connector)

    @OETestDepends(['websdl.LauncherTest.test_launcher_service_enabled_and_active'])
    def test_launcher_restarts_after_kill(self):
        pid = self.wait_for_launcher()
        self.run_ok('kill -9 %d' % pid)
        # The service restarts it 2 s after it dies.
        self.wait_for_launcher(previous_pid=pid, timeout=10)

    @OETestDepends(['websdl.LauncherTest.test_launcher_service_enabled_and_active'])
    def test_launcher_keeps_shader_cache(self):
        cache = '/var/cache/websdl'
        # Start from an empty cache, so the one checked below is this run's.
        self.run_ok('systemctl stop %s' % SERVICE)
        self.run_ok('rm -rf %s/mesa_shader_cache*' % cache)
        self.run_ok('systemctl start %s' % SERVICE)
        self.wait_for_launcher()
        self.launcher_log()  # it has drawn once it logs its display

        owner = self.run_ok('ls -ldn %s' % cache).split()[2]
        self.assertEqual(owner, self.uid_of('websdl'), '%s is not owned by websdl' % cache)
        # Mesa writes its cache from a background thread.
        deadline = time.time() + 10
        while self.target.run(
                "find %s -path '*/mesa_shader_cache*' -type f | grep -q ." % cache)[0]:
            if time.time() > deadline:
                self.fail('no Mesa shader cache in %s:\n%s' % (
                    cache, self.target.run('ls -laR %s' % cache)[1]))
            time.sleep(0.5)

    @OETestDepends(['websdl.LauncherTest.test_launcher_service_enabled_and_active'])
    def test_launcher_takes_args_from_defaults_file(self):
        defaults = '/etc/default/websdl-launcher'
        self.run_ok('cp -p %s %s.orig' % (defaults, defaults))
        self.addCleanup(self.restart_launcher)
        self.addCleanup(self.target.run, 'mv %s.orig %s' % (defaults, defaults))

        self.run_ok("""echo 'WEBSDL_LAUNCHER_ARGS="--color 336699"' >> %s""" % defaults)
        pid = self.restart_launcher()
        cmdline = self.run_ok("tr '\\0' ' ' < /proc/%d/cmdline" % pid)
        self.assertIn('--color 336699', cmdline,
                      'the Launcher did not get its arguments from %s' % defaults)
        self.assertRegex(self.launcher_log(), r'video driver kmsdrm',
                         'the Launcher did not start with the new arguments')
