import json
from pathlib import Path
import tempfile
import unittest

from ink_tools.acceptance import discover, render, results, junit


class CatalogTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.source = self.root / 'app/src/test/NavTest.kt'
        self.source.parent.mkdir(parents=True)
        self.source.write_text('package p\nclass NavTest {\n // behavior: back\n @Test fun `go home`() {}\n}')
        self.spec = self.root / 'behaviors.json'
        self.spec.write_text('[{"id":"back","expect":"Returns home","requires":["jvm","system","manual"]}]')
        (self.root/'scripts').mkdir()
        (self.root/'scripts/uitest.py').write_text('raise RuntimeError()\n# behavior: back\ndef smoke(): pass')

    def test_partial(self):
        specs = discover(self.root)
        self.assertEqual(render(specs), render(discover(self.root)))
        report = results(specs)
        (self.root/'TEST-nav.xml').write_text('<testsuite><testcase classname="p.NavTest" name="go home"/></testsuite>')
        self.assertEqual(junit(self.root, report, ['back']), 1)
        self.assertEqual(report['back'], {'jvm':{'p.NavTest.go home':'passed'},
                          'system':{'smoke':'not-run'}, 'manual':{'human review':'not-run'}})

    def test_missing_and_unknown(self):
        for text in ('', self.source.read_text().replace('back','unknown'), '// behavior: back'):
            self.source.write_text(text)
            with self.assertRaises(ValueError):
                discover(self.root)

    def test_duplicate(self):
        self.spec.write_text(json.dumps(json.loads(self.spec.read_text()) * 2))
        with self.assertRaises(ValueError):
            discover(self.root)

    def test_no_false_success(self):
        report = results(discover(self.root))
        for inner in ('<skipped/>','<failure/>','<error/>'):
            (self.root/'TEST-nav.xml').write_text('<testsuite><testcase classname="p.NavTest" name="go home">' + inner + '</testcase></testsuite>')
            with self.assertRaises(ValueError):
                junit(self.root, report, ['back'])
        with self.assertRaises(ValueError):
            junit(self.root/'empty', report, ['back'])

    def test_flow_and_manual_stay_separate(self):
        from ink_tools.acceptance import selected_checks, record
        report = results(discover(self.root))
        self.assertEqual(selected_checks(report, ['back'], 'system'), ['smoke'])
        record(report, ['back'], 'system', 'smoke', 'failed')
        self.assertEqual(report['back']['system']['smoke'], 'failed')
        self.assertEqual(report['back']['manual']['human review'], 'not-run')
        record(report, ['back'], 'manual', 'human review', 'passed')
        self.assertEqual(report['back']['jvm']['p.NavTest.go home'], 'not-run')
