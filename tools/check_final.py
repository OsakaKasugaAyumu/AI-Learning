"""Check the ds4 edition without fetching any repository or running upstream code."""
from collections import Counter, defaultdict
from graphlib import TopologicalSorter
from pathlib import Path
import re
import json
from final_book import A, F, K, L, R, T, W, BOOK, COURSES, SHA, THEME

def positions(text):
    out = set()
    for block in filter(None, text.split(',')):
        edges = list(map(int, block.split('-')))
        assert 1 <= len(edges) <= 2 and edges[-1] >= edges[0] > 0
        add = set(range(edges[0], edges[-1]+1))
        assert not out & add
        out |= add
    return out

def check_final(require):
    require(R['sha'] == L['sha'] == K['sha'] and re.fullmatch('[a-f0-9]{40}', SHA), 'pinned commit')
    directory = defaultdict(set)
    totals = Counter()
    stars = Counter()
    topics = Counter()
    origins = Counter()
    segments = set()
    require(len(F) == 1601 and set(W)=={f'{x:03}' for x in range(1,34)}, 'file edition')
    for n,file in W.items():
        require(set(file['before']) == set(file['edges']), (n, 'missing file witness'))
        for prior in file['before']:
            require(prior < n or prior=='025' and n=='024', (n,prior,'file order'))
        order = sorted(f['i'] for f in F.values() if f['file']==n)
        require(order == list(range(1,file['count']+1)), (n, 'function order'))
    require(sum(len(xs['decl'])for xs in W.values())==646, 'interface entries')
    for code,f in F.items():
        n = f['file']
        require({row[0] for row in f['uses']}==set(f['before']), (code,'uses'))
        for dep,at,why in f['uses']:
            j = F[dep]
            require(f['a']<=at<=f['b'], (code,at))
            if j['file']==n:
                require(j['i']<f['i'] or (j['cycle'] and f['cycle']==j['cycle']), (code,dep,'ordering'))
            else:
                require(j['file'] in W[n]['before'],(code,dep,'file edge'))
        if f['route']:
            group,keys,at = f['route']
            require(keys[0] in L['tests'] and keys[-1]==code and len(at)+1==len(keys) and group in L['groups'],code)
            for key in keys:
                if key in L['tests']:
                    require(group in L['tests'][key]['group'], (key, 'same-group test or helper'))
                else:
                    require(key in F and any(group in s['entered'].split() for s in F[key]['parts']), (key, group))
            for key,line in zip(keys,at):
                caller=L['tests'].get(key) or F[key]
                require(caller['a'] <= line <= caller['b'], (key,line))
        totals['links'] += len(f['uses'])
        require(sum(s['n']for s in f['parts'])==f['n'], (code,'net'))
        for part in f['parts']:
            lines,hit,counter=[positions(part[field])for field in ('runs','positive','counter')]
            require(hit <= counter <= lines and len(hit)==part['hit'] and len(counter)==part['meas'],part['id'])
            require(len(lines)==part['n'] and f['a']<=min(lines)==part['a']<=max(lines)==part['b']<=f['b'], (code,part['id']))
            require(not directory[n]&lines and part['id'] not in segments, (code, 'duplicate'))
            segments.add(part['id'])
            directory[n].update(lines)
            stars[part['s']] += len(lines)
            topics[part['t']] += len(lines)
            totals['hit'] += len(hit)
            totals['counted'] += len(counter)
            for name in part['observed'].split():
                group,count=name.split('=')
                require(group in L['groups'] and 0<int(count)<=len(hit), (code, group))
                origins[group]+=int(count)
    require(all(len(directory[n])==v['lines']for n,v in W.items()),'per-file net')
    require(sum('focus' in f for f in F.values())==100, 'reading prompts')
    require(all(bool(f.get('focus'))==any(p['s']==5 for p in f['parts'])for f in F.values()), 'five-star coverage')
    require(len(segments)==1729 and sum(stars.values())==37929 and sum(R['omitted'].values())+37929==144867,'net totals')
    require(totals=={'hit':13590,'counted':28028,'links':7706}, totals)
    require(stars=={5:7081,4:10248,3:18585,2:1607,1:408}, stars)
    require(set(origins)==set(L['groups']) and len(origins)==15, 'coverage groups')
    require(Counter(n for _,_,ks in COURSES for n in ks.split())==Counter(T.keys()) and len(T)==60,'all topics exactly once')
    for t,topic in T.items():
        require(topics[t]==topic['net'] and set(topic['keys'])<=set(A),t)
        require(all(any(s['t']==t for s in F[k]['parts'])for k in topic['focus']), (t,'topic entry'))
    require(len(A)==112 and set(TopologicalSorter({k:v['deps']for k,v in A.items()}).static_order())==set(A),'skill dependencies')
    require(sum(len(v['deps'])for v in A.values())==251 and len(K['cases'])==18 and len(K['subjects'])==27,'dependency and scenario counts')
    require(Counter(s['status']for s in A.values())=={'局部':36,'原理':23,'缺口':4,'U':49},'scope bounds')
    require({n for n,x in A.items()if x['depth']=='P5'}=={g['id'] for g in K['goals']}=={'T-09','S-03','S-04','S-05','E-04'}, 'goals')
    require(len(L['api'])==13 and len(L['stacks'])==21 and sum(len(x['frames'])for x in L['stacks'].values())==95,'upstream tests')
    for id,t in L['stacks'].items():
        require(t['frames'][-1][0]==t['key'] and F[t['key']]['name']==t['via'],id)
    print('Final ds4 volume OK: 33 files, 1,601 functions, 1,729 sections, 37,929 net lines, 112 capabilities.')

