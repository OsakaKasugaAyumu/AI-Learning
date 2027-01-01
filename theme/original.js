(() => {
  'use strict';
  const wrap = document.querySelector('.od');
  if (!wrap) return;
  const locate = new Map();
  const filters = new Map();
  const fmt = n => n.toLocaleString('en-US');
  for (const b of wrap.querySelectorAll('.od-copy')) {
    b.hidden = false;
    b.addEventListener('click', async () => {
      const p = b.closest('.od-command').querySelector('code');
      try {
        await navigator.clipboard.writeText(p.textContent);
        b.textContent = '已复制';
      } catch {
        const s = window.getSelection();
        const range = document.createRange();
        range.selectNodeContents(p);
        s.removeAllRanges();
        s.addRange(range);
        b.textContent = '请复制选区';
      }
      setTimeout(() => {b.textContent = '复制';}, 2400);
    });
  }
  for (const box of wrap.querySelectorAll('.od-filtered')) {
    const bar = box.querySelector('.od-filter');
    bar.hidden = false;
    const input = bar.querySelector('input');
    const select = Array.from(bar.querySelectorAll('select'));
    const status = box.querySelector('.od-counter');
    const nav = box.querySelector('.od-navigation');
    const unit = box.dataset.unit;
    const back = nav.querySelector('[data-prev]'), next = nav.querySelector('[data-next]');
    const all = Array.from(box.querySelectorAll('.od-set > .od-box'));
    const names = all.map(x => (box.id==='list-lines' ? x.querySelector('summary').textContent : x.textContent).toLowerCase());
    let rows = all;
    const limit = Number(box.dataset.per);
    let page = 0;
    function show(scroll) {
      const pages = Math.ceil(rows.length / limit);
      page = Math.max(0, Math.min(page, pages-1));
      const part = rows.slice(page*limit,(page+1)*limit);
      const set = new Set(part);
      for (const item of all) item.hidden = !set.has(item);
      nav.hidden = pages < 2;
      back.disabled = page===0;
      next.disabled = page+1>=pages;
      nav.querySelector('span').textContent = '第 '+(page+1)+' / '+pages+' 页';
      if (!part.length) {
        status.textContent = '没有匹配的'+unit+'。请修改关键字或重置筛选。';
      } else {
        let report = unit+' '+fmt(rows.length)+' / '+fmt(all.length);
        if (box.id==='list-lines') {
          const total = [0,0,0];
          for (const el of rows) el.dataset.counts.split(',').forEach((v,j) => {total[j]+=Number(v);});
          report += '　选读 '+fmt(total.reduce((a,b)=>a+b,0))+' 行　正 '+fmt(total[0])+' · 零 '+fmt(total[1])+' · 无计数 '+fmt(total[2]);
        }
        if (pages>1) report += '　显示 '+(page*limit+1)+'–'+(page*limit+part.length);
        status.textContent = report;
      }
      if (scroll) {
        bar.scrollIntoView({block:'start'});
        if (part.length) part[0].querySelector('summary').focus({preventScroll:true});
      }
    }
    function apply() {
      const q = input.value.trim().toLowerCase();
      const words = q.split(/\s+/).filter(Boolean);
      rows = all.filter((x,j) => {
        if (!select.every(s => !s.value || s.value===x.dataset[s.dataset.select])) return false;
        if (q.startsWith('=') && x.dataset.key) return x.dataset.key.toLowerCase()===q.slice(1).trim();
        return words.every(w => names[j].includes(w));
      });
      page=0;
      show(false);
    }
    function reset(group='') {
      input.value='';
      for (const s of select) s.value=s.dataset.select==='group' ? group : '';
      apply();
    }
    filters.set(box.id,reset);
    input.addEventListener('input',apply);
    for (const s of select) s.addEventListener('change',apply);
    bar.querySelector('[data-reset]').addEventListener('click',() => {reset(); input.focus();});
    back.addEventListener('click',() => {page--;show(true);});
    next.addEventListener('click',() => {page++;show(true);});
    for (const x of all) locate.set(x.id,() => {
      if (!rows.includes(x)) reset();
      page=Math.floor(rows.indexOf(x)/limit);
      show(false);
      x.open=true;
    });
    apply();
  }
  function jump() {
    const id = location.hash.slice(1);
    if (locate.has(id)) {
      locate.get(id)();
      requestAnimationFrame(() => document.getElementById(id).scrollIntoView({block:'start'}));
    }
  }
  wrap.addEventListener('click',event => {
    const a = event.target.closest('a[href^="#"]');
    if (!a || event.ctrlKey || event.altKey || event.metaKey || event.shiftKey) return;
    const id = a.getAttribute('href').slice(1);
    const group = (a.className.match(/\bod-for-([HD]\d{2})\b/)||[])[1];
    if (group && filters.has(id)) filters.get(id)(group);
    if (locate.has(id)) locate.get(id)();
  },true);
  window.addEventListener('hashchange',jump);
  jump();
})();
