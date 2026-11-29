"""Check identifiers and references without claiming source correctness."""
import argparse,json,sys
from pathlib import Path
from model_contract import validate_model

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('model',type=Path)
    args=parser.parse_args()
    try:
        model=json.loads(args.model.read_text(encoding='utf-8-sig'))
        errors=validate_model(model)
    except (OSError,ValueError) as exc:
        errors=[str(exc)]
    print(json.dumps({'valid':not errors,'errors':errors},ensure_ascii=False,indent=2))
    return 1 if errors else 0
if __name__=='__main__':sys.exit(main())
