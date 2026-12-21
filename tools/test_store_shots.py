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
                patch.object(engine, 'freeze_time'), patch.object(engine, 'demo_off'), \
                patch.object(engine, 'restore_time') as restore:
            with self.assertRaisesRegex(ValueError, '02_next'):
                self.invoke('--serial', 'fake', '--only', '02')
        self.ui.assert_has_calls([call.reset(page=2), call.prepare(), call.wake(), call.start(),
                                  call.tap(), call.shot(str(self.root / 'screenshots/store/02_next'))])
        restore.assert_called_once()
        self.ui.kill.assert_called_once()
