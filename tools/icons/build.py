"""Generate a local, offline SVG comparison and editing page (Python 3.9+)."""
import argparse
import html
import json
from pathlib import Path
import re
import xml.etree.ElementTree as ET
from urllib.parse import quote

ROOT = Path(__file__).parent
SVG = '{http://www.w3.org/2000/svg}'


def read(name):
    return (ROOT / name).read_text(encoding='utf-8')


def render(data, *, title='Ink Tools · Icons', reset='Restore original',
           original='Original · 108 px', note='Approximate measurement · 8 samples per axis unit',
           footer='', panel=None, editor=None):
    """Panel, editor and footer are trusted source code. Put user input only in data."""
    if not data['pages']:
        raise ValueError('Provide at least one page, even if it has no references')
    fields = dict(title=html.escape(title), reset=html.escape(reset),
                  original=html.escape(original), note=html.escape(note),
                  footer=footer, panel=panel or read('editor.html'),
                  preview=read('preview.js'), editor=editor or read('editor.js'),
                  data=json.dumps(data, ensure_ascii=True).replace('<', r'\u003c'))
    return re.sub(r'@@([a-z]+)@@', lambda m: fields[m[1]], read('layout.html'))


def studio(paths, pages=None, *, frame=None, **options):
    """Read editable framed projects. Keep visual references separate from export."""
    designs = []
    for path in map(Path, paths):
        text = path.read_text(encoding='utf-8')
        root = ET.fromstring(text)
        if (root.tag != SVG+'svg' or root.get('viewBox') != '0 0 81 81'
                or root.get('width') != '81' or root.get('height') != '81'
                or len(root) < 2 or root[0].tag != SVG+'path'
                or root[0].get('fill-rule') != 'evenodd' or not root[0].get('d')):
            raise ValueError(f'{path.name}: expected an 81-unit icon with an even-odd frame first')
        if frame is None:
            frame = root[0].get('d')
        if root[0].get('d') != frame:
            raise ValueError(f'{path.name}: different frame')
        designs.append(dict(name=path.stem, svg=text))
    if not designs:
        raise ValueError('Supply at least one design')
    if pages is None:
        pages = [dict(title='Projects', refs=[
            dict(name=d['name'], src='data:image/svg+xml;charset=utf-8,'+quote(d['svg'], safe=''))
            for d in designs
        ] if len(designs) > 1 else [])]
    return render(dict(name=designs[0]['name'], pages=pages, designs=designs, frame=frame), **options)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('projects', nargs='+', type=Path)
    parser.add_argument('-o', '--out', required=True, type=Path)
    args = parser.parse_args()
    if args.out.suffix.lower() != '.html':
        parser.error('Output must be an HTML file')
    args.out.write_text(studio(args.projects), encoding='utf-8')
