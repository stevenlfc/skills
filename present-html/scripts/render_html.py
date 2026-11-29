"""Render the optional relationship-diagram branch; general pages can use render_page.py."""
import argparse,json,sys
from pathlib import Path
from model_contract import validate_model,validate_view

def embedded(value):
    return json.dumps(value,ensure_ascii=False,allow_nan=False).replace('<','\\u003c').replace('>','\\u003e').replace('&','\\u0026')

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('model',type=Path)
    parser.add_argument('view',type=Path)
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--force',action='store_true',help='Replace a known intended output file')
    args=parser.parse_args()
    try:
        model=json.loads(args.model.read_text(encoding='utf-8-sig'))
        view=json.loads(args.view.read_text(encoding='utf-8-sig'))
        errors=validate_model(model)
        if not errors:errors.extend(validate_view(model,view))
        if errors:
            print(json.dumps({'valid':False,'errors':errors},ensure_ascii=False,indent=2));return 1
        output=args.output.expanduser().resolve()
        if output.suffix.lower()!='.html':raise ValueError('Output must be an HTML file')
        if output in {args.model.resolve(),args.view.resolve()}:raise ValueError('Output must not replace an input')
        if output.exists() and not args.force:raise ValueError('Output exists; inspect it and use --force only for the intended update')
        template=Path(__file__).resolve().parents[1]/'assets/relationship-viewer.html'
        text=template.read_text(encoding='utf-8')
        for marker,value in [('__MODEL_JSON__',model),('__VIEW_JSON__',view)]:
            if text.count(marker)!=1:raise ValueError('Template requires exactly one '+marker)
            text=text.replace(marker,embedded(value),1)
        output.parent.mkdir(parents=True,exist_ok=True)
        output.write_text(text,encoding='utf-8',newline='\n')
        print(json.dumps({'output':str(output),'nodes':len(model['nodes']),'relations':len(model.get('relations',[])),'columns':len(view['columns']),'visualReview':'not-run'},ensure_ascii=False))
        return 0
    except (OSError,ValueError,TypeError) as exc:
        print(json.dumps({'valid':False,'errors':[str(exc)]},ensure_ascii=False));return 1
if __name__=='__main__':sys.exit(main())
