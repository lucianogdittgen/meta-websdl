#
# SPDX-License-Identifier: MIT
#
# Runtime checks of the Kiosk Image on a device: the Launcher service and
# what it reports. Select with TEST_SUITES += "websdl".

import re
import time

from oeqa.runtime.case import OERuntimeTestCase
from oeqa.core.decorator.depends import OETestDepends
from oeqa.core.decorator.data import skipIfNotFeature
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

    def wait_for_launcher(self, not_pid=0, timeout=20):
        """Wait until the service runs a Launcher with a PID other than not_pid."""
        deadline = time.time() + timeout
        while time.time() < deadline:
            pid = self.main_pid()
            if pid and pid != not_pid:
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

    # The other cases depend on this one, so these skips apply to them too.
    @skipIfNotFeature('systemd', 'The Launcher service tests use systemd')
    @OEHasPackage(['websdl-launcher'])
    @OETestDepends(['ssh.SSHTest.test_ssh'])
    def test_launcher_service_enabled_and_active(self):
        self.assertEqual(self.target.run('systemctl is-enabled %s' % SERVICE)[1].strip(),
                         'enabled')
        self.wait_for_launcher()
        self.assertEqual(self.target.run('systemctl is-active %s' % SERVICE)[1].strip(),
                         'active')

    @OETestDepends(['websdl.LauncherTest.test_launcher_service_enabled_and_active'])
    def test_launcher_runs_as_websdl(self):
        pid = self.wait_for_launcher()
        status = self.run_ok('cat /proc/%d/status' % pid)
        fields = dict(l.split(':', 1) for l in status.splitlines() if ':' in l)
        uids = set(fields['Uid'].split())
        gids = set(fields['Gid'].split())
        groups = set(fields['Groups'].split())

        def gid_of(name):
            return self.run_ok("grep '^%s:' /etc/group | cut -d: -f3" % name)

        def uid_of(name):
            return self.run_ok("grep '^%s:' /etc/passwd | cut -d: -f3" % name)

        self.assertEqual(uids, {uid_of('websdl')}, 'the Launcher does not run as websdl')
        self.assertEqual(gids, {gid_of('websdl')}, 'the Launcher group is not websdl')
        for group in ['video', 'render', 'input']:
            self.assertIn(gid_of(group), groups,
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

        # The mode must be one the connector offers.
        modes = self.run_ok('cat /sys/class/drm/card*-%s/modes' % connector).split()
        self.assertIn('%sx%s' % (w, h), modes,
                      'the Launcher mode is not a mode of %s' % connector)
