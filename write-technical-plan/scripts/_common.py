"""Local-only helpers; explicit overwrite protection."""
import argparse
import json
from pathlib import Path


def arguments(description):
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument('input', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--force', action='store_true')
    return parser


def load(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def save(path, content, force=False):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('w' if force else 'x', encoding='utf-8', newline='\n') as stream:
        stream.write(content)
