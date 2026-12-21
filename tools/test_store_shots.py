import io
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stdout, redirect_stderr
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, call, patch

from ink_tools import store_shots as engine


class StoreShots(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.config = SimpleNamespace(APP='sample.test', SHOTS=[
            dict(name='01_first'), dict(name='02_next', reset={'page': 2},
                                        prepare=lambda ui: ui.prepare(),
                                        steps=[lambda ui: ui.tap()])])
        self.ui = Mock(APP=self.config.APP)
        self.ui.adb.return_value = 'package:sample.test'
        self.load = Mock(return_value=self.ui)

    def invoke(self, *args):
        with patch.object(sys, 'argv', ['store_shots.py', *args]), patch.dict(os.environ):
            engine.main(self.root, self.config, self.load)

    def test_plan(self):
        with redirect_stdout(io.StringIO()) as out:
            self.invoke('--plan', '--only', '02')
        self.assertEqual(out.getvalue(), "sample.test\n02_next {'page': 2}\n")
        self.load.assert_not_called()

    def test_compare(self):
        with patch.object(engine, 'compare', return_value=1) as compare, self.assertRaises(SystemExit) as result:
            self.invoke('--compare', 'ref', '--out', 'custom')
        compare.assert_called_once_with(Path('custom'), Path('ref'))
        self.assertEqual(result.exception.code, 1)
        self.load.assert_not_called()

    @patch.object(engine.subprocess, 'run')
    def test_guard_before_adb(self, run):
        with redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit):
                self.invoke()
            self.load.assert_not_called()
            for app in ('other.test', 'sample'):
                self.ui.APP = app
                if app == 'sample':
                    self.config.APP = app
                with self.assertRaises(SystemExit):
                    self.invoke('--serial', 'fake')
        run.assert_not_called()
        self.ui.adb.assert_not_called()

    def test_product_callbacks_and_cleanup(self):
        image = Mock()
        image.open.return_value.size = (1, 1)
        def load():
            self.assertEqual(os.environ['ANDROID_SERIAL'], 'fake')
            return self.ui

        self.load.side_effect = load
        with patch.dict(sys.modules, PIL=SimpleNamespace(Image=image)), \
                patch.object(engine.subprocess, 'run'), patch.object(engine, 'demo_on'), \
                patch.object(engine, 'freeze_time'), patch.object(engine, 'demo_off') as demo_off:
            with self.assertRaisesRegex(ValueError, '02_next'):
                self.invoke('--serial', 'fake', '--only', '02')
        self.ui.assert_has_calls([call.reset(page=2), call.prepare(), call.wake(), call.start(),
                                  call.tap(), call.shot(str(self.root / 'screenshots/store/02_next'))])
        demo_off.assert_called_once()
        self.ui.kill.assert_called_once()


class FakeDevice:
    """Global settings and adb commands of a device. fail names commands that raise, after applying a setting."""
    APP = 'sample.test'

    def __init__(self, settings, fail=(), error=RuntimeError):
        self.settings, self.fail, self.error = dict(settings), list(fail), error
        self.log = []
        self.fail_after_shot = []

    def _step(self, command):
        self.log.append(command)
        if any(part in command for part in self.fail):
            raise self.error(command)

    def adb(self, *args):
        command = ' '.join(args)
        if args[1:3] == ('pm', 'path'):
            return 'package:sample.test'
        if args[1] == 'date':
            return '+0100'
        if args[1:3] == ('settings', 'get'):
            self._step(command)
            return self.settings.get(args[4], 'null') + '\n'
        if args[1:3] == ('settings', 'put'):
            self.settings[args[4]] = args[5]  # applied even if the command then reports a failure
        if args[1:3] == ('settings', 'delete'):
            self.settings.pop(args[4], None)
        self._step(command)
        return ''

    def wake(self):
        pass

    def reset(self):
        self._step('reset')

    def start(self):
        self._step('start')

    def shot(self, name):
        self._step('shot')
        self.fail += self.fail_after_shot

    def kill(self):
        self._step('kill')


class Restore(unittest.TestCase):
    BEFORE = {'stay_on_while_plugged_in': '2', 'auto_time': '1'}  # sysui_demo_allowed does not exist
    CLEANUP = ['command exit', 'delete global sysui_demo_allowed', 'set-time', 'put global auto_time 1',
               'put global stay_on_while_plugged_in 2', 'kill']

    def capture(self, device):
        image = Mock()
        image.open.return_value.size = engine.SIZE
        with tempfile.TemporaryDirectory() as root, \
                patch.object(sys, 'argv', ['store_shots.py', '--serial', 'fake']), patch.dict(os.environ), \
                patch.dict(sys.modules, PIL=SimpleNamespace(Image=image)), \
                patch.object(engine.subprocess, 'run'), patch.object(engine.time, 'sleep'), \
                redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()) as err:
            config = SimpleNamespace(APP=device.APP, SHOTS=[dict(name='01_first')])
            try:
                engine.main(Path(root), config, lambda: device)
                return None, err.getvalue()
            except BaseException as error:
                return error, err.getvalue()

    def assert_restored(self, device):
        self.assertEqual(device.settings, self.BEFORE)

    def test_success_restores_previous_values(self):
        device = FakeDevice(self.BEFORE)
        error, _ = self.capture(device)
        self.assertIsNone(error)
        self.assert_restored(device)

    def test_failure_at_every_preparation_and_capture_step(self):
        for failing in ('put global stay_on_while_plugged_in 7', 'put global auto_time 0', 'set-time',
                        'put global sysui_demo_allowed 1', 'command enter', 'command notifications',
                        'reset', 'start', 'shot'):
            with self.subTest(failing):
                device = FakeDevice(self.BEFORE, [failing])
                error, _ = self.capture(device)
                self.assertIn(failing, str(error))
                self.assert_restored(device)
                self.assertEqual(device.log[-1], 'kill')

    def test_failed_read_changes_nothing(self):
        device = FakeDevice(self.BEFORE, ['get global auto_time'])
        error, _ = self.capture(device)
        self.assertIsInstance(error, RuntimeError)
        self.assertFalse([c for c in device.log if ' put ' in c])

    def test_one_failed_cleanup_does_not_block_the_others(self):
        for failing in self.CLEANUP:
            with self.subTest(failing):
                device = FakeDevice(self.BEFORE)
                device.fail_after_shot = [failing]  # the preparation succeeds
                error, err = self.capture(device)
                self.assertIn(failing, str(error))
                self.assertIn('cleanup failed', err)
                for command in self.CLEANUP:
                    self.assertTrue(any(command in c for c in device.log), command)

    def test_first_error_survives_cleanup_errors(self):
        device = FakeDevice(self.BEFORE, ['shot', 'command exit', 'kill'])
        error, err = self.capture(device)
        self.assertEqual(str(error), 'shot')
        self.assertEqual(err.count('cleanup failed'), 2)
        self.assert_restored(device)

    def test_ctrl_c(self):
        device = FakeDevice(self.BEFORE, ['shot'], KeyboardInterrupt)
        error, _ = self.capture(device)
        self.assertIsInstance(error, KeyboardInterrupt)
        self.assert_restored(device)
