'use strict';
(() => {
  const {sha,pins,paths,panels,entries,topics,focus} = readerData;
  const byId = id => document.getElementById(id);
  const all = (q,root=document) => Array.from(root.querySelectorAll(q));
  const main = byId('reading'), rail = byId('locator'), nav = byId('locations');
  const lookup = byId('lookup'), matches = byId('matches'), contents = byId('contents');
  const menu = byId('menu'), shade = byId('shade'), close = byId('close');
  const small = matchMedia('(max-width:48rem)');
  const panel = byId('panel'), welcome = byId('welcome');
  const links = new Map(all('a[href^="#"]',contents).map(el=>[el.hash.slice(1),el]));
  const basename = name => name.split('/').pop();
  function node(tag, txt, css) {
    const n = document.createElement(tag);
    if (txt != null) n.textContent = txt;
    if (css) n.className = css;
    return n;
  }

  // The only table of contents lives on the left. On a phone it is a dismissible drawer.
  const opened = () => document.body.classList.contains('menushown');
  function keepVisible(a) {
    if (!a || !matches.hidden || (small.matches && !opened())) return;
    const area=nav.getBoundingClientRect(), row=a.getBoundingClientRect();
    if (row.top < area.top || row.bottom > area.bottom) {
      nav.scrollTop += row.top-area.top-area.height*.35;
    }
  }
  const symbols = row => Array.isArray(row[1]) ? row[1] : [row[1]];
  const label = row => symbols(row)[0]+(symbols(row).length>1?' 等 '+symbols(row).length+' 项':'');
  const ranges = row => row[6] || [[row[2],row[3]]];
  const inRange = (runs,line) => runs.some(([a,b])=>a<=line && line<=b);
  const subjects = row => row[5]?.map(t=>topics[t]) || [];
  const files = Object.keys(entries);
  let selected;
  function setActive(id,n) {
    selected?.removeAttribute('aria-current');
    selected=links.get(id);
    selected?.setAttribute('aria-current','location');
    menu.dataset.now=n?basename(paths[n]):'ds4 源码阅读';
    const points=byId('points');
    points.replaceChildren();
    rail.querySelector('.notebook').hidden=!n;
    if(n) {
      const edit=byId('edit-note');
      edit.href='https://github.com/OsakaKasugaAyumu/AI-Learning/edit/main/notes/ds4/'+paths[n]+'.md';
      edit.setAttribute('aria-label','写公开笔记 · '+paths[n]);
      byId('current-file').textContent=basename(paths[n]);
      byId('review').href='../ds4-notes/index.html#F'+n;
      byId('in-file').hidden=id!=='F'+n;
      if(id==='F'+n) {
        for(const key of focus[n]) {
          const row=entries[n].find(r=>r[0]===key || symbols(r).includes(key));
          if(!row)continue;
          const a=node('a',row[0]===key?row[1]:key);
          a.href='#'+row[0];
          if(byId(row[0]))a.setAttribute('aria-current','location');
          points.append(a);
        }
      }
    }
    points.hidden=!points.childElementCount;
    if(!id)nav.scrollTop=0;
    keepVisible(selected);
  }
  function drawer(show,restore=false) {
    const on=small.matches && show;
    document.body.classList.toggle('menushown',on);
    menu.setAttribute('aria-expanded', String(on));
    shade.hidden=!on;
    main.inert=on;
    menu.inert=on;
    if(on) {
      rail.setAttribute('role','dialog');
      rail.setAttribute('aria-modal','true');
      keepVisible(selected);
      close.focus({preventScroll:true});
    } else {
      rail.removeAttribute('role');
      rail.removeAttribute('aria-modal');
      if(restore) menu.focus({preventScroll:true});
    }
  }
  menu.addEventListener('click',()=>drawer(true));
  shade.addEventListener('click',()=>drawer(false,true));
  close.addEventListener('click',()=>drawer(false,true));
  small.addEventListener('change',()=>{drawer(false);keepVisible(selected);});

  // Search positions, never source files. Build the lookup table only on the first query.
  const clean = s => s.toLowerCase().trim().replace(/\(\)$/,'');
  const plain = s => s.replace(/<[^>]+>/g,' ').replace(/\s+/g,' ').trim();
  function makeIndex() {
    const result=[];
    for (const a of all('.jump',contents)) {
      const id=a.hash.slice(1), text=panels[id], title=a.textContent.trim();
      const name=text.match(/<h2>.*?<code>(.*?)<\/code>/)?.[1]||title;
      result.push({label:name,id,detail:'开篇 · '+title,rank:0,text:clean(title+' '+plain(text))});
    }
    for(const n of files) {
      const path=paths[n], id='F'+n;
      result.push({label:basename(path),id,file:n,rank:1,
        detail:n+' · '+panels[id].match(/<b>([^<]+)/)[1].replace(/。$/,''),
        text:clean(n+' '+id+' '+path+' '+plain(panels[id]))});
      for(const row of entries[n]) {
        const ref='L'+row[2], tags=subjects(row).join(' ')||'声明与类型';
        for(const name of symbols(row)) {
          result.push({id:row[0],label:name,file:n,rank:row[5]?2:3,ranges:ranges(row),
            text:clean([n,path,name,row[0],ref,tags,row[7]].join(' ')),
            detail:n+' · '+basename(path)+' · '+ref});
        }
      }
    }
    return result;
  }
  const hitList=byId('hit-list'), batch=24;
  let savedScroll=0, searchIndex;
  function search(offset=0) {
    const value=clean(lookup.value);
    if(!value) {
      if(!matches.hidden) {
        searchIndex=null;
        matches.hidden=true;contents.hidden=false;
        hitList.replaceChildren();nav.scrollTop=savedScroll;
        keepVisible(selected);
      }
      return;
    }
    searchIndex ||= makeIndex();
    if(matches.hidden)savedScroll=nav.scrollTop;
    matches.hidden=false;contents.hidden=true;
    const loc=/^(.+?)(?:#l|:l?)([0-9]+)$/.exec(value);
    const terms=(loc?loc[1]:value).split(/\s+/);
    const line=loc && Number(loc[2]);
    const scope=files.includes(terms[0]) ? terms.shift() : null;
    const found=searchIndex.filter(r=>(!scope || r.file===scope) && terms.every(word=>r.text.includes(word)) &&
      (!loc || (r.ranges && inRange(r.ranges,line))));
    if(loc) {
      const unique=new Map(found.map(r=>[r.id,r]));
      found.length=0;
      for(const item of unique.values())found.push(item);
    }
    function score(r) {
      const name=r.label.toLowerCase();
      return (name===value?0:name.startsWith(value)?4:name.includes(value)?8:12)+r.rank;
    }
    if(!scope||terms.length)found.sort((a,b)=>score(a)-score(b));
    const end=Math.min(found.length,offset+batch);
    byId('match-status').textContent=found.length ? (found.length>batch?(offset+1)+'–'+end+' / ':'')+found.length+' 处位置' : '没找到，试试 api_turn 或 025。';
    const frag=document.createDocumentFragment();
    for (const r of found.slice(offset,end)) {
      const a=node('a');
      a.href='#'+r.id+(loc?':'+line:'');
      a.append(node('b',loc?basename(paths[r.file])+':'+line:r.label),
        node('small',loc?r.label:r.detail));
      frag.append(a);
    }
    for(const [title,start] of [['上一页',offset-batch],['下一页',end]]) {
      if(start<0 || start>=found.length)continue;
      const button=node('button',title);
      button.addEventListener('click',()=>{search(start);hitList.querySelector('a')?.focus();});
      frag.append(button);
    }
    hitList.replaceChildren(frag);nav.scrollTop=0;
  }
  byId('in-file').addEventListener('click',()=>{
    lookup.value=selected.hash.slice(2)+' ';
    search();lookup.focus();
  });
  function clearSearch(){lookup.value='';search();}
  lookup.addEventListener('input',()=>search());
  lookup.addEventListener('keydown',ev=>{
    if (ev.isComposing) return;
    if (ev.key==='Enter' && hitList.firstElementChild) {
      ev.preventDefault();hitList.firstElementChild.click();
    } else if (ev.key==='ArrowDown' && hitList.firstElementChild) {
      ev.preventDefault();hitList.firstElementChild.focus();
    }
  });
  hitList.addEventListener('keydown',ev=>{
    if (ev.key==='ArrowDown' || ev.key==='ArrowUp') {
      ev.preventDefault();
      if(ev.key==='ArrowDown')ev.target.nextElementSibling?.focus();
      else (ev.target.previousElementSibling||lookup).focus();
    }
  });
  document.addEventListener('keydown',ev=>{
    if (ev.isComposing) return;
    if (ev.key==='Escape') {
      if (lookup.value) {clearSearch();lookup.focus();}
      else if (opened()) drawer(false,true);
      else lookup.blur();
    }
    if (ev.key==='/' && ev.target!==lookup && !ev.metaKey && !ev.altKey && !ev.ctrlKey) {
      ev.preventDefault();
      if (small.matches && !opened()) drawer(true);
      lookup.focus();lookup.select();
    }
    if(!opened() && !ev.altKey && !ev.metaKey && !ev.ctrlKey &&
       (ev.target===main || ev.target===document.body)) {
      const rel=ev.key==='ArrowRight'?'next':ev.key==='ArrowLeft'?'prev':null;
      if(rel)panel.querySelector('a[rel="'+rel+'"]')?.click();
    }
    if (ev.key==='Tab' && opened()) {
      const list=all('a,button,input',rail).filter(a=>a.getClientRects().length);
      const first=list[0], last=list.at(-1);
      if(ev.shiftKey&&ev.target===first){ev.preventDefault();last.focus();}
      if(!ev.shiftKey&&ev.target===last){ev.preventDefault();first.focus();}
    }
  });

  // A new file releases the previous response and stops any transfer still in flight.
  let slot, generation=0;
  function release() {
    slot?.controller.abort();
    slot=null;
  }
  async function request(url,headers,ms,signal) {
    if(signal.aborted)throw Error('cancelled');
    const controller=new AbortController(), stop=()=>controller.abort();
    signal.addEventListener('abort',stop,{once:true});
    const timer=setTimeout(stop,ms);
    try {
      const response=await fetch(url,{headers,signal:controller.signal,credentials:'omit',referrerPolicy:'no-referrer'});
      if(!response.ok)throw Error('network');
      return new Uint8Array(await response.arrayBuffer());
    } finally {
      clearTimeout(timer);
      signal.removeEventListener('abort',stop);
    }
  }
  async function source(path,signal) {
    if(!Object.hasOwn(pins,path) || !crypto.subtle) throw Error('integrity');
    let bytes;
    try {
      bytes=await request('https://raw.githubusercontent.com/antirez/ds4/'+sha+'/'+path,{},12000,signal);
    } catch(error) {
      if(signal.aborted || !navigator.onLine)throw error;
      bytes=await request('https://api.github.com/repos/antirez/ds4/contents/'+path+'?ref='+sha,
        {Accept:'application/vnd.github.raw+json'},15000,signal);
    }
    if(signal.aborted)throw Error('cancelled');
    const digest=new Uint8Array(await crypto.subtle.digest('SHA-256',bytes));
    if(signal.aborted)throw Error('cancelled');
    const hex=Array.from(digest,v=>v.toString(16).padStart(2,'0')).join('');
    if(hex!==pins[path])throw Error('integrity');
    // Keep one verified byte buffer. Decode only the lines in the current view.
    const starts=[0], decoder=new TextDecoder('utf-8',{fatal:true});
    for(let i=bytes.indexOf(10);i!==-1;i=bytes.indexOf(10,i+1))starts.push(i+1);
    return n=>{
      if(n<1 || n>starts.length)throw Error('range');
      let stop=n===starts.length?bytes.length:starts[n]-1;
      if(stop>starts[n-1] && bytes[stop-1]===13)stop--;
      return decoder.decode(bytes.subarray(starts[n-1],stop));
    };
  }
  // Small lexical accents. Use text nodes even for strings containing HTML.
  const token=/(\/\*.*?(?:\*\/|$)|\/\/.*)|("(?:[^"\\]|\\.)*"|'(?:[^'\\]|\\.)*')|\b(static|const|struct|union|typedef|enum|void|bool|char|int|unsigned|size_t|uint32_t|int64_t|uint64_t|long|double|float|return|if|else|while|do|for|switch|case|break|continue|default|goto|true|false|NULL|sizeof|def|assert|elif|not|and|or|in)\b|(\b[A-Za-z_]\w*)(?=\s*\()/g;
  function paint(row, text, comment) {
    let start=0;
    if(comment) {
      const end=text.indexOf('*/');
      if(end===-1){row.append(node('span',text,'comment'));return true;}
      start=end+2;
      row.append(node('span',text.slice(0,start),'comment'));
      comment=false;
    }
    token.lastIndex=start;
    for(let m; (m=token.exec(text));) {
      const [match,cm,str,kw]=m;
      if(m.index>start)row.append(text.slice(start,m.index));
      row.append(node('span',match,cm?'comment':str?'literal':kw?'keyword':'method'));
      if(cm?.startsWith('/*')&&!cm.endsWith('*/')) comment=true;
      start=token.lastIndex;
    }
    if (start<text.length)row.append(text.slice(start));
    return comment;
  }
  function populate(box,lineAt) {
    const ranges=box.dataset.lines.split(',').map(pair=>pair.split('-').map(Number));
    const mark=new Set((box.dataset.mark||'').split(',').map(Number));
    const content=document.createDocumentFragment();
    for(const [a,b] of ranges) {
      if(a<1||b<a||b-a>=limit) throw Error('range');
      if(content.hasChildNodes()) {
        const cut=node('div',null,'line cut');
        cut.append(node('span','…'));content.append(cut);
      }
      let comment=false;
      for(let i=a;i<=b;i++) {
        const row=node('div',null,mark.has(i)?'line marked':'line');
        row.dataset.n=i;
        const text=node('span');
        comment=paint(text,lineAt(i),comment);
        row.append(text);content.append(row);
      }
    }
    return content;
  }

  async function show(path,serial,line) {
    if(!slot) {
      const controller=new AbortController();
      slot={path,controller,ready:source(path,controller.signal)};
    }
    try {
      const lineAt=await slot.ready;
      if(serial!==generation)return;
      for(const box of all('.listing',panel)) {
        box.replaceChildren(populate(box,lineAt));box.classList.add('resolved');
      }
      if(line) {
        const row=panel.querySelector('.line[data-n="'+line+'"]');
        if(row) {
          row.classList.add('located');
          row.scrollIntoView({block:'center'});
        }
      }
    } catch(error) {
      if(serial!==generation)return;
      release();
      for(const box of all('.listing',panel)) {
        const warning=error.message==='integrity' || error.message==='range';
        const message=node('p',warning?'源码校验未通过。':'未能加载源码。','unavailable');
        message.append('可通过上方行号查看原文。');
        const button=node('button','重试');
        button.type='button';button.addEventListener('click',render);
        message.append(button);box.classList.add('resolved','failed');
        box.replaceChildren(message);
      }
    }
  }

  // Page over selected lines, not the enclosing interval: model-only gaps must stay out.
  const limit=96;
  function windows(row) {
    const pages=[];
    let left=0;
    for(const [from,to] of ranges(row)) {
      for(let i=from;i<=to;) {
        if(!left) {pages.push([]);left=limit;}
        const end=Math.min(to,i+left-1);
        pages.at(-1).push([i,end]);
        left-=end-i+1;i=end+1;
      }
    }
    return pages;
  }
  const partKey=(id,i)=>id+(i?'~'+(i+1):'');
  function turn(previous,next,status) {
    const bar=node('div',null,'turn-page');
    for(const [rel,item] of [['prev',previous],['next',next]]) {
      if(item) {
        const a=node('a',item[1]);
        a.href='#'+item[0];a.rel=rel;
        if(item[2])a.title=item[2];
        bar.append(a);
      } else bar.append(node('span'));
      if(rel==='prev')bar.append(node('span',status));
    }
    return bar;
  }
  function drawEntry(section,n,i,part,line) {
    const list=entries[n], row=list[i], pages=windows(row);
    const p=line?pages.findIndex(r=>inRange(r,line)):part;
    if(!pages[p])return false;
    const runs=pages[p], first=runs[0][0], last=runs.at(-1)[1];
    const entry=node('article',null,'entry');
    entry.id=row[0];
    const head=node('div',null,'plate'), title=node('h3');
    title.append(node('span',row[5]?String(row[4]).padStart(3,'0'):row[4]),node('code',label(row)));
    const ref=node('a','L'+first+(last>first?'–'+last:'')+' ↗','original');
    ref.href='https://github.com/antirez/ds4/blob/'+sha+'/'+paths[n]+'#L'+first+(last>first?'-L'+last:'');
    ref.target='_blank';ref.rel='noopener noreferrer';
    ref.setAttribute('aria-label','GitHub 原文 '+paths[n]+' '+ref.textContent);
    head.append(title,ref);entry.append(head);
    const tags=subjects(row);
    if(tags.length) {
      const topic=tags.length<=2?tags.join(' · '):tags[0]+'等 '+tags.length+' 个主题';
      entry.append(node('p',topic+(row[6]?' · 只显示第一篇选段':''),'context'));
    }
    if(row[7])entry.append(node('p',row[7],'guide'));
    const box=node('div',null,'listing');
    box.dataset.path=paths[n];box.dataset.lines=runs.map(v=>v.join('-')).join(',');
    box.setAttribute('role','group');box.setAttribute('aria-label',label(row)+' · '+box.dataset.lines);
    box.style.setProperty('--rows',runs.reduce((s,[a,b])=>s+b-a+1,runs.length-1));
    box.append(node('p','正在读取固定版本的源码…','loading'));
    const prev=p?[partKey(row[0],p-1),'← 上一段']:i?[partKey(list[i-1][0],windows(list[i-1]).length-1),'← 上一处',label(list[i-1])]:null;
    const next=p+1<pages.length?[partKey(row[0],p+1),'下一段 →']:i+1<list.length?[list[i+1][0],'下一处 →',label(list[i+1])]:null;
    const count=pages.length>1?'第 '+(p+1)+' / '+pages.length+' 段':(i+1)+' / '+list.length+' 处';
    const pager=turn(prev,next,count);
    if(pages.length>1)entry.append(pager.cloneNode(true));
    entry.append(box);
    if(prev || next)entry.append(pager);
    section.querySelector('.takeaway').before(entry);
    return true;
  }

  // One address, one mounted panel. No scroll observer or speculative loads.
  const steps=all('.jump',contents).map(a=>a.hash.slice(1));
  function render() {
    const serial=++generation;
    const match=/^#([\w-]+)(?:~([1-9]\d*)|:([1-9]\d*))?$/.exec(location.hash);
    let id=match?.[1]||'top', index=0;
    const part=Number(match?.[2]||1)-1, line=Number(match?.[3]||0);
    if(!Object.hasOwn(panels,id) && id!=='top') {
      for(const n of files) {
        index=entries[n].findIndex(row=>row[0]===id);
        if(index!==-1){id='F'+n;break;}
      }
    }
    panel.replaceChildren();
    welcome.hidden=Object.hasOwn(panels,id);
    if(!welcome.hidden) {
      release();setActive(null,null);
      document.title='ds4 源码阅读 · 第一篇';
      window.scrollTo(0,0);return;
    }
    // Only static, escaped book markup from the generator. Upstream bytes use text nodes.
    panel.innerHTML=panels[id];
    const section=panel.firstElementChild, n=section.dataset.file;
    if(section.classList.contains('file-read')) {
      if(line && match[1]===id)index=entries[n].findIndex(row=>inRange(ranges(row),line));
      if(index<0 || !drawEntry(section,n,index,part,line)) {
        const msg=node('p','这个位置不在第一篇选段中。','takeaway');
        const a=node('a','查看本文件第一处');a.href='#'+id;
        msg.append(a);section.querySelector('.takeaway').replaceWith(msg);
      }
    } else if(steps.includes(id)) {
      const i=steps.indexOf(id);
      section.append(turn(i?[steps[i-1],'← 上一节']:null,i+1<steps.length?[steps[i+1],'下一节 →']:null,(i+1)+' / '+steps.length));
    }
    setActive(id,n);
    document.title=(section.querySelector('h3 code')?.textContent||section.querySelector('h2').textContent)+' · ds4 源码阅读';
    window.scrollTo(0,0);
    const path=section.querySelector('.listing')?.dataset.path;
    if(slot && slot.path!==path)release();
    if(path)show(path,serial,line);
  }
  document.addEventListener('click',ev=>{
    const a=ev.target.closest('a[href^="#"]');
    if(!a || ev.metaKey || ev.ctrlKey || ev.shiftKey || ev.altKey || ev.button!==0)return;
    ev.preventDefault();
    if(opened())drawer(false);
    if(a.hash!=='#reading') {
      const hash=a.hash;
      clearSearch();
      if(location.hash!==hash)history.pushState(null,'',hash);
      render();
    }
    main.focus({preventScroll:true});
  });
  if('scrollRestoration' in history)history.scrollRestoration='manual';
  window.addEventListener('hashchange',()=>{
    if(opened())drawer(false);
    clearSearch();render();
  });
  document.documentElement.classList.add('enhanced');
  for(const el of [menu,close,lookup.parentElement])el.hidden=false;
  render();
})();
