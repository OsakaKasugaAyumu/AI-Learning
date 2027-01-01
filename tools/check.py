"""Offline checks for the public book. Run with python tools/check.py."""
from collections import Counter, defaultdict
from hashlib import sha256
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit
import re

from check_final import check_final, inline as verify_final
import ds4_notes
from check_part1 import check_volume, verify_inline
from build import (
    OUT, CONTENT, THEME, PAGES, build, load, checks, tasks, guides, repos,
    order, skills, notes, practice, contexts,
)

CSS_HASH = 'ca9176578fbf5b094548c1adbcdb93f2ff13babec952f8bafb1bd7caa5630fae'
PRIVATE = re.compile(
    r'(?i)(?:\b[a-z]:[\\/](?:users|learning)[\\/]|file:/{2,}|localhost:\d+|'
    r'(?:zhipin|zhaopin)\.com|gh[pousr]_[A-Za-z0-9]{25,}|github_pat_[\w]{30,}|'
    r'-----BEGIN [A-Z ]*PRIVATE KEY|\bsk-[A-Za-z0-9_-]{30,}|'
    r'\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b)'
)


def require(ok, where):
    if not ok:
        raise ValueError(str(where))


class Markup(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.path = path
        self.tags = Counter()
        self.ids = set()
        self.links = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        self.tags[tag] += 1
        if 'id' in a:
            require(a['id'] and a['id'] not in self.ids, (self.path, a['id']))
            self.ids.add(a['id'])
        if tag == 'script':
            if self.path == ds4_notes.BOOK or self.path.startswith(('part-1/', 'part-1-final/')):
                require(not attrs, (self.path, 'guide must have one local inline script'))
            else:
                require(a.get('src') in ('study.js', '../study.js'), (self.path, 'script'))
        if tag == 'form':
            require(self.path == 'record.html' and a.get('method') == 'dialog'
                    and 'action' not in a, (self.path, 'unexpected form'))
        if tag == 'iframe':
            require(self.path == 'record.html' and a.get('sandbox') == ''
                    and 'src' not in a, (self.path, 'unexpected frame'))
        require(not any(name.startswith('on') for name in a), (self.path, 'event handler'))
        for field in ('href', 'src'):
            if field in a:
                u = urlsplit(a[field])
                if u.netloc or u.scheme:
                    require(tag == 'a' and u.scheme == 'https' and u.hostname
                            and not u.username and not u.password, (self.path, 'remote resource'))
                else:
                    require(a[field] and not u.path.startswith('/'), (self.path, 'absolute URL'))
                    f = OUT / self.path
                    dest = (f.parent / unquote(u.path)).resolve() if u.path else f
                    rel = dest.relative_to(OUT).as_posix()
                    if u.query:
                        require(rel == 'record.html' and u.query in {'task='+n for n in tasks},
                                (self.path, 'query'))
                    self.links.append((rel, unquote(u.fragment)))


def check_content():
    check_volume(require)
    check_final(require)
    ds4_notes.check(require)
    require(len(tasks) == len(load('tasks')) == len(order) == 32, 'task count')
    require(set(tasks) == set(order) == set(guides) == set(practice), 'missing guide')
    require(len(checks) == len(load('checks')) == 95, 'check count')
    require(len(skills) == 15 and len(load('cases')) == 10, 'skills/cases')
    require(sum(len(t['req']) for t in tasks.values()) == 49, 'edge count')
    require(len({k for t in tasks.values() for k in t['criteria']}) == 47, 'scope')
    for i, n in enumerate(order):
        t, g, p = tasks[n], guides[n], practice[n]
        require(set(t['req']) <= set(order[:i]), (n, 'prerequisites'))
        require(set(t['examples']) <= set(contexts), (n, 'missing context'))
        require(t['criteria'] and set(t['criteria']) <= set(checks), (n, 'check ids'))
        require(len(set(g['choices'])) == 2 and g['correct'] in (0, 1) and g['reason'], n)
        require(len(p['steps']) == 3 and all(p['steps']) and p['term'] and p['why'], n)
    require(tasks['18']['depth'] == 'P5' and tasks['27']['depth'] == 'P4', 'depth')
    for k, note in notes.items():
        require(re.fullmatch(r'[a-z0-9-]+', k) and note['sections'], k)
        require(set(note['tasks']) <= set(tasks) and set(note['checks']) <= set(checks), k)
    require(len(load('repos')) == len(repos) ==
            len({r['name'].lower() for r in repos.values()}) == 71, 'unique repository count')
    require(len({r['group'] for r in repos.values()}) == 22, 'group count')
    require(Counter(r['purpose'] for r in repos.values()) ==
            {1: 11, 2: 16, 3: 33, 4: 11}, 'four purposes')
    entries = []
    for k, r in repos.items():
        require(re.fullmatch(r'[a-f0-9]{40}', r['sha']), k)
        base = 'https://github.com/'+r['name']+'/blob/'+r['sha']+'/'
        for v in r['links']:
            require(v['key'] in checks and v['url'].startswith(base)
                    and re.search(r'#L\d+(-L\d+)?$', v['url']), (k, v['key']))
            entries.append((k, v))
    require(len(entries) == 465, 'source mappings')
    for expanded, count in [(set(), 12), ({'08', '36'}, 26), (set(repos), 27)]:
        keys = {v['key'] for k, v in entries if v['key'][0] in 'AMRV' and v['kind'] == '直'
                and (repos[k]['purpose'] == 1 or k in expanded)}
        require(len(keys) == count, 'cross-group comparison')
    require(all(c['refs'] for c in checks.values()), 'reference missing')
    for f in CONTENT.rglob('*'):
        if f.is_file():
            require(f.suffix == '.json' and not f.is_symlink(), f)
            require(not PRIVATE.search(f.read_text('utf-8')), (f.name, 'review for private data'))
    print('Content OK: 49 prerequisites, 47 core and 48 additional checks, '
          '22 groups, 465 static source mappings.')


def check_pages():
    build()
    files = {x.relative_to(OUT).as_posix() for x in OUT.rglob('*') if x.is_file()}
    require(not any(x.is_symlink() for x in OUT.rglob('*')), 'symbolic link in docs')
    assets = {'reader.css', 'study.css', 'study.js'}
    require(files == set(PAGES) | assets | {'.nojekyll'}, 'unrecognized files in docs')
    for asset in assets:
        require((OUT/asset).read_bytes() == (THEME/asset).read_bytes(), asset)
    require(sha256((OUT/'reader.css').read_bytes()).hexdigest() == CSS_HASH, 'Harness CSS')
    pages = {}
    for name, expected in PAGES.items():
        html = (OUT/name).read_text('utf-8')
        require(html == expected and '@/' not in html and '\ufffd' not in html, name)
        require(not PRIVATE.search(html), (name, 'review for private data'))
        views = ()
        if name.startswith('part-1/'):
            verify_inline(name, html, require)
        elif name.startswith('part-1-final/'):
            views = verify_final(name, html, require)
        elif name == ds4_notes.BOOK:
            for asset in ('reader.css', 'ds4-notes.css', 'ds4-notes.js'):
                require((THEME/asset).read_text('utf8') in html, (name, asset))
            require(html.count('<script>') == html.count('</script>') == 1, name)
            for n in ds4_notes.NOTES:
                require(f'id="F{n}"' in html and ds4_notes.address(n,'edit') in html,
                        (n, 'missing review or editor'))
        parser = Markup(name)
        parser.feed(html)
        # Check links, IDs and allowed markup in every on-demand panel as well.
        for view in views:
            parser.feed(view)
        parser.close()
        require(all(parser.tags[t] == 1 for t in ('h1', 'html', 'head', 'main', 'title', 'body')),
                (name, 'missing or duplicated headings'))
        pages[name] = parser
    edges = defaultdict(set)
    links = 0
    for name, parser in pages.items():
        for path, anchor in parser.links:
            links += 1
            require(path in files, (name, path))
            if anchor:
                require(path in pages and anchor in pages[path].ids, (name, path, anchor))
            if path in pages:
                edges[name].add(path)
    visited, queue = set(), ['index.html']
    while queue:
        node = queue.pop()
        if node not in visited:
            visited.add(node)
            queue.extend(edges[node]-visited)
    require(visited == set(pages), ('unreachable pages', sorted(set(pages)-visited)))
    print(f'All {len(visited)} pages reachable. Checked {links} local links and assets. '
          'External URLs checked for format only.')


if __name__ == '__main__':
    check_content()
    check_pages()
