/* The offline index has no network, persistence or source-code dependency. */
(() => {
  'use strict';
  const $ = id => document.getElementById(id);
  if (!$('xdata')) return;
  const D = JSON.parse($('xdata').content.textContent);
  const order = Object.keys(D.files).sort(); // '100' etc. are integer-like object keys.
  const files = D.files, fn = D.fn, all = D.caps, ctx = D.labels;
  const deep=D.deep;
  const topics=deep ? deep.topics : {};
  for (const [id,g] of Object.entries(topics)) {
    for (const k of g.keys) {
      const t=fn[k];
      if(t.study)throw Error('重复的功能归属 '+k);
      t.study=id;
      if(deep.cuts[k])t.cut=intervals(deep.cuts[k]);
    }
  }
  const anchors = ['original', 'selected82', 'expanded'];
  const fields = ['xquery', 'xstar', 'xcap', 'xgroup', 'xrelation'].map($);
  if(deep){
    anchors.push('deep');
    fields.push($('xdtopic'),$('xdstage'));
  }
  const views = Array.from($('xbar').querySelectorAll('[data-view]'));
  const catalogue = $('xlist'), guide = $('xguide'), counter = $('xcounts');
  const esc = v => String(v).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const list = obj => obj || [];
  const uniq = seq => Array.from(new Set(seq));
  const nums = n => n.toLocaleString('en-US');
  const link = (u, s) => '<a href="' + esc(u) + '">' + esc(s) + '</a>';
  const anchor = (id, text) => link('#' + id, text);
  const row = (s,t) => t ? '<div><dt>'+esc(s)+'</dt><dd>'+t+'</dd></div>' : '';
  const more = (s,t,cls='') => '<details class="x-more '+cls+'"><summary>'+esc(s)+'</summary>'+t+'</details>';
  const mono = text => '<code>'+esc(text)+'</code>';
  const terms = arr => list(arr).map(mono).join(' · ');
  const tip = s => '<p class="hint">'+s+'</p>';
  const lower = s => String(s).toLowerCase();
  const stars = n => '<span class="x-rank" aria-label="'+n+' 星">'+'★'.repeat(n)+'</span>';
  const size = s => !s ? 0 : s.split(',').reduce((sum,r) => {
    const x = r.split('-').map(Number);
    return sum + 1 + (x[1] || x[0]) - x[0];
  },0);
  // Only the archived, non-wiring intervals contribute to the 8.2 view.
  // Intersect physical lines; a function may span unrelated old anchors.
  function intervals(address) {
    if (!address) return [];
    return address.split(',').map(token => {
      const [lo,hi] = token.split('-').map(Number);
      return [lo,hi || lo];
    });
  }
  function intersect(address, mask) {
    if (!address || !mask.length) return '';
    const ranges = [];
    for (const [a,b] of intervals(address)) {
      for (const [x,y] of mask) {
        if (x>b) break;
        if (a>y) continue;
        const left=Math.max(a,x), right=Math.min(b,y);
        const last=ranges[ranges.length-1];
        if (last && left<=last[1]+1) last[1]=Math.max(last[1],right);
        else ranges.push([left,right]);
      }
    }
    return ranges.map(([a,b])=>a===b?String(a):a+'-'+b).join(',');
  }
  function selectedMask(f,cap,relation) {
    const local=list(f.ranges).filter(r=>r[3]!=='接线');
    const related=col=>local.filter(r=>r[col].includes(cap));
    const toMask=rows=>rows.flatMap(r=>intervals(r[8])).sort((l,r)=>l[0]-r[0]);
    const direct=related(6),near=related(7);
    const included=relation==='target'?direct:relation==='near'?near:direct.concat(near);
    return {all:toMask(included),target:toMask(direct),near:toMask(near),included};
  }
  const lineName = (a,b) => 'L' + a + (b && a !== b ? '–' + b : '');
  const path = (f,a,b) => 'https://github.com/'+D.repo+'/blob/'+D.sha+'/'
    + f.p.split('/').map(encodeURIComponent).join('/') + (a ? '#L'+a+(b && b!==a ? '-L'+b : '') : '');
  const source = (f,a,b,caption) => link(path(f,a,b),caption || (a ? lineName(a,b)+' ↗' : '固定源码 ↗'));
  const visit = (key,s) => '<button type="button" data-jump="'+esc(key)+'" class="x-ref">'+esc(s)+'</button>';
  const fileRef = id => visit(id,id+' '+files[id].p);
  const fnRef = k => visit(k,fn[k].f+' '+fn[k].n+' · L'+fn[k].a);
  const detailNames = {guard:'条件分支',ret:'返回',cleanup:'释放与清理',wake:'恢复或唤醒',output:'输出交接',store:'保留或写入',limit:'边界',sync:'同步',stop:'停止或错误'};
  function marks(f, p) {
    return Object.entries(p.trace).map(([k,s]) => {
      const points = s.split(',').map(r => {
        const [a,b] = r.split('-').map(Number);
        return source(f,a,b);
      });
      return row(detailNames[k] || k,points.join(' '));
    }).join('');
  }
  const reverse = {}, filters = {}, addresses = {}, historic = {};
  for (const id of order) {
    const f = files[id];
    historic[id] = Object.fromEntries(list(f.ranges).map(r => [r[0],r]));
    for (const key of list(f.k)) {
      const t = fn[key];
      for (const [x,l,why] of list(t.call)) (reverse[x] ||= []).push([key,l,why]);
    }
  }
  for (const id of order) {
    const f=files[id];
    filters[id]=lower([f.p,id,f.old||'',f.caption||'', ...list(f.head).map(h=>h[0])].join(' '));
    for (const k of list(f.k)) {
      const t=fn[k], g=D.groups[t.g];
      const base=[t.n,t.id,t.g,g.title,t.ask||'',...list(t.types), ...list(t.args), ...list(t.write)].join(' ');
      for (const p of t.parts) {
        if(t.study){
          p.deepRuns = t.cut ? intersect(p.s,t.cut) : p.s;
          p.deepNet = size(p.deepRuns);
        }
        p.z = uniq(p.z);
        p.old = size(p.r); p.picked=size(p.e); p.alt=size(p.v);
        p.topicKeys = uniq([...p.c, ...list(t.notes).map(u=>u[0]), ...p.z.flatMap(z => {
          const h=historic[id][z]; return h ? h[6].concat(h[7]) : [];
        })]);
        p.terms=lower([base,p.role,ctx[p.topic],...p.z,...p.topicKeys.flatMap(c=>[c,D.titles[c]])].join(' '));
      }
    }
    const whole = list(f.k).flatMap(k=>fn[k].parts);
    addresses[id]=[whole.reduce((n,p)=>n+p.old,0)+list(f.extra).reduce((n,e)=>n+size(e[3]),0),
      whole.reduce((n,p)=>n+p.picked,0)+list(f.test).reduce((n,e)=>n+size(e[3]),0),
      whole.reduce((n,p)=>n+p.h,0)];
    f.studyNet=whole.reduce((n,p)=>n+(p.deepNet||0),0);
    if (addresses[id].some((n,j)=>n!==f.tot[j])) throw Error('目录行数不一致 '+id);
  }
  if (deep && (order.reduce((n,k)=>n+files[k].studyNet,0)!==deep.lines ||
     order.filter(k=>files[k].studyNet).length!==deep.files)) throw Error('选读复算不一致');
  const topicName=t=>t.study+' '+topics[t.study].title;
  const showBounds=t=>scope===3 && t.cut ? [t.cut[0][0],t.cut[t.cut.length-1][1]] : [t.a,t.b];
  function job(c) {
    const j=c.field;
    const pairs=[['direct','字段主题'],['excerpt','摘录'],['derived','工程推导']];
    const parts=pairs.filter(([k])=>j[k].some(Boolean)).map(([k,v])=>v+' '+j[k][0]+' / '+j[k][1]+' 岗');
    return (c.topic ? esc(c.topic)+'。' : '')+(parts.length ? parts.join('，')+'。分别为 1–3 年和 3–5 年，可能重叠。' : '此项没有直接的岗位统计。')
      + (j.nature.length ? '留存性质含'+esc(j.nature.join('、'))+'。' : '')
      + '只借鉴相应子问题，不外推企业要求此实现。';
  }
  function ability(k) {
    const c=all[k], obs=D.evidence[k]||[];
    const course = (c.course+' '+c.resources).match(/[A-Z]{2}\d{2}/g)||[];
    const listOf = seq => seq.map(s=>link('abilities.html#'+s,s+' '+D.titles[s])).join('、');
    const badge = obs[4] || '关联主题';
    let s=row('学习目的',esc(c.purpose))+row('关键原理',esc(c.principle))+row('源码边界',esc(c.limit));
    s+=row('企业要求',job(c))+row('课程与项目',uniq(course).map(z=>esc(z+' '+(D.courses[z]||''))).join('、')||'按工程先修、交付要求或原始依据保留。');
    s+=row('判据与依据',c.checks.map(z=>link('../checks/'+z+'.html',z)).join(' · ')+' '+c.sources.map(z=>link(D.refs[z][1],D.refs[z][0]+' ↗')).join('　'));
    s+=row('知识前置',listOf(c.deps)+' '+esc(c.need));
    s+=row('正常路径',esc(c.norm))+row('状态和所有权',esc(c.state))+row('异常与恢复',esc(c.fail))+row('不可外推',esc(c.note));
    const origin=(tag,entries)=>entries?tag+' '+entries.split(' ').map(z=>anchor(z,z)).join(' · '):'';
    s+=row('本仓原定位',[origin('目标',obs[0]),origin('对照',obs[1])].filter(Boolean).join('　'));
    if (obs[2]) s+=row('原局部观察',esc(obs[2]));
    if (obs[3]) s+=row('原反例或限制',esc(obs[3]));
    s+=row('8.2 范围',esc(c.status+'。'+c.basis))+row('独立实现',esc(c.build))+row('怎样验收',esc(c.verify));
    s+=row('交付与成本',esc(c.target+'。'+c.effort))+row('继续查证',link('abilities.html#'+k,'能力与证据')+'　'+link('route.html#step-'+c.step,'任务 '+c.step)+'　'+link('engineering.html#step-'+c.step,'对应工程'));
    return more(k+' · '+c.title+'　'+c.depth+'　'+badge,tip('以下是能力整体的设计和验收条件。原观察只对应当时的模块、版本与断言。本段涉及其中一部分，实际效果和本人掌握另证。')+'<dl>'+s+'</dl>','x-ability');
  }
  function witnesses(f) {
    return list(f.infile).map(([id,ev]) => {
      let v = ev.map(([kind,n,[s,l,r]])=>esc(kind)+' '+mono(s)+'　'
        +(l?source(files[id],l):'前项')+' → '+(r?source(f,r):'本文件')+(n>1?' 等 '+n+' 处':'')).join('<br>');
      return row(id + (id>f.id ? ' · 合读' : ''),fileRef(id)+'<br>'+v);
    }).join('');
  }
  function fnDetails(t,parts) {
    const g=D.groups[t.g],f=files[t.f], ckeys=uniq(parts.flatMap(p=>p.only ? [p.only] : p.topicKeys));
    const draw=(nodes,reverse) => {
      const groups=new Map();
      for (const [k,l,tag] of nodes) {
        if (!groups.has(k)) groups.set(k,[]);
        groups.get(k).push([l,tag]);
      }
      const sorted=Array.from(groups.keys()).sort((x,y)=>fn[x].f.localeCompare(fn[y].f)||fn[x].order-fn[y].order);
      return sorted.map(k => {
        const src=reverse ? files[fn[k].f] : f;
        const where = groups.get(k).map(([l,tag])=>{
          const reg=tag==='注册对照' && list(src.reg).find(x=>x[0]===src.id && x[1]===l);
          return reg?source(src,l,null,'表项 L'+l)+' → '+source(src,reg[3],null,'注册 L'+reg[3]):(tag?esc(tag)+' ':'')+source(src,l);
        }).join(' · ');
        return '<li>'+fnRef(k)+'　'+where+'</li>';
      }).join('');
    };
    const inside=ln=>scope!==3||!t.cut||t.cut.some(([a,b])=>a<=ln&&ln<=b);
    const call=list(t.call).filter(x=>inside(x[1])), from=list(reverse[t.id]);
    const staticList=[
      [call,'本函数依赖',false],[from,'谁使用它',true]
    ].filter(([v])=>v.length).map(([v,label,r])=>more(label+' · '+uniq(v.map(x=>x[0])).length+' 个',tip('点击函数名查实现，右边的行号打开使用处。静态引用不保证这次运行进入该分支。')+'<ul>'+draw(v,r)+'</ul>')).join('');
    const other=list(t.other).filter(x=>inside(x[0])),decl=list(t.decl).filter(x=>inside(x[3]));
    const outer=other.length?more('接口及动态目标待核 · '+other.length,'<ul>'+other.map(([l,n,r])=>'<li>'+mono(n)+'　'+source(f,l)+'　'+esc(r)+'</li>').join('')+'</ul>'):'';
    const declarations=decl.length?more('前置类型和契约 · '+decl.length,'<ul>'+decl.map(([id,n,l,r])=>'<li>'+fileRef(id)+'　'+mono(n)+' '+source(files[id],l)+' → '+source(f,r)+'</li>').join('')+'</ul>'):'';
    const symbols=row('入口参数',terms(t.args))+row('类型线索',terms(t.types))+row('读字段',terms(t.read))
      +row('写字段',terms(t.write))+row('返回符号',terms(t.returns));
    let out='<div class="x-links">'+esc(f.id+' · '+f.p)+'　'+source(f,...showBounds(t))+'　'+anchor('source-reader','筛选与返回')+'</div>';
    if(t.study) {
      const group=topics[t.study];
      const related=group.caps.map(z=>link('gaps.html#gap-'+z,z+' '+D.titles[z])).join('　');
      const original = t.study[0]==='H' ? 'hax-original.html' : 'ds4-original.html';
      out+=tip(anchor('feature-'+t.study,topicName(t))+'　'+esc(group.stage)+'　'+anchor('read-'+t.study,'只看本组')+
        '　'+link(original+'#line-'+t.id,'查本函数执行行')+'　'+link(original+'#case-'+t.study,'原测试与断点'));
      if(scope===3){
        out+=more('本组学习目标和技术缺口',tip('以下为整组功能的研究范围。每个函数只承担部分职责。区段知识点和星级沿用原扩充版。')+related);
        if(t.cut)out+='<p class="note">本次只读 '+esc(deep.cuts[t.id])+' 行的浏览器启动确认。完整函数见 '+anchor('fn-'+t.id,'原扩充范围')+'。</p>';
      }else out+=tip(anchor('study-'+t.id,'查看深读范围和选段'));
    }
    if(previous) out+='<button type="button" class="x-ref" data-pop>← 返回刚才的位置</button>';
    if(t.first) out+='<p class="x-links">'+anchor('first-read','← 返回 hax 五处首读')+'</p>';
    out+='<p class="stamp">'+esc(t.g)+'　'+esc(g.title)+'</p>';
    if(t.ask)out+='<p class="x-question">'+esc(t.ask)+'</p>';
    if(t.scopeNote) {
      out+='<p>'+esc(t.scopeNote)+'</p>';
      if(list(t.related).length) out+='<div class="x-links">联读　'+t.related.map(k=>anchor('fn-'+k,fn[k].n)).join('　')+'</div>';
    }
    out+=more('这组函数共同解决什么问题', '<p>'+esc(g.job)+'</p>'+tip('对读　'+esc(g.why)+'。'+esc(t.role)+'。各函数只承担其中一部分。'));
    out+=tip('下列静态线索按完整函数列出，可能超出本次筛选。');
    if (t.ring) out+=tip('函数合读组 '+t.ring+'　先读相互调用的接口，再回查状态和退出条件。');
    if (symbols && !(scope===3 && t.cut)) out+=more('核对入参、字段、状态和返回值','<dl>'+symbols+'</dl>');
    for (const [c,q,n] of list(t.notes)) out+='<p class="note">'+esc(c+'　'+q+' '+n)+'</p>';
    out+=parts.map(p=>{
      const net=portion(p);
      const marks1=marks(f,p);
      const tag=ctx[p.topic];
      const positions=scope===0?p.r:scope===1?(p.matchRuns || p.e):scope===3?p.deepRuns:p.s;
      const seg=intervals(positions);
      const shown=(scope===1 || (scope===3 && t.cut)) && seg.length ? source(f,seg[0][0],seg[seg.length-1][1]) : source(f,p.a,p.b);
      const reading=p.only ? '原定位相交　'+esc(p.only)+' · '+esc(p.relation) :
        '职责主题　'+p.c.map(k=>esc(k+' '+D.titles[k])).join('、');
      const weight=ctx[p.why].startsWith('该处直接决定')?'核对本段与关键决策的关系，区分委托入口、校验与实际执行':ctx[p.why];
      const lines=(scope!==2 ? '本范围实际计入 '+positions+'。' : '')+'扩充净行位置 '+p.s+'。'+(p.v ? '静态条件外或待核 '+p.v+'。':'');
      return '<div class="x-band"><div class="x-pos">'+stars(p.star)+' '+shown+'　'+net+' 行　'+esc(p.note)+' · '+esc(p.role)+'</div>'
        +tip(reading)
        +'<p>'+esc(p.cut ? '观察交互线程何时收到请求，怎样提问与返回答复。' : t.scopeNote && t.parts.length===1 ? ctx[p.q] : tag)+'</p>'
        +tip(p.cut?'局部确认不保证所有工具经过审批。':esc(weight)+'。'+(t.scopeNote && t.parts.length===1 ? '' : esc(ctx[p.q])+'。'))
        +tip('扩充 '+p.h+' · 原业务 '+p.old+' · 原选段 '+p.picked+' · 主读及衔接 '+(p.w+p.m)+' · 静态条件可见 '+(p.h-p.alt)+' 行。')
        +(p.z.length?tip('相交原定位　'+p.z.map(z=>anchor(z,z)).join(' · ')):'')
        +more('计量位置与分支线索',tip('区段跨度和净行有别。仅按下列有效物理地址计入。条件、唤醒与释放依据静态特征定位，需回到源码核理由。')+'<p class="x-address">'+esc(lines)+'</p>'+(marks1?'<dl>'+marks1+'</dl>':''))
        +'</div>';
    }).join('');
    out+=declarations+staticList+outer;
    out+= '<p class="stamp">关联能力　/　企业、课程、原理和独立验收</p>' + ckeys.map(ability).join('');
    out+='<div class="links">'+anchor('source-reader','返回筛选')+link('contrast.html','同题对读')+source(f,t.a,t.b,'函数全段 ↗')+'</div>';
    return out;
  }
  let scope=deep ? 3 : 0, previous=null;
  const live = new Map();
  // Native fragment scrolling at first load may happen after the initial script.
  // Anchor the fragment at the actual heading while its record is visible.
  const locations = $('source-reader').querySelector('.x-targets');
  const locators = [...locations.querySelectorAll('span[id^="fn-"],span[id^="study-"]')];
  const portion = p=>[p.old,p.matchRuns ? size(p.matchRuns) : p.picked,p.h,p.deepNet||0][scope];
  const rescope = n => [D.count.旧目录,D.count.原选定,D.count.新版,deep?.files][n];
  function classify(f) {
    if(scope===1) return list(f.ranges).filter(a=>a[3]!=='接线').map(a=>a[0]+' '+a[3]).join(' · ');
    const titles=uniq(list(f.k).map(k=>D.groups[fn[k].g].title));
    if(scope===0 && f.caption) return f.caption;
    if (titles.length) return titles.slice(0,2).join('、') + (titles.length>2?' 等 '+titles.length+' 组':'');
    if(f.head) return '接口 · '+uniq(f.head.map(h=>h[0])).slice(0,3).join('、');
    return f.caption || '原范围';
  }
  function match(f,words,star,cap,group) {
    const exact=words.filter(w=>w.startsWith('=')).map(w=>w.slice(1));
    const query=words.filter(w=>!w.startsWith('=') && !filters[f.id].includes(w));
    const mask=scope===1 && cap ? selectedMask(f,cap,fields[4].value) : null;
    if(mask && !mask.all.length)return null;
    const parts=[], unmatched=[];
    const pass=s=>query.every(w=>s.includes(w));
    let total=0, different=0, historicTest=0,max=0,segments=0;
    let direct=0, near=0;
    function tally(pos) {
      direct+=size(intersect(pos,mask.target));
      near+=size(intersect(pos,mask.near));
    }
    for (const k of list(f.k)) {
      const t=fn[k];
      if(scope===3 && (!t.study || fields[5].value && fields[5].value!==t.study ||
         fields[6].value && fields[6].value!==topics[t.study].stage))continue;
      const groupWords=scope===3 ? ' '+lower(topicName(t)) : '';
      if ((group && t.g!==group) || !exact.every(word=>word===lower(t.n)||word===lower(k)))continue;
      const found=[];
      for (const p of t.parts) {
        if (!portion(p) || !pass(p.terms+groupWords))continue;
        if (star && !(star.endsWith('+') ? p.star>=Number(star[0]):p.star===Number(star)))continue;
        if (mask) {
          const pos=intersect(p.e,mask.all);
          if (!pos)continue;
          tally(pos);
          const directHit=intersect(pos,mask.target),nearHit=intersect(pos,mask.near);
          const relation=directHit && nearHit?'目标与相邻对照':directHit?'目标机制':'相邻对照';
          const z=uniq(mask.included.filter(r=>intersect(pos,intervals(r[8]))).map(r=>r[0]));
          found.push({...p,matchRuns:pos,only:cap,relation,z});
        } else if(scope===3 && t.cut) {
          const local=topics[t.study].caps;
          if(!cap || local.includes(cap)){
            const trace=Object.fromEntries(Object.entries(p.trace).map(([k,r])=>[k,intersect(r,t.cut)]).filter(([,r])=>r));
            found.push({...p,c:local,topicKeys:local,role:'浏览器启动确认',trace,cut:true});
          }
        } else if(!cap||p.topicKeys.includes(cap)) found.push(p);
      }
      if (!found.length)continue;
      const h=found.reduce((n,p)=>n+portion(p),0);
      total+=h;
      if(scope===2) different+=found.reduce((n,p)=>n+p.h-p.old,0);
      segments+=found.length;
      const rank=Math.max(...found.map(p=>p.star)); max=Math.max(rank,max);
      parts.push({k,found,h,rank});
    }
    if(!group && !star && scope<2) {
      for(const e of list(scope===0?f.extra:f.test)) {
        const hints=list(f.ranges).filter(r=>r[3]==='测试对照');
        if(!exact.every(word=>word===lower(e[0])))continue;
        if (!pass(lower([e[0],...hints.flatMap(r=>[r[0],r[4],...r[6],...r[7]])].join(' '))))continue;
        if (cap && scope===0)continue;
        const pos=mask?intersect(e[3],mask.all):e[3];
        if (!pos)continue;
        if (mask)tally(pos);
        total+=size(pos); if(scope===1)historicTest+=size(pos);
        const clipped=e.slice();clipped[3]=pos;unmatched.push(clipped);
      }
    }
    let legend=classify(f);
    const searchFiles = !query.length || pass(lower([legend,...list(f.ranges).map(r=>r[4])].join(' ')));
    const interfaceOnly = scope!==3 && !f.tot[scope] && searchFiles && !star&&!cap&&!group&&!exact.length;
    if(!total&&!interfaceOnly)return null;
    if(parts.length && (star||cap||group||query.length)){
      const headings=uniq(parts.map(p=>D.groups[fn[p.k].g].title));
      legend=headings.slice(0,2).join('、')+(headings.length>2?' 等 '+headings.length+' 组':'');
    }
    if(scope===3) {
      const choices=uniq(parts.map(p=>topicName(fn[p.k])));
      legend=choices.slice(0,2).join('、')+(choices.length>2?' 等 '+choices.length+' 组':'');
    }
    return {f,parts,unmatched,total,max,different,historicTest,legend,segments,direct,near};
  }
  function fileSummary(r) {
    const f=r.f;
    return '<summary><span class="x-id">'+f.id+'</span><span><code>'+esc(f.p)+'</code><span class="x-sub">'+esc(r.legend)+'</span></span>'
      + '<span class="x-meters">'+(r.max ? stars(r.max)+' ':'')+(r.total ? nums(r.total)+' 行' : (f.test?'测试另列':'接口'))
      + (f.old ? '<span class="x-sub">原 '+f.old+'</span>' : '<span class="x-sub">新增</span>')+'</span></summary>';
  }
  function bodyFile(r) {
    const f=r.f;let h='<div class="x-body">';
    if(previous)h+='<button type="button" class="x-ref" data-pop>← 返回刚才的位置</button>';
    const ranges=list(f.ranges);
    h+='<div class="x-links">'+source(f)+(f.old ? '　'+anchor('f'+f.old,'原编号 '+f.old+' 与旧读法') : '')+'　'+anchor('source-reader','返回筛选')+'</div>';
    h+=tip('文件全量对照　原业务 '+nums(f.tot[0])+' · 8.2 选段 '+nums(f.tot[1])+' · 原主读及衔接 '+nums(f.tot[3])+' · 扩充 '+nums(f.tot[2])+' 行。扩充比原业务另取 '+nums(f.tot[5])+' 行，原业务独有 '+nums(f.tot[6])+' 行。');
    if(f.meta)h+=more('静态分支口径',tip('预处理仅用于标注当前条件下的可见函数行。跨条件阅读取并集，平台构建另验。')+mono(ctx[f.meta-1]));
    const prior=list(f.prev),back=list(f.back);
    if (f.grp)h+= '<p class="note">文件合读 '+f.grp+'　先看类型、签名和数据归属，遇到后项回调先留接口，读完接收者再回查。</p>';
    if(prior.length||back.length) {
      const inside=id=>fileRef(id)+(live.has(id)?'':' <small>当前隐藏</small>');
      h+=more('前置 '+prior.length+' 份 · 合读回看 '+back.length+' 份',
        tip('显示的是完整前置关系。关键声明与首个使用位置可以直接查回。跳到被隐藏的前置后，可按“返回刚才的位置”。')
        + (prior.length?'<p>先读　'+prior.map(inside).join('　')+'</p>':'')
        + (back.length?'<p>回看　'+back.map(inside).join('　')+'</p>':'')+
        '<dl>'+witnesses(f)+'</dl>');
    }else h+=tip('在本篇依赖图中无另列的前置文件。先确认本地数据、所有权和对外约定。');
    if (f.used) h+=more('后续使用处 · '+f.used.length,f.used.map(fileRef).join('　'));
    if (f.head) {
      const table=f.head.map(([n,a,b,kind])=>'<li>'+source(f,a,b,n+' · '+lineName(a,b))+'　'+esc(kind)+'</li>').join('');
      h+=(r.parts.length?more('类型与接口 · '+f.head.length,'<ul>'+table+'</ul>'):
        '<p>先确认参数类型、状态归属、错误返回和释放责任，再从后续使用处追到业务结果。声明与宏只作接口阅读。</p><ul>'+table+'</ul>');
    }
    if(f.bindings)h+=more('静态函数表 · '+f.bindings.length,
      tip('表项只表示地址被登记。查具体调用还需看分派条件和运行证据。')+
      '<ul>'+f.bindings.map(([k,l,sym])=>'<li>'+source(f,l)+'　'+fnRef(k)+'</li>').join('')+'</ul>');
    if(f.reg)h+=more('注册和回调 · '+f.reg.length,'<ul>'+f.reg.map(([id,j,n,l,m,z])=>
      '<li>'+fileRef(id)+'　'+source(files[id],j,null,n+' · L'+j)+' → '+source(f,l,null,m+' · L'+l)+' '+esc(z)+'</li>').join('')+'</ul>');
    if(ranges.length)h+=more('原选段与衔接 · '+ranges.length,'<dl>'+ranges.map(([k,a,b,mode,n,lim,cs,v,s])=>
      row(k+'　'+mode,anchor(k,'原说明')+'　'+source(f,a,b)+' · '+size(s)+' 行。'+esc(n)+' '+esc(lim))).join('')+'</dl>');
    if (r.parts.length) {
      h+='<div class="x-banner">按依赖读函数　·　'+r.parts.length+' 个，'+r.segments+' 段</div>';
      h+=r.parts.map(({k,found,h,rank})=>{
        const t=fn[k],gu=D.groups[t.g],sub=scope===3 && t.cut?topics[t.study].title:found.length===1 && t.parts.length>1 ? ctx[found[0].topic] : gu.title;
        const extra=(found.length>1?' · '+found.length+' 段':'')+(scope===3?' · '+t.study:'');
        return '<details class="x-fn" data-key="'+k+'" id="entry-'+k+'"><summary><span class="x-id">'+String(t.order).padStart(3,'0')+'</span>'
          +'<span><code>'+esc(t.n)+'</code><span class="x-sub">'+esc(sub)+' · '+esc(found[0].role)+extra+(t.ring?' · 合读 '+t.ring:'')+'</span></span>'
          +'<span class="x-meters">'+stars(rank)+' '+nums(h)+' 行<span class="x-sub">'+lineName(...showBounds(t))+'</span></span></summary></details>';
      }).join('');
    }
    if(r.unmatched.length) {
      h+='<div class="x-banner">'+(scope===1?'上游测试对照 · 另列':'仅在原业务范围')+'</div><ul>'+
        r.unmatched.map(([n,a,b,s,reason])=>'<li>'+source(f,a,b,n+' · '+lineName(a,b))+'　'+size(s)+' 行　'+esc(reason||'测试定位')+tip('计入 '+esc(s))+'</li>').join('')+'</ul>';
    }
    return h+'<div class="links">'+anchor('source-reader','换一个范围或函数 ↑')+'　'+anchor('scope-diff','本仓新旧对照')+'</div></div>';
  }
  const scroll=(el,focus=false)=>{
    if(!el)return;
    if (focus)el.focus({preventScroll:true});
    requestAnimationFrame(()=>el.scrollIntoView({block:'start'}));
  };
  function openFile(el){
    if (!el.dataset.built) {
      el.insertAdjacentHTML('beforeend',bodyFile(live.get(el.dataset.index)));
      el.dataset.built='1';
    }
  }
  function openFn(el) {
    if (!el.dataset.built) {
      const t=fn[el.dataset.key];
      const pairs=live.get(t.f).parts.find(p=>p.k===t.id).found;
      el.insertAdjacentHTML('beforeend','<div class="x-piece">'+fnDetails(t,pairs)+'</div>');
      el.dataset.built='1';
    }
  }
  catalogue.addEventListener('toggle', event=>{
    const el=event.target;
    if(!el.open||!el.isConnected)return;
    if(el.classList.contains('x-file'))openFile(el);
    else if(el.classList.contains('x-fn'))openFn(el);
  },true);
  function display(){
    const [raw,star,chosen,group]=fields.map(el=>el.value);
    const query=lower(raw.trim()).split(/\s+/).filter(Boolean);
    const c=chosen||query.map(w=>w.toUpperCase()).find(w=>Object.hasOwn(all,w))||'';
    const parts=query.filter(w=>w.toUpperCase()!==c);
    const precise=scope===1 && !!c;
    $('xrel-wrap').hidden=!precise;
    if (!precise) fields[4].value='both';
    const stats={lines:0,func:0,seg:0,newly:0,tests:0,direct:0,near:0};
    for (const marker of locators) if(marker.parentElement!==locations) locations.append(marker);
    live.clear();let text='';
    for (const id of order) {
      const f=files[id];
      if(![f.old,f.orig,f.use,f.studyNet][scope])continue;
      const r=match(f,parts,star,c,group);
      if(!r)continue;
      live.set(id,r);
      stats.lines+=r.total;stats.direct+=r.direct;stats.near+=r.near;stats.func+=r.parts.length;stats.seg+=r.segments;
      stats.newly+=r.different;stats.tests+=r.historicTest;
      text+='<details class="x-file" id="path-'+id+'" data-index="'+id+'">'+fileSummary(r)+'</details>';
    }
    const n=live.size;
    if(scope===3 && !n && fields[6].value && fields[5].value && topics[fields[5].value].stage!==fields[6].value){
      catalogue.setAttribute('data-conflict','stage');
    }else catalogue.removeAttribute('data-conflict');
    const offer=precise && Object.values(fn).some(t=>t.parts.some(p=>p.topicKeys.includes(c)));
    const empty=offer ? '在当前条件下没有 8.2 原定位。可改看扩充版的同题实现，近似主题不代表已经验证。'
      : '没有匹配的文件。可以清除筛选，或试试另一个范围。';
    catalogue.innerHTML=text||'<p class="note">'+(catalogue.dataset.conflict ? '此功能组属于「'+esc(topics[fields[5].value].stage)+'」，请更改阅读层次。' : empty)+(offer?
      ' <button class="x-ref" type="button" data-recover="'+esc(c)+'">查看 '+esc(c)+' 的扩充关联，清除其余筛选</button>':'')+'</p>';
    counter.dataset.net=stats.lines;
    counter.dataset.total=n;
    counter.dataset.direct=stats.direct;
    counter.dataset.near=stats.near;
    counter.dataset.defs=stats.func;
    counter.dataset.pieces=stats.seg;
    const percent=(num,den)=>(Math.round(num*10000/den)/100).toFixed(2)+'%';
    const extra=scope===3?'　·　占自有 C 实现 '+percent(stats.lines,deep.own)+'　·　占本次选读 '+percent(stats.lines,deep.lines):
      scope===2?'　·　其中 '+nums(stats.newly)+' 行在原业务范围外':scope===1?'　·　含测试 '+stats.tests+' 行':'　·　指定测试在原目录单列';
    counter.innerHTML='<b>'+nums(stats.lines)+' 净行</b>　'+n+' / '+rescope(scope)+' 份文件'+(scope>=2?'　·　'+nums(stats.func)+' 个函数　·　'+nums(stats.seg)+' 段':'')+extra+
      (precise?'<div class="x-split">'+esc(c)+'　原目标 '+nums(stats.direct)+' 行　·　相邻对照 '+nums(stats.near)+' 行</div>':'');
    views.forEach(el=>el.setAttribute('aria-pressed',String(Number(el.dataset.view)===scope)));
    if(deep){
      $('dwhere').hidden=scope!==3;
      $('dstep').hidden=scope!==3;
    }
    $('xback').hidden=!previous;
    const modeGuide=[
      '原业务配置，保留原有接口和测试文件位置。查扩充后的实现请切换至“不去重8.2版本”。',
      '主读、按需及测试沿用 8.2 的 105 个区段。后补衔接另列，原主读与衔接可在新旧差异中核对。',
      '按本仓第一篇职责保留各分支。没有选中函数的接口文件只读约定。星级标在区段上，文件和函数显示当前最高等级。',
      '只计本次选中的实现。功能组和阅读层次按本轮研究划分。星级、知识点与业务职责仍按旧区段检索，未选依赖可点开查接口，查完可以返回。'
    ];
    const oldTests=c ? order.flatMap(id=>list(files[id].ranges).filter(x=>x[3]==='测试对照'&&x[6].concat(x[7]).includes(c)).map(x=>x[0])):[];
    const rule=precise?'只计原定位中与当前知识点对应的有效行。相邻对照仅帮助理解边界，不能当作目标实现。':
      c?'按职责主题、原定位相交或旁证查找。下列行数表示相关实现的阅读量。查原目标请切到 8.2 选定代码。':modeGuide[scope];
    const topic=scope===3 && fields[5].value;
    const about=topic?tip(anchor('feature-'+topic,topic+' '+topics[topic].title)+'　'+esc(topics[topic].stage)+' · 整组 '+nums(topics[topic].net)+' 行，其他筛选条件取交集。'):'';
    guide.innerHTML=about+tip(rule)+(oldTests.length?tip('上游测试单列　'+oldTests.map(t=>anchor(t,t)).join(' · ')+'。8.2 选定代码可查测试，扩充范围只计实际业务。'):'')+(c ? ability(c) : '')+(group?'<p class="note">'+esc(D.groups[group].job)+' '+esc(D.groups[group].why)+'</p>':'');
  }
  function clear() {fields.forEach(el=>{el.value='';});fields[4].value='both';}
  function atTarget(id) {
    const k=fn[id],num=k?k.f:id;
    const el=$('path-'+num);
    if(!el)return;
    openFile(el);el.open=true;
    if (k) {
      const e=$('entry-'+id); if(!e)return;
      const label=e.querySelector('summary');
      const marker=$((scope===3?'study-':'fn-')+id);
      if(marker) label.prepend(marker);
      openFn(e); e.open=true;scroll(label,true);
    } else scroll(el.querySelector('summary'),true);
  }
  function go(id,origin) {
    if (origin) previous={id:origin,scope,state:fields.map(el=>el.value),back:previous};
    const stay=origin && scope===3 && (fn[id] ? fn[id].study : files[id].studyNet);
    clear(); scope=stay ? 3 : fn[id] || files[id].use ? 2:0; display();atTarget(id);
  }
  function jump(){
    const h=location.hash.slice(1);
    if(deep && h.startsWith('chosen-') && files[h.slice(7)]?.studyNet){
      previous=null;clear();scope=3;display();atTarget(h.slice(7));return;
    }
    if(deep && h.startsWith('study-') && fn[h.slice(6)]?.study){
      previous=null;clear();scope=3;display();atTarget(h.slice(6));return;
    }
    if(deep && h.startsWith('read-') && Object.hasOwn(topics,h.slice(5))){
      previous=null;clear();scope=3;fields[5].value=h.slice(5);
      display();scroll($('source-reader'));return;
    }
    if (h.startsWith('fn-') && fn[h.slice(3)]) {previous=null;go(h.slice(3));return;}
    const key=h.slice(6);
    if (anchors.includes(h) || h.startsWith('skill-') && all[key]) {
      previous=null;clear();scope=anchors.includes(h)?anchors.indexOf(h):2;
      if(all[key] && h.startsWith('skill-')){
        fields[2].value=key;
        if(!Object.values(fn).some(t=>t.parts.some(p=>p.topicKeys.includes(key))))scope=1;
      }
      display();scroll($('source-reader'));
    }
  }
  catalogue.addEventListener('click',ev=>{
    const recover=ev.target.closest('[data-recover]');
    if(recover){
      previous=null;clear();scope=2;fields[2].value=recover.dataset.recover;
      history.replaceState(null,'','#skill-'+fields[2].value);
      display();scroll(fields[2],true);return;
    }
    if(ev.target.closest('[data-pop]')) {$('xback').click();return;}
    const ref=ev.target.closest('button[data-jump]');
    if (!ref)return;
    const el=ref.closest('.x-fn')||ref.closest('.x-file');
    go(ref.dataset.jump,el.dataset.key||el.dataset.index);
  });
  $('xback').addEventListener('click',()=>{
    if(!previous)return;
    const {id,scope:old,state,back}=previous;
    previous=back;scope=old;fields.forEach((e,i)=>{e.value=state[i];});display();atTarget(id);
  });
  $('xfold').addEventListener('click',()=>{display();scroll($('source-reader'));});
  $('xreset').addEventListener('click',()=>{previous=null;clear();display();history.replaceState(null,'','#'+anchors[scope]);});
  fields.forEach(el=>el.addEventListener('input',ev=>{
    if(!ev.isComposing) display();
  }));
  fields[0].addEventListener('compositionend',display);
  views.forEach(el=>el.addEventListener('click',()=>{
    previous=null;scope=Number(el.dataset.view);
    history.replaceState(null,'','#'+anchors[scope]);
    display();
  }));
  document.addEventListener('click',ev=>{
    const l=ev.target.closest('a[href^="#"]');
    if (ev.ctrlKey||ev.metaKey||ev.shiftKey||ev.altKey)return;
    if (l && l.hash===location.hash && (/^#(fn|study|read|chosen)-/.test(l.hash)||anchors.includes(l.hash.slice(1)))) {
      ev.preventDefault();jump();
    }
  });
  window.addEventListener('hashchange',jump);
  window.addEventListener('pageshow',() => {
    const target=location.hash.slice(1);
    if(!/^(fn|study)-/.test(target))return;
    const label=$('entry-'+target.slice(target.indexOf('-')+1))?.querySelector('summary');
    if(label)requestAnimationFrame(()=> {
      if(label.isConnected && label.parentElement.open && target===location.hash.slice(1))scroll(label);
    });
  });
  display();jump();
})();
