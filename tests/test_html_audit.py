import importlib.util
import pathlib
import unittest
p=pathlib.Path(__file__).resolve().parents[1]/'skills/seo-expert/scripts/analyze_html.py'
spec=importlib.util.spec_from_file_location('audit',p)
audit=importlib.util.module_from_spec(spec); spec.loader.exec_module(audit)
class AuditTests(unittest.TestCase):
    def test_fields(self):
        r=audit.analyze('<title>Example</title><h1>One</h1><link rel="canonical" href="/x"><img src="x"><img alt="">')
        self.assertEqual(r['titles'],['Example'])
        self.assertEqual(r['headings'][0]['text'],'One')
        self.assertEqual(r['canonical'],['/x'])
        self.assertEqual([x['alt_present'] for x in r['images']],[False,True])
    def test_schema(self):
        r=audit.analyze('<script type="application/ld+json">{"name":"Example"}</script><script type="application/ld+json">{bad}</script>')
        self.assertEqual([x['syntax_valid'] for x in r['json_ld']],[True,False])
if __name__=='__main__': unittest.main()