def check_reader(html, require):
    from ds4_reader import FIRST, PINS, ROUTE, TEST
    from ds4_notes import NOTES
    shell, payload = html.split('<script>const readerData=', 1)
    data = json.loads(payload.split(';\n', 1)[0])
    require(data['sha'] == SHA and data['pins'] == PINS, 'reader commit and hashes')
    require(set(PINS) == {w['path'] for w in W.values()} | {TEST}, 'upstream file set')
    require(all(re.fullmatch('[a-f0-9]{64}',v) for v in PINS.values()),'pinned source hashes')
    require(sum(F[k]['n'] for k in FIRST)==144 and
            all(F[k]['file']=='025' for k in FIRST), 'intro functions')
    require('<details' not in shell and shell.count('<nav ')==1 and
            shell.count('<aside ')==1, 'one flat locator')
    require('<div id="panel"></div>' in shell and 'class="listing"' not in shell and
            '<article' not in shell and '<section' not in shell, 'no eager source panels')
    require(all(f'id="{a}"' in shell for a in ('top','reading','welcome')), 'reader shell')
    require(re.findall(r'<a href="#F(\d{3})" class="path-link"',shell)==list(W),'locator order')
    panels = data['panels']
    require(list(panels)==[*(k for k,_ in ROUTE),'catalogue',*('F'+n for n in W),'edition'],
            'selectable panels')
    for key, markup in panels.items():
        require(markup.startswith(f'<section id="{key}"') and markup.count('<section ')==1
                and '<script' not in markup and '<article' not in markup, (key,'one panel'))
    require(data['paths']=={n:w['path'] for n,w in W.items()} and
            data['topics']=={k:v['name'] for k,v in T.items()},'reader paths and topics')
    require(list(data['entries'])==list(W),'file order')
    ids=set(panels)
    seen=[]
    for n, rows in data['entries'].items():
        declarations=[]
        require(rows and f'data-file="{n}"' in panels['F'+n],(n,'file view'))
        for row in rows:
            key, names, start, end, kind = row[:5]
            require(re.fullmatch(r'[\w-]+',key) and key not in ids,(key,'anchor'))
            ids.add(key)
            if isinstance(names,list):
                require(key.startswith('decl-') and len(row)==5 and start>0 and end>=start,(key,'declaration'))
                declarations.extend((s,start,end) for s in names)
                continue
            seen.append(key)
            f=F[key]
            require((n,names,start,end,kind)==(f['file'],f['name'],f['a'],f['b'],f['i']),
                    (key,'entry position'))
            require(row[5]==list(dict.fromkeys(seg['t'] for seg in f['parts'])) and
                    (row[7] if len(row)>7 else '')==(f.get('focus') or ''),(key,'topics and guide'))
            pairs=(row[6] if len(row)>6 else None) or [[start,end]]
            spans=positions(','.join(f'{a}-{b}' for a,b in pairs))
            needed=set().union(*(positions(seg['runs']) for seg in f['parts']))
            allowed=(set().union(*(set(range(seg['a'],seg['b']+1)) for seg in f['parts']))
                     if f['omit'] else set(range(start,end+1)))
            require(needed<=spans==allowed and pairs==sorted(pairs),(key,'selected spans'))
        require(Counter(s for s,_,_ in declarations)==Counter(row[0] for row in W[n]['decl']),
                (n,'all declarations'))
        for symbol,_,a,b in W[n]['decl']:
            require(any(s==symbol and start<=a<=b<=end for s,start,end in declarations),
                    (n,symbol,'declaration location'))
        require(data['focus'][n]==NOTES[n]['focus'] and all(
            sum(k==r[0] or (isinstance(r[1],list) and k in r[1]) for r in rows)==1
            for k in data['focus'][n]),(n,'focus links'))
    require(seen==sorted(F,key=lambda k:(F[k]['file'],F[k]['i'])), 'definition order')
    for i,(key,_) in enumerate(ROUTE):
        blocks=re.findall(r'data-path="([^"]+)" data-lines="([^"]+)"(?: data-mark="([^"]*)")?',panels[key])
        expected=W['025' if i<4 else '024']['path'] if i<5 else TEST
        require(len(blocks)==(1 if i<4 else 3) and {p for p,_,_ in blocks}=={expected},(key,'one source'))
        for path,runs,marks in blocks:
            require(positions(marks)<=positions(runs),(path,runs,marks))
        if i<4:
            f=F[FIRST[i]]
            require(blocks[0][1]==f'{f["a"]}-{f["b"]}',key)
    print(f'On-demand reader OK: empty start, {len(panels)} views, {len(seen)} definitions, {len(PINS)} file hashes.')
    return panels.values()

def inline(name, html, require):
    reader = name==BOOK+'index.html'
    panels = check_reader(html,require) if reader else ()
    assets=('ds4-reader.css','ds4-reader.js') if reader else ('final.css','final.js')
    for file in ('reader.css',*assets):
        require((THEME/file).read_text('utf8') in html, (name,file))
    require(html.count('<script>')==html.count('</script>')==1 and '<script ' not in html and ' src=' not in html,(name,'inline assets'))
    require('part-1/' not in html and 'SHA_PLACEHOLDER' not in html, (name,'independent pages'))
    return panels
