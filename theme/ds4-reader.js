'use strict';
(() => {
  const {sha,pins,paths} = readerData;
  const byId = id => document.getElementById(id);
  const all = (q,root=document) => Array.from(root.querySelectorAll(q));
  const main = byId('reading'), rail = byId('locator'), nav = byId('locations');
  const lookup = byId('lookup'), matches = byId('matches'), contents = byId('contents');
  const menu = byId('menu'), shade = byId('shade'), close = byId('close');
  const small = matchMedia('(max-width:48rem)');
  const chapters = all('section[id]', main);
  const links = new Map(all('a[href^="#"]',contents).map(el=>[el.hash.slice(1),el]));
  const basename = name => name.split('/').pop();
  const entryById = id => byId(id)?.closest('article,section');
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
  let selected, current;
  function setActive(section) {
    if (current===section) return;
    current=section;
    selected?.removeAttribute('aria-current');
    selected=links.get(section.id);
    selected?.setAttribute('aria-current','location');
    const id = section.dataset.file;
    const n = id || '025';
    const title = basename(paths[n]);
    const edit = byId('edit-note');
    edit.href = 'https://github.com/OsakaKasugaAyumu/AI-Learning/edit/main/notes/ds4/'+paths[n]+'.md';
    edit.setAttribute('aria-label','写公开笔记 · '+paths[n]);
    byId('current-file').textContent=title;
    byId('review').href='../ds4-notes/index.html#F'+n;
    menu.dataset.now=id?title:'ds4 源码阅读';
    // On a long file, keep its two to four suggested reading points within reach.
    const points=byId('points');
    points.replaceChildren();
    for (const hint of all('.targets code',section)) {
      const key=hint.dataset.key;
      const dest=byId(key)||section.querySelector('[data-symbols~="'+CSS.escape(key)+'"]');
      if(!dest)continue;
      const anchor=node('a',hint.textContent);
      anchor.href='#'+dest.id;
      points.append(anchor);
    }
    points.hidden=!points.childElementCount;
    keepVisible(selected);
  }
  function sync() {
    let lo=0, hi=chapters.length;
    const y = Math.max(85,innerHeight*.23);
    while(lo<hi) {
      const m=(lo+hi)>>1;
      if(chapters[m].getBoundingClientRect().top<=y) lo=m+1;
      else hi=m;
    }
    const end=scrollY+innerHeight>=document.documentElement.scrollHeight-2;
    setActive(end ? chapters[chapters.length-1] : chapters[Math.max(0,lo-1)]);
  }
  let raf;
  function schedule() {
    if (!raf) raf=requestAnimationFrame(()=>{raf=0;sync();});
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
  window.addEventListener('resize',schedule,{passive:true});
  window.addEventListener('scroll',schedule,{passive:true});
  window.addEventListener('pageshow',schedule);

  // Searching moves to a point in the same document and never hides any code.
  const clean = s => s.toLowerCase().trim().replace(/\(\)$/,'');
  const rows=[];
  for (const section of chapters) {
    const n=section.dataset.file;
    if(!section.classList.contains('file-read')) {
      const title=links.get(section.id).textContent.trim();
      if (section.id!=='edition' && section.id!=='catalogue') {
        const label=section.querySelector('h2 code')?.textContent||title;
        rows.push({label, id:section.id, detail:'开篇 · '+title, file:n, rank:0,
          text:clean([label,title,section.querySelector('p').textContent].join(' '))});
      }
      continue;
    }
    const file=paths[n];
    rows.push({label:basename(file), id:section.id, detail:n+' · '+section.querySelector('p:nth-of-type(2) b').textContent.replace(/。$/,''),
      file:n, rank:1,text:clean(n+' '+section.id+' '+file+' '+section.querySelector('p:nth-of-type(2)').textContent)});
    for (const article of all('.entry',section)) {
      const symbols=article.dataset.symbols?.split(' ')||[article.querySelector('h3 code').textContent];
      const ref=article.querySelector('.original').textContent.split('–')[0].replace(' ↗','');
      const subject=article.dataset.topics||article.querySelector('.context')?.textContent||'声明与类型';
      const ranges=article.querySelector('.listing').dataset.lines.split(',').map(v=>v.split('-').map(Number));
      for (const label of symbols) {
        rows.push({id:article.id, label, file:n, rank:article.dataset.symbols?3:2, ranges,
          text:clean([n,file,label,article.id,ref,subject,article.querySelector('.guide')?.textContent||''].join(' ')),
          detail:n+' · '+basename(file)+' · '+ref});
      }
    }
  }
  const hitList=byId('hit-list');
  let savedScroll=0;
  function search() {
    const value=clean(lookup.value);
    if(!value) {
      if (!matches.hidden) {
        matches.hidden=true;contents.hidden=false;
        hitList.replaceChildren();nav.scrollTop=savedScroll;
        keepVisible(selected);
      }
      return;
    }
    if (matches.hidden) savedScroll=nav.scrollTop;
    matches.hidden=false;contents.hidden=true;
    const loc=/^(.+?)(?:#l|:l?)([0-9]+)$/.exec(value);
    const terms=(loc?loc[1]:value).split(/\s+/);
    const line=loc && Number(loc[2]);
    const found=rows.filter(r=>terms.every(word=>r.text.includes(word)) &&
      (!loc || r.ranges?.some(([a,b])=>a<=line&&line<=b)));
    if (loc) {
      const unique=new Map(found.map(r=>[r.id,r]));
      found.length=0;
      for(const item of unique.values())found.push(item);
    }
    function score(r){
      const name=r.label.toLowerCase();
      return (name===value?0:name.startsWith(value)?4:name.includes(value)?8:12)+r.rank;
    }
    found.sort((a,b)=>score(a)-score(b));
    byId('match-status').textContent=found.length ? found.length+' 处位置' : '没找到，试试 api_turn 或 025。';
    const frag=document.createDocumentFragment();
    for (const r of found) {
      const a=node('a');
      a.href='#'+r.id+(loc?':'+line:'');
      a.append(node('b',loc?basename(paths[r.file])+':'+line:r.label),
        node('small',loc?byId(r.id).querySelector('h3 code').textContent:r.detail));
      frag.append(a);
    }
    hitList.replaceChildren(frag); nav.scrollTop=0;
  }
  function clearSearch() {lookup.value='';search();}
  lookup.addEventListener('input',search);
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
    if (ev.key==='Tab' && opened()) {
      const list=all('a,button,input',rail).filter(a=>a.getClientRects().length);
      const first=list[0], last=list.at(-1);
      if(ev.shiftKey&&ev.target===first){ev.preventDefault();last.focus();}
      if(!ev.shiftKey&&ev.target===last){ev.preventDefault();first.focus();}
    }
  });
  rail.addEventListener('click',ev=>{
    const a=ev.target.closest('a[href^="#"]');
    if(!a || ev.metaKey || ev.ctrlKey || ev.shiftKey || ev.altKey || ev.button!==0)return;
    const hash=a.hash, id=hash.slice(1).split(':')[0], target=byId(id);
    if(!target)return;
    ev.preventDefault();
    if (opened()) drawer(false);
    clearSearch();
    if (location.hash!==hash) location.hash=hash;
    else if (hash.includes(':')) seek();
    else target.scrollIntoView({block:'start'});
    main.focus({preventScroll:true});
    setActive(entryById(id)?.closest('section')||chapters[0]);
    schedule();
  });
  // Accept a shared function-and-line address even before the code is in the DOM.
  let pending=null;
  function seek() {
    pending=null;
    document.querySelector('.located')?.classList.remove('located');
    const address=/^#([\w-]+):(\d+)$/.exec(location.hash);
    if(!address)return;
    const box=byId(address[1])?.querySelector('.listing');
    if(!box)return;
    const row=box.querySelector('.line[data-n="'+address[2]+'"]');
    if(row) {
      row.classList.add('located');
      row.scrollIntoView({block:'center'});
    } else {
      pending=box;
      box.closest('article')?.scrollIntoView({block:'start'});
    }
  }
  window.addEventListener('hashchange',()=>{seek();schedule();});

  // Fetch plain text only from the allowlisted GitHub commit. No repository code runs here.
  const requests=new Map();
  async function request(url,headers,ms) {
    const abort=new AbortController(), timeout=setTimeout(()=>abort.abort(),ms);
    try {
      const response=await fetch(url,{headers,signal:abort.signal,credentials:'omit',referrerPolicy:'no-referrer'});
      if(!response.ok)throw Error('network');
      return await response.arrayBuffer();
    } finally {
      clearTimeout(timeout);
    }
  }
  async function source(path) {
    if(!Object.hasOwn(pins,path) || !crypto.subtle) throw Error('integrity');
    let bytes;
    try {
      bytes=await request('https://raw.githubusercontent.com/antirez/ds4/'+sha+'/'+path,{},12000);
    } catch(error) {
      if(!navigator.onLine)throw error;
      bytes=await request('https://api.github.com/repos/antirez/ds4/contents/'+path+'?ref='+sha,
        {Accept:'application/vnd.github.raw+json'},15000);
    }
    const digest=new Uint8Array(await crypto.subtle.digest('SHA-256',bytes));
    const hex=Array.from(digest,v=>v.toString(16).padStart(2,'0')).join('');
    if(hex!==pins[path]) throw Error('integrity');
    return new TextDecoder('utf-8',{fatal:true}).decode(bytes).split(/\r?\n/);
  }
  function read(path) {
    if(!requests.has(path)) requests.set(path, source(path));
    return requests.get(path);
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
  function populate(box,lines) {
    const ranges=box.dataset.lines.split(',').map(pair=>pair.split('-').map(Number));
    const mark=new Set((box.dataset.mark||'').split(',').map(Number));
    const content=document.createDocumentFragment();
    for(const [a,b] of ranges) {
      if(a<1||b>lines.length||b<a) throw Error('range');
      if(content.hasChildNodes()) {
        const cut=node('div',null,'line cut');
        cut.append(node('span','…'));content.append(cut);
      }
      let comment=false;
      for(let i=a;i<=b;i++) {
        const row=node('div',null,mark.has(i)?'line marked':'line');
        row.dataset.n=i;
        const text=node('span');
        comment=paint(text,lines[i-1],comment);
        row.append(text);content.append(row);
      }
    }
    return content;
  }
  // Reserve line heights while waiting. Compensate for wrapping above the reading point.
  function replace(box,content) {
    const before=box.getBoundingClientRect();
    box.replaceChildren(content);box.classList.add('resolved');
    // A previous code block can extend a few pixels underneath the mobile menu
    // even though it sits entirely above the target. Keep the heading anchored.
    if(before.bottom<=parseFloat(getComputedStyle(document.documentElement).scrollPaddingTop)+1) {
      const delta=box.getBoundingClientRect().height-before.height;
      if(delta) window.scrollBy(0,delta);
    }
    schedule();
  }
  const failed=new Set();
  function retry(path) {
    requests.delete(path);
    for (const box of failed) {
      if(box.dataset.path!==path) continue;
      failed.delete(box);box.classList.remove('failed');
      box.replaceChildren(node('p','正在重新读取…','loading'));
      observer.observe(box);
    }
  }
  async function show(box) {
    const path=box.dataset.path;
    try {
      const text=await read(path);
      replace(box,populate(box,text));
      if(pending===box)seek();
    } catch(error) {
      const warning=error.message==='integrity' || error.message==='range';
      const message=node('p',warning?'源码校验未通过。':'未能加载源码。','unavailable');
      message.append('可通过上方行号查看原文。');
      const button=node('button','重试');
      button.type='button';button.addEventListener('click',()=>retry(path));
      message.append(button);box.classList.add('failed');failed.add(box);
      replace(box,message);
    }
  }
  const observer=new IntersectionObserver(entries=>{
    for (const entry of entries) if(entry.isIntersecting) {
      observer.unobserve(entry.target);show(entry.target);
    }
  },{rootMargin:'1000px 0px'});
  window.addEventListener('online',()=>{
    for(const path of new Set(Array.from(failed,x=>x.dataset.path)))retry(path);
  });
  document.documentElement.classList.add('enhanced');
  for (const el of [menu,close,lookup.parentElement])el.hidden=false;
  for (const box of all('.listing')) observer.observe(box);
  seek();
  sync();
})();
