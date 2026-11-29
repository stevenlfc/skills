"""Create editable Canvas or Excalidraw, not a rendered preview."""
import json
from pathlib import Path
from _common import arguments, load, save


def render(spec, style, fmt):
    nodes, edges = [], []
    ids = set()
    for i, raw in enumerate(spec['nodes']):
        ident = raw['id']
        if not isinstance(ident, str) or not ident or ident in ids:
            raise ValueError('Node IDs must be unique nonempty strings')
        ids.add(ident)
        node = dict(id=ident, type='text', text=raw['text'], x=raw.get('x', i*440),
                    y=raw.get('y', 0), width=raw.get('width', 340), height=raw.get('height', 180),
                    color=raw.get('color', style.get(raw.get('kind', 'process'), style['process'])))
        if node['width'] <= 0 or node['height'] <= 0:
            raise ValueError('Node sizes must be positive')
        nodes.append(node)
    for i, raw in enumerate(spec.get('edges', [])):
        if raw['from'] not in ids or raw['to'] not in ids:
            raise ValueError('Edge references an unknown node')
        edge = dict(id=f'edge-{i}', fromNode=raw['from'], toNode=raw['to'],
                    fromSide=raw.get('fromSide', 'right'), toSide=raw.get('toSide', 'left'),
                    toEnd='arrow', label=raw.get('label', ''))
        if edge['fromSide'] not in ('left','right','top','bottom') or edge['toSide'] not in ('left','right','top','bottom'):
            raise ValueError('Invalid edge side')
        edges.append(edge)
    if len(ids | {e['id'] for e in edges}) != len(nodes) + len(edges):
        raise ValueError('Generated edge ID collision; use different node IDs')
    if fmt == 'canvas':
        return dict(nodes=nodes, edges=edges)
    elements = []
    def base(ident, kind, x, y, width, height):
        return dict(id=ident,type=kind,x=x,y=y,width=width,height=height,angle=0,
                    strokeColor=style['line'],backgroundColor='transparent',fillStyle='solid',
                    strokeWidth=1,strokeStyle='solid',roughness=style['roughness'],opacity=100,
                    groupIds=[],frameId=None,seed=1,version=1,versionNonce=1,isDeleted=False,
                    boundElements=None,updated=1,link=None,locked=False)
    def label(ident,x,y,text,width,height):
        return dict(base(ident,'text',x,y,width,height),strokeColor=style['text'],
                    text=text,originalText=text,fontSize=18,fontFamily=2,textAlign='left',
                    verticalAlign='top',containerId=None,autoResize=True,lineHeight=1.4)
    for n in nodes:
        elements.append(dict(base(n['id'],'rectangle',n['x'],n['y'],n['width'],n['height']),
                             backgroundColor=n['color'],roundness={'type':3}))
        elements.append(label('label-'+n['id'],n['x']+20,n['y']+20,n['text'],n['width']-40,n['height']-40))
    index = {n['id']: n for n in nodes}
    def point(n, side):
        return {'left':(n['x'],n['y']+n['height']/2),'right':(n['x']+n['width'],n['y']+n['height']/2),
                'top':(n['x']+n['width']/2,n['y']),'bottom':(n['x']+n['width']/2,n['y']+n['height'])}[side]
    for e in edges:
        x,y = point(index[e['fromNode']],e['fromSide'])
        tx,ty = point(index[e['toNode']],e['toSide'])
        # Normalize coordinates so width and height stay nonnegative for reverse edges.
        left,top=min(x,tx),min(y,ty)
        elements.append(dict(base(e['id'],'arrow',left,top,abs(tx-x),abs(ty-y)),
                             points=[[x-left,y-top],[tx-left,ty-top]],startBinding=None,
                             endBinding=None,startArrowhead=None,endArrowhead='arrow',elbowed=False))
        if e['label']:
            elements.append(label('label-'+e['id'],(x+tx)/2-40,(y+ty)/2-30,e['label'],180,26))
    if len({e['id'] for e in elements}) != len(elements):
        raise ValueError('Generated element ID collision; use different node IDs')
    return dict(type='excalidraw',version=2,source='write-technical-plan',elements=elements,
                appState=dict(viewBackgroundColor=style['background'],gridSize=None),files={})


if __name__ == '__main__':
    parser = arguments(__doc__)
    parser.add_argument('--style', choices=['clean','sketch','dark'], default='clean')
    parser.add_argument('--format', choices=['canvas','excalidraw'], default='canvas')
    args = parser.parse_args()
    try:
        spec = load(args.input)
        style = load(Path(__file__).resolve().parent.parent/'assets/palettes.json')[args.style]
        style.update(spec.get('palette', {}))
        result = render(spec, style, args.format)
        save(args.output, json.dumps(result, ensure_ascii=False, indent=2)+'\n', args.force)
        if args.style == 'dark' and args.format == 'canvas':
            print('Note: Canvas background/text colors depend on its reader; prefer Excalidraw for dark style.')
        print(args.output)
    except (ValueError, KeyError, TypeError, OSError) as error:
        parser.exit(2, f'Error: {error}\n')
