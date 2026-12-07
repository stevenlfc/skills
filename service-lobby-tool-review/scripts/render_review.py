"""Render a local tool-review snapshot. No network or backend mutations."""
import argparse
import collections
import copy
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def normalize(data):
    if not isinstance(data, dict) or not isinstance(data.get('tools'), list):
        raise ValueError('Input must be an object with a tools array')
    tools = []
    ids = set()
    for raw in data['tools']:
        if not isinstance(raw, dict) or raw.get('id') is None or not isinstance(raw.get('name'), str) or not raw['name']:
            raise ValueError('Every tool must have id and non-empty name')
        identity = str(raw['id'])
        if identity in ids:
            raise ValueError('Duplicate tool id: ' + identity)
        ids.add(identity)
        # Allowlist presentation fields so unknown connection/credential data
        # cannot accidentally be embedded through a full record copy.
        fields = ['id', 'name', 'capability', 'family', 'enabled', 'behavior', 'reason', 'decision',
                  'inputSummary', 'outputSummary', 'proposed', 'proposedTitle', 'notes', 'routePath']
        t = {k: copy.deepcopy(raw[k]) for k in fields if k in raw}
        t.setdefault('capability', '')
        t.setdefault('family', '对应项目待核查')
        t.setdefault('reason', '')
        t.setdefault('decision', '待审阅')
        t.setdefault('notes', [])
        if not isinstance(t['notes'], list):
            raise ValueError('notes must be an array')
        inv = raw.get('invocation') or {}
        if not isinstance(inv, dict):
            raise ValueError('invocation must be an object')
        t['invocation'] = {k: copy.deepcopy(inv[k]) for k in ['httpMethod', 'requestUrl', 'inputSchema', 'outputSchema', 'requestMapping', 'resultMapping'] if k in inv}
        mapping = t['invocation'].get('requestMapping')
        if isinstance(mapping, dict):
            mapping.pop('headers', None)
        refs = raw.get('currentMcpRefs')
        if refs is None:
            refs = [{'code': code, 'name': code} for code in raw.get('currentMcps', raw.get('mcps', []))]
        if not isinstance(refs, list):
            raise ValueError('currentMcpRefs must be an array')
        unique_refs = {}
        for ref in refs:
            if not isinstance(ref, dict) or not ref.get('code'):
                raise ValueError('Every MCP reference needs a code')
            unique_refs[ref['code']] = {k: str(ref[k]) for k in ['code', 'name', 'url'] if k in ref}
        t['currentMcpRefs'] = list(unique_refs.values())
        t['evidence'] = [sanitize_evidence(e) for e in raw.get('evidence', [])]
        tools.append(t)
    counts = collections.Counter(t.get('proposed') for t in tools if t.get('proposed'))
    duplicates = {name: count for name, count in counts.items() if count > 1}
    for t in tools:
        t['candidateConflict'] = t.get('proposed') in duplicates
    result = {k: copy.deepcopy(data[k]) for k in ['title', 'environment', 'adminUrl', 'time', 'scopeNote', 'executionNote', 'globalNameCheck'] if k in data}
    result.setdefault('title', 'Service Lobby · 工具标识与名称审阅稿')
    result['tools'] = tools
    result['candidateDuplicates'] = duplicates
    return result


def sanitize_evidence(e):
    if not isinstance(e, dict):
        raise ValueError('Source evidence must be an object')
    result = {k: copy.deepcopy(e[k]) for k in ['file', 'line', 'class', 'method', 'signature', 'returns', 'source'] if k in e}
    result['calls'] = [sanitize_evidence(child) for child in e.get('calls', [])]
    result['dtos'] = [{k: copy.deepcopy(dto[k]) for k in ['file', 'line', 'class', 'source'] if k in dto} for dto in e.get('dtos', [])]
    return result


def render(data):
    normalized = normalize(data)
    encoded = json.dumps(normalized, ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c').replace('\u2028', '\\u2028').replace('\u2029', '\\u2029')
    template = (ROOT / 'assets/review-template.html').read_text(encoding='utf8')
    if template.count('/*__PAYLOAD__*/') != 1:
        raise ValueError('Template must contain exactly one payload marker')
    return template.replace('/*__PAYLOAD__*/', encoded), normalized


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input', type=Path)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--title')
    args = parser.parse_args()
    data = json.loads(args.input.read_text(encoding='utf-8-sig'))
    if args.title:
        data['title'] = args.title
    page, snapshot = render(data)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(page, encoding='utf8')
    print(json.dumps({'output': str(args.output.resolve()), 'tools': len(snapshot['tools']),
                      'candidateDuplicates': snapshot['candidateDuplicates'],
                      'globalNameCheck': snapshot.get('globalNameCheck', {'status': 'not provided'}),
                      'backendModified': False}, ensure_ascii=False))


if __name__ == '__main__':
    main()
