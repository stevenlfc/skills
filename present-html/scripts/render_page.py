"""Assemble authored HTML content without requiring a graph or relation model."""
import argparse
import html
import json
import sys
from pathlib import Path


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('body',type=Path,help='Trusted, authored semantic HTML fragment')
    parser.add_argument('--title',required=True)
    parser.add_argument('--intro',default='')
    parser.add_argument('--css',type=Path)
    parser.add_argument('--js',type=Path)
    parser.add_argument('--output',required=True,type=Path)
    parser.add_argument('--force',action='store_true')
    args=parser.parse_args()
    try:
        body=args.body.read_text(encoding='utf-8-sig')
        if not body.strip():raise ValueError('Body content must not be empty')
        output=args.output.expanduser().resolve()
        inputs={p.resolve() for p in [args.body,args.css,args.js] if p is not None}
        if output in inputs:raise ValueError('Output must not replace an input')
        if output.suffix.lower()!='.html':raise ValueError('Output must be an HTML file')
        if output.exists() and not args.force:raise ValueError('Output exists; inspect and use --force only for the intended update')
        template=Path(__file__).resolve().parents[1]/'assets/page-shell.html'
        if output==template.resolve():raise ValueError('Output must not replace the page-shell asset')
        parts={
            '__TITLE__':html.escape(args.title),
            '__INTRO__':html.escape(args.intro),
            '__BODY__':body,
            '__EXTRA_CSS__':args.css.read_text(encoding='utf-8-sig') if args.css else '',
            '__EXTRA_JS__':args.js.read_text(encoding='utf-8-sig') if args.js else '',
        }
        text=template.read_text(encoding='utf-8')
        # One substitution pass preserves placeholder-like strings in user content.
        import re
        pattern=re.compile('|'.join(re.escape(key) for key in parts))
        text=pattern.sub(lambda match:parts[match.group()],text)
        output.parent.mkdir(parents=True,exist_ok=True)
        output.write_text(text,encoding='utf-8',newline='\n')
        print(json.dumps({'output':str(output),'inputType':'authored-html-content','relationModelRequired':False,'visualReview':'not-run'},ensure_ascii=False))
        return 0
    except (OSError,ValueError) as exc:
        print(json.dumps({'valid':False,'errors':[str(exc)]},ensure_ascii=False))
        return 1


if __name__=='__main__':sys.exit(main())
