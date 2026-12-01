"""Maintain and query the local Herdr project catalog."""
import argparse
import difflib
import json
import re
import sys
import tempfile
from pathlib import Path

CATALOG = Path(__file__).resolve().parents[1] / 'projects.json'
CATEGORIES = ('work', 'sandbox')
SKIP = set('node_modules vendor target build dist out coverage venv __pycache__ Pods'.split())
MARKERS = set('.git package.json pyproject.toml requirements.txt Cargo.toml go.mod pom.xml build.gradle Makefile pubspec.yaml'.split())


def discover(folder, catalog):
    for path in sorted(folder.iterdir()):
        if path.name.startswith('.') or path.name in SKIP or path.is_symlink() or not path.is_dir():
            continue
        relative = str(path.relative_to(Path(catalog['workspace']).resolve()))
        if relative in catalog['exclude']:
            continue
        children = {child.name for child in path.iterdir()}
        if relative in catalog['include'] or children & MARKERS or any(
            name.endswith(('.html', '.xcodeproj', '.sln')) for name in children
        ):
            yield path
        else:
            yield from discover(path, catalog)


def refresh(catalog):
    base = Path(catalog['workspace']).resolve(strict=True)
    old = {p['path']: p.get('aliases', []) for p in catalog['projects']}
    projects = []
    for category in CATEGORIES:
        for path in discover(base / category, catalog):
            projects.append(dict(name=path.name, path=str(path), category=category,
                                 aliases=old.get(str(path), [])))
    catalog['projects'] = projects
    with tempfile.NamedTemporaryFile(mode='w', dir=CATALOG.parent, delete=False) as out:
        json.dump(catalog, out, indent=2, ensure_ascii=False)
        out.write('\n')
    Path(out.name).replace(CATALOG)
    print(f'Mapped {len(projects)} projects.')


def normalize(value):
    return ' '.join(re.findall(r'[^\W_]+', value.casefold()))


def lookup(projects, query):
    def terms(project):
        return [normalize(t) for t in [project['name'], *project.get('aliases', [])]]

    query_key = normalize(query)
    exact = [p for p in projects if query_key in terms(p) or query == p['path']]
    matches = exact or [p for p in projects if query_key and any(query_key in t for t in terms(p))]
    if len(matches) == 1:
        return matches[0]
    if matches:
        message = 'Multiple matches. Choose by absolute path:'
    else:
        message = 'No match. Closest mapped names:'
        def similarity(p):
            return max(difflib.SequenceMatcher(None, query_key, t).ratio() for t in terms(p))
        matches = sorted(projects, key=similarity, reverse=True)[:3]
    raise ValueError('\n'.join([message, *(p['path'] for p in matches)]))


def resolve(catalog, category, query):
    projects = [p for p in catalog['projects'] if category in (None, p['category'])]
    project = lookup(projects, query)
    path = Path(project['path'])
    root = Path(catalog['workspace']) / project['category']
    if not path.is_absolute() or not path.is_dir() or root.resolve() not in path.resolve().parents:
        raise ValueError(f'Invalid or missing directory {path}. Refresh the project mapping.')
    return dict(project, path=str(path.resolve()))


def main():
    parser = argparse.ArgumentParser()
    commands = parser.add_subparsers(dest='command', required=True)
    commands.add_parser('refresh')
    for command in ('list', 'resolve'):
        sub = commands.add_parser(command)
        sub.add_argument('--category', choices=CATEGORIES)
        if command == 'resolve':
            sub.add_argument('query')
    args = parser.parse_args()
    catalog = json.loads(CATALOG.read_text())
    if args.command == 'refresh':
        refresh(catalog)
        return
    if args.command == 'list':
        for p in catalog['projects']:
            if args.category in (None, p['category']):
                print(p['category'], p['name'], p['path'], sep='\t')
        return
    print(json.dumps(resolve(catalog, args.category, args.query)))


if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError, KeyError) as error:
        sys.exit(str(error))
