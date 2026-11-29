"""Advisory checks for simple inline Markdown local links and code fences."""
import argparse
import re
from pathlib import Path
from urllib.parse import unquote


def inspect(path):
    warnings, fence = [], None
    for number, line in enumerate(path.read_text(encoding='utf-8-sig').splitlines(), 1):
        marker = re.match(r'^\s{0,3}(`{3,}|~{3,})(.*)$', line)
        if marker:
            run, tail = marker.groups()
            if fence is None:
                fence = (run[0], len(run), number)
            elif run[0] == fence[0] and len(run) >= fence[1] and not tail.strip():
                fence = None
            continue
        if fence:
            continue
        for match in re.finditer(r'!?\[[^\]]*\]\((<[^>]+>|[^\s)]+)(?:\s+"[^"]*")?\)', line):
            value = match.group(1).strip('<>')
            if re.match(r'^[a-zA-Z][\w+.-]*:', value) and not re.match(r'^[A-Za-z]:[/\\]', value):
                continue
            value = unquote(value.split('#',1)[0].split('?',1)[0])
            if not value:
                continue
            target = Path(value)
            if not target.is_absolute():
                target = path.parent/target
            if not target.exists():
                warnings.append(f'{number}: Missing local target: {value}')
    if fence:
        warnings.append(f'{fence[2]}: Unclosed fenced code block')
    return warnings


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input',type=Path)
    args = parser.parse_args()
    try:
        warnings = inspect(args.input)
    except OSError as error:
        parser.exit(2, f'Error: {error}\n')
    print('\n'.join(warnings) if warnings else 'No issues found within the limited local checks.')
    print('Advisory only: no remote, business, rendering, or full Markdown validation.')
