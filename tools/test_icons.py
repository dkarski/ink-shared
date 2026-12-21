import json
from pathlib import Path
import re
import tempfile
import unittest

from icons.build import studio


class TestStudio(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / 'Demo.svg'
        self.svg = ('<svg xmlns="http://www.w3.org/2000/svg" width="81" height="81" '
                    'viewBox="0 0 81 81"><path fill-rule="evenodd" d="M0 0h81v81H0Z M2 2v77h77V2Z"/>'
                    '<path d="M25 25h30v30H25Z"/></svg>')
        self.path.write_text(self.svg)

    def test_self_contained(self):
        page = studio([self.path])
        data = json.loads(re.search(r'^const data=(.*)$', page, re.M)[1])
        self.assertEqual(self.svg, data['designs'][0]['svg'])
        self.assertNotIn(str(self.path.parent), page)
        self.assertNotIn('@@', page)
        self.assertEqual(page, studio([self.path]))

    def test_mismatch_and_missing_frame(self):
        with self.assertRaises(ValueError):
            studio([self.path], frame='different')
        self.path.write_text(self.svg.replace('evenodd', 'nonzero'))
        with self.assertRaises(ValueError):
            studio([self.path])

    def test_references_are_data(self):
        ref = dict(name='</script><script>bad()', src='sample.svg')
        page = studio([self.path], [dict(title='Compare', refs=[ref])])
        self.assertEqual(page.count('</script>'), 1)
        data = json.loads(re.search(r'^const data=(.*)$', page, re.M)[1])
        self.assertEqual(data['pages'][0]['refs'], [ref])
        self.assertEqual(len(data['designs']), 1)

    def test_preview_mount_points(self):
        page = studio([self.path])
        required = set(re.findall(r"\$\('([a-zA-Z]+)'\)", page))
        ids = re.findall(r' id="(\w+)"', page.split('<script>')[0])
        self.assertEqual(len(ids), len(set(ids)))
        self.assertEqual(required - set(ids), {'menuClock'})
