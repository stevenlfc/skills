import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]


class RendererTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.folder=Path(self.tmp.name)
        self.model={'schema_version':1,'title':'A title </script><script>bad()</script>',
                    'nodes':[{'id':'a','kind':'material','label':'Input <b>data</b>'},
                             {'id':'b','kind':'result','label':'Result'}],
                    'relations':[{'id':'e','from':'a','to':'b','kind':'transforms','label':'Derives','status':'illustrative'}]}
        self.view={'columns':[{'id':'left','label':'Given','kinds':['material']},
                              {'id':'right','label':'Derived','kinds':['result']}]}

    def tearDown(self):self.tmp.cleanup()

    def run_renderer(self,force=False):
        (self.folder/'model.json').write_text(json.dumps(self.model),encoding='utf-8')
        (self.folder/'view.json').write_text(json.dumps(self.view),encoding='utf-8')
        args=[sys.executable,str(ROOT/'scripts/render_html.py'),str(self.folder/'model.json'),
              str(self.folder/'view.json'),'--output',str(self.folder/'result.html')]
        if force:args.append('--force')
        return subprocess.run(args,capture_output=True,text=True,encoding='utf-8')

    def test_two_columns_and_script_safe_embedding(self):
        result=self.run_renderer()
        self.assertEqual(0,result.returncode,result.stdout+result.stderr)
        h=(self.folder/'result.html').read_text(encoding='utf-8')
        raw=h.split('<script id="relation-model" type="application/json">',1)[1].split('</script>',1)[0]
        self.assertNotIn('</script>',raw)
        self.assertEqual(self.model,json.loads(raw))
        self.assertEqual(2,json.loads(result.stdout)['columns'])

    def test_no_implicit_layout(self):
        self.view={}
        result=self.run_renderer()
        self.assertNotEqual(0,result.returncode)
        self.assertFalse((self.folder/'result.html').exists())

    def test_unknown_role_cannot_silently_disappear(self):
        self.model['nodes'].append({'id':'orphan','kind':'other-role','label':'Still required'})
        result=self.run_renderer()
        self.assertNotEqual(0,result.returncode)
        self.assertIn('exactly one column',result.stdout)

    def test_ambiguous_column_assignment_is_rejected(self):
        self.view['columns'][1]['kinds'].append('material')
        self.assertNotEqual(0,self.run_renderer().returncode)

    def test_existing_artifact_requires_explicit_update(self):
        self.assertEqual(0,self.run_renderer().returncode)
        p=self.folder/'result.html';before=p.read_bytes()
        self.model['title']='Changed'
        self.assertNotEqual(0,self.run_renderer().returncode)
        self.assertEqual(before,p.read_bytes())
        self.assertEqual(0,self.run_renderer(force=True).returncode)
        self.assertNotEqual(before,p.read_bytes())


if __name__=='__main__':unittest.main()
