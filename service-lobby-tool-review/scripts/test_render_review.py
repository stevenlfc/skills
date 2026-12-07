"""Offline regression checks for scope, credentials, escaping and UI filters."""
import copy
import json
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from render_review import normalize, render


def snapshot():
    return {
        'title': '测试八列审阅稿', 'environment': 'test', 'time': '2026-01-01T10:00:00+08:00',
        'scopeNote': '仅审阅提供的三项', 'executionNote': '未授权执行后台修改',
        'credentials': 'ROOT_SECRET_SHOULD_NOT_APPEAR',
        'tools': [
            {'id': 1, 'name': 'slot_sample_query', 'capability': '查询选项', 'family': 'project-a', 'enabled': False,
             'decision': '待审阅', 'proposed': 'query_options', 'proposedTitle': '查询选项',
             'currentMcpRefs': [{'code': 'lease/demo', 'name': '演示MCP', 'url': 'https://example.invalid/mcp/lease/demo'},
                                {'code': 'lease/demo', 'name': '演示MCP', 'url': 'https://example.invalid/mcp/lease/demo'}],
             'invocation': {'httpMethod': 'GET', 'requestUrl': 'https://example.invalid/query',
                            'inputSchema': {'properties': {'contractCode': {'type': 'string'}}},
                            'headerConfig': {'Authorization': 'HEADER_SECRET_SHOULD_NOT_APPEAR'},
                            'authConfigRef': 'AUTH_REF_SHOULD_NOT_APPEAR',
                            'requestMapping': {'query': {'code': '$.contractCode'}, 'headers': {'Cookie': 'COOKIE_SECRET_SHOULD_NOT_APPEAR'}}},
             'evidence': [{'file': 'Controller.java', 'class': 'Controller', 'method': 'query', 'line': 1,
                           'source': 'return options; // </pre><img src=x onerror=alert(1)>',
                           'calls': [{'file': 'Service.java', 'class': 'Service', 'method': 'load', 'source': 'return result;'}]}]},
            {'id': 2, 'name': 'slot_sample_write', 'capability': '</script><script>alert(1)</script>',
             'family': 'project-a', 'enabled': True, 'decision': '用户指定暂缓',
             'proposed': 'submit_intention', 'proposedTitle': '提交意向', 'currentMcpRefs': []},
            {'id': 3, 'name': 'slot_sample_unknown', 'capability': '未取得源码', 'family': 'project-b',
             'decision': '未取得源码', 'currentMcpRefs': [{'code': 'rsp/tools', 'url': 'javascript:alert(1)'}]},
        ]}


class ReviewRenderingTest(unittest.TestCase):
    def test_credentials_and_input_are_preserved_safely(self):
        raw = snapshot()
        original = copy.deepcopy(raw)
        page, data = render(raw)
        self.assertEqual(raw, original)
        self.assertEqual(len(data['tools'][0]['currentMcpRefs']), 1)
        self.assertEqual(data['tools'][0]['invocation']['requestMapping']['query'], {'code': '$.contractCode'})
        for secret in ['ROOT_SECRET_SHOULD_NOT_APPEAR', 'HEADER_SECRET_SHOULD_NOT_APPEAR', 'AUTH_REF_SHOULD_NOT_APPEAR', 'COOKIE_SECRET_SHOULD_NOT_APPEAR']:
            self.assertNotIn(secret, page)
        self.assertEqual(page.count('<script>'), 1)
        self.assertNotIn('</script><script>alert(1)', page)
        self.assertEqual(len(re.findall(r'<th>', page)), 8)

    def test_duplicates_and_bad_ids(self):
        raw = snapshot()
        raw['tools'][1]['proposed'] = 'query_options'
        data = normalize(raw)
        self.assertEqual(data['candidateDuplicates'], {'query_options': 2})
        self.assertTrue(data['tools'][0]['candidateConflict'])
        self.assertTrue(data['tools'][1]['candidateConflict'])
        self.assertNotIn('globalNameCheck', data)
        raw['tools'][1]['id'] = 1
        with self.assertRaisesRegex(ValueError, 'Duplicate tool id'):
            normalize(raw)

    @unittest.skipUnless(shutil.which('node'), 'Node unavailable; UI checks not performed')
    def test_filters_details_and_text_escaping(self):
        page, _ = render(snapshot())
        script = re.search(r'<script>(.*?)</script>', page, re.S).group(1)
        harness = r'''
const fs=require('fs'),vm=require('vm'),assert=require('assert');const elements=new Map();
function el(id){if(!elements.has(id))elements.set(id,{value:'',innerHTML:'',textContent:'',options:[],append(o){this.options.push(o)},addEventListener(){},showModal(){this.open=true},close(){this.open=false}});return elements.get(id)}
const context=vm.createContext({document:{title:'',getElementById:el,createElement:()=>({})}});
vm.runInContext(fs.readFileSync(process.argv[2],'utf8'),context);
const run=s=>vm.runInContext(s,context);
assert.equal(run('DATA.tools.filter(matches).length'),3);
el('mcp').value='__unbound__';run('render()');assert.equal(run('DATA.tools.filter(matches).length'),1);
el('project').value='project-b';run('render()');assert.equal(run('DATA.tools.filter(matches).length'),0);
el('reset').onclick();el('mcp').value='lease/demo';run('render()');assert.equal(run('DATA.tools.filter(matches).length'),1);
el('reason').value='用户指定暂缓';run('render()');assert.equal(run('DATA.tools.filter(matches).length'),0);
el('reset').onclick();el('search').value='contractCode';run('render()');assert.equal(run('DATA.tools.filter(matches).length'),0);
el('search').value='example.invalid/query';run('render()');assert.equal(run('DATA.tools.filter(matches).length'),1);
run('showDetail(0)');assert(el('detailBody').innerHTML.includes('Service#load'));
assert(el('detailBody').innerHTML.includes('&lt;/pre&gt;&lt;img'));
assert(!el('detailBody').innerHTML.includes('<img'));
run('showDetail(2)');assert(!el('detailBody').innerHTML.includes('href="javascript:'));
el('reset').onclick();assert.equal(run('DATA.tools.filter(matches).length'),3);
assert(el('rows').innerHTML.includes('&lt;/script&gt;&lt;script&gt;'));
'''
        with tempfile.TemporaryDirectory(prefix='lobby-review-skill-') as tmp:
            root = Path(tmp)
            (root / 'page.js').write_text(script, encoding='utf8')
            (root / 'check.cjs').write_text(harness, encoding='utf8')
            subprocess.run(['node', '--check', str(root / 'page.js')], check=True, capture_output=True, text=True)
            result = subprocess.run(['node', str(root / 'check.cjs'), str(root / 'page.js')], capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)


if __name__ == '__main__':
    unittest.main()
