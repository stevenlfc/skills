import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]


class DirectContentRendererTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.folder=Path(self.tmp.name)
        self.body=self.folder/'notes.html'
        self.body.write_text('<section><h2>Book notes</h2><p>No graph schema required.</p><code>__TITLE__</code><details><summary>Recall</summary><p>Explain it.</p></details></section>',encoding='utf-8')
        self.output=self.folder/'reading.html'

    def tearDown(self):self.tmp.cleanup()

    def render(self,*extra):
        args=[sys.executable,str(ROOT/'scripts/render_page.py'),str(self.body),'--title',
              'Reading <notes> & <script>bad()</script>','--intro','Understand <then> recall',
              '--output',str(self.output),*extra]
        return subprocess.run(args,capture_output=True,text=True,encoding='utf-8')

    def test_plain_content_needs_no_model_or_view_configuration(self):
        result=self.render()
        self.assertEqual(0,result.returncode,result.stdout+result.stderr)
        receipt=json.loads(result.stdout)
        self.assertFalse(receipt['relationModelRequired'])
        page=self.output.read_text(encoding='utf-8')
        self.assertIn('No graph schema required.',page)
        self.assertNotIn('id="relation-model"',page)
        self.assertNotIn('id="relation-view"',page)
        self.assertIn('<details>',page)

    def test_metadata_is_text_and_body_placeholders_remain_content(self):
        self.assertEqual(0,self.render().returncode)
        page=self.output.read_text(encoding='utf-8')
        self.assertIn('Reading &lt;notes&gt; &amp; &lt;script&gt;bad()&lt;/script&gt;',page)
        self.assertNotIn('<script>bad()</script>',page)
        self.assertIn('<code>__TITLE__</code>',page)

    def test_existing_output_is_preserved_without_authorized_update(self):
        self.assertEqual(0,self.render().returncode)
        before=self.output.read_bytes()
        self.body.write_text('<p>New content</p>',encoding='utf-8')
        self.assertNotEqual(0,self.render().returncode)
        self.assertEqual(before,self.output.read_bytes())
        self.assertEqual(0,self.render('--force').returncode)
        self.assertNotEqual(before,self.output.read_bytes())

    def test_empty_body_is_rejected(self):
        self.body.write_text(' ',encoding='utf-8')
        self.assertNotEqual(0,self.render().returncode)
        self.assertFalse(self.output.exists())

    def test_extra_authored_css_and_js_are_optional(self):
        css=self.folder/'reading.css';js=self.folder/'reading.js'
        css.write_text('p { max-width: 70ch; }',encoding='utf-8')
        js.write_text('document.documentElement.dataset.example="reading";',encoding='utf-8')
        self.assertEqual(0,self.render('--css',str(css),'--js',str(js)).returncode)
        page=self.output.read_text(encoding='utf-8')
        self.assertIn('max-width: 70ch',page)
        self.assertIn('dataset.example="reading"',page)


if __name__=='__main__':unittest.main()
