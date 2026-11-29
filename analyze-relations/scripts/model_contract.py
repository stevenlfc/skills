"""Structural validation for the portable relation model; not fact verification."""
from collections import Counter

def validate_model(model):
    errors=[]
    def error(message): errors.append(message)
    if not isinstance(model,dict): return ['model must be an object']
    if model.get('schema_version')!=1: error('schema_version must be 1')
    if not isinstance(model.get('title'),str) or not model['title'].strip(): error('title must be nonempty text')
    collections={}
    for name in ('nodes','relations','groups','evidence'):
        rows=model.get(name,[])
        if not isinstance(rows,list): error(f'{name} must be an array'); rows=[]
        valid=[]
        for index,row in enumerate(rows):
            if not isinstance(row,dict): error(f'{name}[{index}] must be an object'); continue
            if not isinstance(row.get('id'),str) or not row['id'].strip(): error(f'{name}[{index}] requires a text id'); continue
            valid.append(row)
        counts=Counter(row['id'] for row in valid)
        for key,count in counts.items():
            if count>1: error(f'duplicate {name} id: {key}')
        collections[name]={row['id']:row for row in valid}
    if not collections['nodes']: error('nodes must contain at least one object')
    for collection in ('nodes','relations'):
        for key,row in collections[collection].items():
            for field in ('kind','label'):
                if not isinstance(row.get(field),str) or not row[field].strip(): error(f'{collection} {key} requires {field}')
            if 'properties' in row and not isinstance(row['properties'],dict): error(f'{collection} {key} properties must be an object')
            refs=row.get('evidenceIds',[])
            if not isinstance(refs,list) or any(not isinstance(ref,str) for ref in refs): error(f'{collection} {key} evidenceIds must be text IDs'); refs=[]
            for ref in refs:
                if ref not in collections['evidence']: error(f'{collection} {key} unknown evidence: {ref}')
            if collection=='nodes':
                markers=row.get('markers',[])
                if not isinstance(markers,list) or any(not isinstance(m,str) for m in markers): error(f'node {key} markers must be text IDs')
            else:
                for field in ('from','to'):
                    if not isinstance(row.get(field),str) or row[field] not in collections['nodes']: error(f'relation {key} unknown {field}: {row.get(field)}')
                if row.get('direction','directed') not in ('directed','undirected'): error(f'relation {key} invalid direction')
                if row.get('status','unresolved') not in ('verified','inferred','unresolved','illustrative'): error(f'relation {key} invalid status')
                if row.get('status')=='verified' and not refs: error(f'verified relation {key} requires evidence')
    for key,row in collections['evidence'].items():
        if not isinstance(row.get('source'),str) or not row['source'].strip(): error(f'evidence {key} requires source')
    for key,row in collections['groups'].items():
        if not isinstance(row.get('label'),str) or not row['label'].strip(): error(f'group {key} requires label')
        members=row.get('nodeIds',[])
        if not isinstance(members,list): error(f'group {key} nodeIds must be an array'); members=[]
        if any(not isinstance(n,str) or n not in collections['nodes'] for n in members): error(f'group {key} contains unknown node')
        refs=row.get('relationIds')
        if refs is not None:
            if not isinstance(refs,list): error(f'group {key} relationIds must be an array'); refs=[]
            for ref in refs:
                edge=collections['relations'].get(ref) if isinstance(ref,str) else None
                if edge is None: error(f'group {key} unknown relation: {ref}')
                elif edge.get('from') not in members or edge.get('to') not in members: error(f'group {key} relation {ref} leaves group membership')
    return errors

def validate_view(model,view):
    errors=[]
    if not isinstance(view,dict):return ['view must be an object']
    columns=view.get('columns')
    if not isinstance(columns,list) or not columns:return ['view.columns must explicitly define at least one column']
    column_ids=[]
    for col in columns:
        if not isinstance(col,dict):errors.append('column must be an object');continue
        if not isinstance(col.get('id'),str) or not col['id']:errors.append('column requires id')
        else:column_ids.append(col['id'])
        if not isinstance(col.get('label'),str) or not col['label']:errors.append('column requires label')
        if not isinstance(col.get('kinds'),list) or not col['kinds'] or any(not isinstance(k,str) for k in col['kinds']):errors.append('column.kinds must explicitly name object kinds')
        weight=col.get('weight',1)
        if not isinstance(weight,(int,float)) or isinstance(weight,bool) or weight<=0:errors.append('column weight must be positive')
    if len(set(column_ids))!=len(column_ids):errors.append('column ids must be unique')
    for node in model.get('nodes',[]):
        count=sum(node.get('kind') in col.get('kinds',[]) for col in columns if isinstance(col,dict))
        if count!=1:errors.append(f'node {node.get("id")} must match exactly one column; matched {count}')
    styles=view.get('edgeStyles',{})
    if not isinstance(styles,dict):errors.append('edgeStyles must be an object')
    else:
        for kind,style in styles.items():
            if not isinstance(style,dict) or style.get('colorToken','primary') not in ('primary','dependency','condition'):errors.append(f'invalid edge style for {kind}')
    markers=view.get('markers',[])
    if not isinstance(markers,list) or any(not isinstance(m,dict) or not isinstance(m.get('id'),str) or not isinstance(m.get('label'),str) for m in markers):errors.append('markers require id and label')
    focus=view.get('focus',{})
    if not isinstance(focus,dict):errors.append('focus must be an object')
    else:
        rules=focus.get('contextRules',[])
        if not isinstance(rules,list):errors.append('contextRules must be an array')
        else:
            for rule in rules:
                if not isinstance(rule,dict):errors.append('context rule must be an object');continue
                for field in ('fromKinds','relationKinds'):
                    if not isinstance(rule.get(field),list) or not rule[field] or any(not isinstance(x,str) for x in rule[field]):errors.append(f'context rule {field} must be nonempty text array')
                if 'whenSelectedKinds' in rule and (not isinstance(rule['whenSelectedKinds'],list) or any(not isinstance(x,str) for x in rule['whenSelectedKinds'])):errors.append('whenSelectedKinds must be a text array')
    return errors
