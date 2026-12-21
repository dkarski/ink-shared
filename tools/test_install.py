import json
from pathlib import Path
import shutil
import tempfile
import unittest

from install import FILES, LOCK, TOOLS, install


class Install(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.app = Path(tmp.name) / 'app'
        self.app.mkdir()
        self.source = Path(tmp.name) / 'tools'
        shutil.copytree(TOOLS, self.source, ignore=shutil.ignore_patterns('__pycache__'))

    def version(self, value):
        (self.source / 'VERSION').write_text(value)

    def test_fresh_install_and_update(self):
        self.version('1.0.0')
        self.assertEqual(install(self.app, self.source), (None, '1.0.0'))
        self.assertEqual(set(json.loads((self.app / LOCK).read_text())['files']), set(FILES))
        self.version('1.0.1')
        self.assertEqual(install(self.app, self.source), ('1.0.0', '1.0.1'))

    def test_local_edit_is_kept(self):
        install(self.app, self.source)
        edited = self.app / FILES[-1]
        edited.write_text('mine')
        (self.app / FILES[0]).unlink()
        with self.assertRaises(ValueError):
            install(self.app, self.source)
        self.assertEqual(edited.read_text(), 'mine')

    def test_unknown_file_blocks_every_write(self):
        path = self.app / FILES[-1]
        path.parent.mkdir(parents=True)
        path.write_text('mine')
        with self.assertRaisesRegex(ValueError, 'not installed by Ink Tools'):
            install(self.app, self.source)
        self.assertFalse((self.app / FILES[0]).exists())
        self.assertFalse((self.app / LOCK).exists())

    def test_version_is_not_reused(self):
        install(self.app, self.source)
        (self.source / 'ink_tools/store_shots.py').write_text('changed')
        with self.assertRaisesRegex(ValueError, 'different content'):
            install(self.app, self.source)
