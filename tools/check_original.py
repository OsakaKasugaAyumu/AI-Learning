"""Validate the reading-site projection independently from the run archive."""
from collections import Counter
import re
from check_expand import runs
from dual import books
from original import records, names, scenario_ref, more_apps

def check_original(volume, require):
    require(set(records)=={'03','34','replay','http','streams','trace','cases'},'public projection')
    totals=Counter()
    exp={'03':(14,343,421,409,7433,5150,508,1775,427,7),
         '34':(16,921,607,408,14492,5312,5672,3508,632,24)}
    for i,name in names.items():
        b=records[i]
        src=volume.chapters[i]
        require((b['project'],b['rev'])==(src['repo'],src['sha']),(name,'pin'))
        require(set(b['checks'])=={g['id'] for g in books[i]['groups']},name)
        require(set(b['lines'])=={k for g in books[i]['groups']for k in g['keys']},(name,'keys'))
        require(set(b['paths'])==set(b['lines']),name)
        all_lines=set()
        seen=Counter()
        test_positions=set()
        for g in books[i]['groups']:
            no=g['id']
            c=b['checks'][no]
            require(set(c['step'])<=set(g['keys']) and len(set(c['step']))==len(c['step'])>0,no)
            require(all(c[x]for x in ('argument','criterion','observed','follow','limit','run','main','via','testLink','at','source')),no)
            totals['points']+=len(c['step'])
            for field in ['main','via','testLink','source','nextLink']:
                if c[field]:
                    require(re.fullmatch(r'[\w./-]+#L\d+(?:-L\d+)?',c[field]),(no,field))
            if c['frames']:
                require(c['commands'][-1]=='continue' and c['frames'][0][0]==c['at'] and c['size']>0,no)
                require(c['testLink'] not in test_positions and '.c#L' in c['testLink'],no)
                test_positions.add(c['testLink'])
                p,anchor=c['testLink'].split('#')
                if no!='D17':
                    require(any(x==c['test'] and anchor==f'L{j}-L{k}' for x,j,k,_,seen_here in b['tests'][p][1] if seen_here==1),(no,p))
                else:
                    require(p=='ds4_eval.c' and c['test']=='run_extractor_self_tests',no)
                seen['stops']+=1
                seen['extra']+=c['size']
                totals['frames']+=len(c['frames'])
            else:
                require(no in ('D05','D08') and c['size']==0 and c['span']>0 and '.py#L'in c['testLink'],no)
            buf=Counter()
            for key in g['keys']:
                fn,p,hit,zero,na,parts=b['lines'][key]
                testloc,near,same=b['paths'][key]
                require(bool(testloc)==bool(near) and (not same or same[0][0]==c['test']),key)
                for seq in (near,same):
                    require(all(re.fullmatch(r'[\w./-]+#L\d+',at)for sym,at in seq),key)
                totals['step'+str(min(2,len(near)))]+=1
                totals['same']+=bool(same)
                old=src['fn'][key]
                require((fn,p)==(old['n'],src['files'][old['f']]['p']),key)
                cut=runs(books[i]['cut'][key],require) if key in books[i]['cut'] else None
                original=[]
                for x in old['parts']:
                    space=set(range(x['a'],x['b']+1))
                    if cut is not None: space &= cut
                    scope=runs(x['s'],require)&space
                    if scope:
                        original.append((min(space),max(space),scope))
                require(len(original)==len(parts),(key,len(original)))
                measure=Counter()
                for part,(lo,hi,pool) in zip(parts,original):
                    where,*columns=part
                    require(where in {f'L{lo}-L{hi}',f'L{lo}'if lo==hi else None},(key,where,lo,hi))
                    values=[runs(s,require) for s in columns]
                    require(len(columns)==3 and set.union(*values)==pool and sum(map(len,values))==len(pool),(key,where))
                    addr={(p,n)for n in pool}
                    require(not all_lines&addr,(key,'duplicate lines'))
                    all_lines.update(addr)
                    measure.update(dict(zip(['pos','zero','no'],map(len,values))))
                require([measure[k]for k in ('pos','zero','no')]==[hit,zero,na],(key,'line totals'))
                if not hit and not zero:
                    require(fn in ('server_request_worker_stop','server_request_decode_stop'),key)
                buf.update(measure)
                buf.update(dict(fn=1,hit=int(hit>0),segments=len(parts),total=hit+zero+na))
            require([buf[k] for k in ['fn','hit','total','pos','zero','no']]==c['metrics'] and buf['total']==g['net'],no)
            seen.update(buf)
        seen['inputs']=len(b['inputs'])
        require(tuple(seen[j]for j in ('stops','extra','fn','hit','total','pos','zero','no','segments','inputs'))==exp[i],(i,seen))
        require(len(set(t['key']for t in b['inputs']))==seen['inputs'],name)
        for t in b['inputs']:
            require(set(t['groups'])<=set(b['checks']) and t['path'] and t['run']and t['limit']and t['detail'],t['key'])
        for k in b['checks']:
            require(more_apps(i,k) and ('没有同名技能' in more_apps(i,k))==(k=='H11'),(name,k))
        entry_counts=Counter(row[-1] for p,(_,entries) in b['tests'].items() for row in entries)
        require(entry_counts==({1:2381,-1:94} if i=='03' else {1:244,0:9}), (name,entry_counts))
        totals.update(seen)
    h,d=records['03']['tests'],records['34']['tests']
    require(len({n for n,t in h.values()})==159 and sum(p.endswith('.c')for p in h)==142,'hax register')
    require(sum(len(v[1])for p,v in h.items()if '/e2e/'in p)==63 and len(h['tests/scripts/test_check.py'][1])==31,'scripts')
    require(len(h['tests/test_agent_loop.c'][1])==40,'agent loop')
    require({p:len(rows)for p,(label,rows)in d.items()}=={
        'ds4_agent.c':26,'ds4_server.c':177,'tests/ds4_agent_test.c':28,'tests/test_web_recovery.c':1,
        'tests/test_prompt_prefix.c':4,'tests/test_session_state.c':17},'ds4 C calls')
    require(sum(row[3]>=1453 for row in d['tests/ds4_agent_test.c'][1])==24,'default branch')
    require(sum(row[-1]for row in d['tests/test_session_state.c'][1])==11,'session branches')
    repeated=Counter(f for f,_,_,_,_ in d['ds4_server.c'][1])
    require(len(repeated)==176 and repeated['test_responses_tool_stream']==2,'server duplicate')
    require([totals[x]for x in ('points','stops','frames','extra','fn','hit','segments','total','pos','zero','no')]==
            [209,30,86,1264,1028,817,1059,21925,10462,6180,5283],totals)
    require([totals[k]for k in ('step0','step1','step2','same')]==[281,292,455,362],totals)
    require(set(records['03']['callbacks'])=={'H03','H05','H12','H13'} and not records['34']['callbacks'],'callback evidence')
    r=records['replay']
    require(len(r)==7 and [sum(int(x[k])for x in r)for k in ('完整输入','完整轮数','调用','首输入轮','首输入工具')]==[33,83,59,54,56],'original replay')
    http=records['http']
    require(len(set(x['模式']for x in http))==15 and sum(1+x['状态序列'].count('→')for x in http)==40,'HTTP attempts')
    require(Counter(x['应用结果'] for x in http)=={'complete':7,'error':7,'max_turns':1},'HTTP results')
    require(len(records['trace'])==12 and len(records['streams'])==8 and len(records['cases'])==18,'application checks')
    for j,x in enumerate(records['cases'],1):
        require(x['编号']==f'验{j:02}'and all(scenario_ref(z) for z in x['可查'].split()),x['编号'])
    print('8.3D OK. 32 groups, 30 C stops, 86 frames, 1,028 functions, 1,059 ranges, 21,925 lines, 31 entries and 18 scenarios.')
