"""Generate basic Spark Iceberg DDL; does not execute or validate engine syntax."""
import re
from _common import arguments, load, save


def identifier(value):
    if not isinstance(value, str) or not re.fullmatch(r'[A-Za-z_][A-Za-z0-9_]*', value):
        raise ValueError(f'Unsupported identifier: {value!r}; write unusual identifiers manually')
    return '`'+value+'`'


def quote(value):
    # Spark regular string literals use backslash escapes by default.
    if any(c in value for c in '\r\n\x00'):
        raise ValueError('Use single-line SQL comments')
    return "'"+value.replace('\\','\\\\').replace("'", "\\'")+"'"


def render(spec):
    if spec.get('dialect') != 'spark-iceberg':
        raise ValueError('Only spark-iceberg is supported; write other dialects manually')
    table = '.'.join(identifier(x) for x in spec['table'].split('.'))
    columns, names = [], set()
    for col in spec['columns']:
        name = col['name']
        if name.lower() in names:
            raise ValueError(f'Duplicate column: {name}')
        names.add(name.lower())
        datatype = col['type'].strip()
        if not datatype or any(token in datatype for token in [';', '--', '/*', '\n', '\r']):
            raise ValueError('Invalid type; use a single SQL type expression')
        text = f"    {identifier(name)} {datatype}"
        if col.get('nullable') is False:
            text += ' NOT NULL'
        text += ' COMMENT '+quote(col['comment'])
        columns.append(text)
    if not columns:
        raise ValueError('At least one column is required')
    result = f'CREATE TABLE {table} (\n'+',\n'.join(columns)+'\n)\nUSING iceberg'
    if spec.get('comment'):
        result += '\nCOMMENT '+quote(spec['comment'])
    parts = spec.get('partition_by', [])
    if len({p.lower() for p in parts}) != len(parts):
        raise ValueError('Duplicate partition columns')
    if any(p.lower() not in names for p in parts):
        raise ValueError('Partition column is not declared')
    if parts:
        result += '\nPARTITIONED BY ('+', '.join(identifier(p) for p in parts)+')'
    return result+';\n'


if __name__ == '__main__':
    parser = arguments(__doc__)
    args = parser.parse_args()
    try:
        save(args.output, render(load(args.input)), args.force)
        print(args.output)
    except (ValueError, KeyError, TypeError, OSError) as error:
        parser.exit(2, f'Error: {error}\n')
