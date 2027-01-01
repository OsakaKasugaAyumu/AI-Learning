(() => {
  'use strict';
  const $ = s => document.querySelector(s);
  const rows = Array.from(document.querySelectorAll('.file'));
  const all = $('#all'), chosen = $('#chosen'), input = $('#query'), count = $('#count'), resume = $('#resume');
  const texts = new Map(rows.map(r => [r, (r.querySelector('summary').textContent + ' ' + r.dataset.find).toLowerCase()]));
  let only = false, previous = null;
  function render() {
    if (!rows.length) return;
    const words = input.value.trim().toLowerCase().split(/\s+/).filter(Boolean);
    const nums = [0,0,0,0];
    let visible = 0;
    for (const r of rows) {
      const show = (!only || r.dataset.chosen === '1') && words.every(w => texts.get(r).includes(w));
      r.hidden = !show;
      if (show) {
        visible++;
        r.dataset.cost.split(',').forEach((n, k) => {nums[k] += Number(n);});
      }
    }
    all.setAttribute('aria-pressed', String(!only));
    chosen.setAttribute('aria-pressed', String(only));
    count.textContent = visible ? '显示 ' + visible + ' / ' + rows.length + '　主读 ' + nums[0] + ' · 按需 ' + nums[1] + ' · 测试 ' + nums[2] + ' · 衔接 ' + nums[3] + ' 行' : '没有匹配的文件。试试清除搜索或恢复全部。';
    $('#empty').hidden = !!visible;
    resume.hidden = !previous;
  }
  function clear() {
    previous = null;
    input.value = '';
    only = false;
    render();
  }
  function show(el, origin) {
    if (!el) return;
    const file = el.closest('.file');
    if (file && file.hidden) {
      if (!previous) previous = [only, input.value, origin || 'catalog'];
      only = false;
      input.value = '';
      render();
    }
    for (let node = el; node; node = node.parentElement) {
      if (node.tagName === 'DETAILS') node.open = true;
    }
    if (file) {
      file.querySelector('summary').focus({preventScroll:true});
    }
    requestAnimationFrame(() => el.scrollIntoView({block:'start'}));
  }
  if (rows.length) {
    all.addEventListener('click', clear);
    chosen.addEventListener('click', () => {only = true; previous = null; input.value = ''; render();});
    input.addEventListener('input', render);
    $('#clear').addEventListener('click', clear);
    $('#fold').addEventListener('click', () => {
      for (const file of rows) if (!file.hidden) file.open = false;
      $('#catalog').scrollIntoView();
    });
    resume.addEventListener('click', () => {
      if (!previous) return;
      const [old, search, hash] = previous;
      previous = null; only = old; input.value = search;
      render();
      history.replaceState(null, '', '#' + hash);
      show(document.getElementById(hash));
    });
    render();
  }
  document.addEventListener('click', event => {
    const a = event.target.closest('a[href^="#"]');
    if (!a || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
    const id = a.getAttribute('href').slice(1);
    if (/^(fn|study|read)-/.test(id)) return;
    const target = document.getElementById(id);
    if (!target) return;
    if (target.closest('details')) {
      event.preventDefault();
      const from = a.closest('.file');
      history.pushState(null, '', '#' + id);
      show(target, from && from.id);
    }
  });
  function jump() {
    if (location.hash) show(document.getElementById(decodeURIComponent(location.hash.slice(1))));
  }
  window.addEventListener('hashchange', jump);
  jump();
})();
(() => {
  'use strict';
  const box = document.querySelector('#sumCost');
  if (box) {
    const options = Array.from(document.querySelectorAll('input[data-extra]'));
    const recalc = () => {
      const lines = box.dataset.initial.split(',').map(Number);
      const enabled = options.filter(opt => opt.checked);
      enabled.forEach(opt => opt.dataset.extra.split(',').forEach((v, i) => {lines[i] += Number(v);}));
      box.textContent = '主干 + ' + enabled.length + ' 个分支　·　主读与衔接 ' + (lines[0] + lines[1]).toLocaleString('zh-CN') + ' 行，按需 ' + lines[2].toLocaleString('zh-CN') + ' 行，测试 ' + lines[3] + ' 行。全部取读 ' + lines.reduce((a, b) => a + b).toLocaleString('zh-CN') + ' 行。';
    };
    options.forEach(opt => opt.addEventListener('change', recalc));
    for (const id of ['chooseNone','chooseAll']) {
      document.getElementById(id).addEventListener('click', () => {
        options.forEach(opt => {opt.checked = id === 'chooseAll';});
        recalc();
      });
    }
    recalc();
  }
  const search = document.querySelector('#words');
  if (!search) return;
  const nodes = Array.from(document.querySelectorAll('details.ability'));
  const buttons = Array.from(document.querySelectorAll('button[data-filter]'));
  const sections = Array.from(document.querySelectorAll('section[id^="area-"]'));
  let filter = 'all';
  function refresh() {
    const parts = search.value.toLowerCase().trim().split(/\s+/).filter(Boolean);
    let n = 0;
    nodes.forEach(node => {
      const s = node.dataset;
      const chosen = filter === 'all' || [s.level, s.status, s.depth].includes(filter);
      node.hidden = !chosen || !parts.every(p => s.text.toLowerCase().includes(p));
      if (!node.hidden) n++;
    });
    for (const section of sections) {
      section.hidden = !section.querySelector('details:not([hidden])');
      const link = document.querySelector('aside a[href="#' + section.id + '"]');
      if (link) link.hidden = section.hidden;
    }
    buttons.forEach(b => b.setAttribute('aria-pressed', String(filter === b.dataset.filter)));
    document.querySelector('#matches').textContent = n ? '显示 ' + n + ' / ' + nodes.length + ' 项' : '没有匹配的能力。可清除当前筛选。';
  }
  const reset = () => {filter='all'; search.value=''; refresh();};
  search.addEventListener('input', refresh);
  document.querySelector('#resetTerms').addEventListener('click', reset);
  buttons.forEach(b => b.addEventListener('click', () => {filter=b.dataset.filter; search.value=''; refresh();}));
  const reveal = href => {
    const node = document.getElementById(href.slice(1));
    if (node && node.closest('[hidden]')) reset();
  };
  document.addEventListener('click', ev => {
    const link = ev.target.closest('a[href^="#"]');
    if (link) reveal(link.getAttribute('href'));
  }, true);
  window.addEventListener('hashchange', () => reveal(location.hash));
  refresh();
  reveal(location.hash);
})();

(() => {
  const box = document.getElementById('decision');
  if (!box) return;
  const choices = box.querySelectorAll('[data-outcome]');
  const rules = box.querySelectorAll('.decision-text');
  function choose(key) {
    choices.forEach(c => c.setAttribute('aria-pressed', String(c.dataset.outcome === key)));
    rules.forEach(r => { r.hidden = r.id !== 'rule-' + key; });
  }
  choices.forEach(c => c.addEventListener('click', () => choose(c.dataset.outcome)));
  choose('uncertain');
})();

(() => {
  const button = document.getElementById('openMenu');
  const aside = button.closest('aside');
  const nav = document.getElementById('partmenu');
  const narrow = window.matchMedia('(max-width: 56rem)');
  let expanded = false;
  function render() {
    button.hidden = !narrow.matches;
    aside.classList.toggle('has-menu', narrow.matches);
    const show = !narrow.matches || expanded;
    nav.hidden = !show;
    button.setAttribute('aria-expanded', String(show));
    button.textContent = show ? '收起本页目录 ↑' : '展开本页目录 ↓';
  }
  button.addEventListener('click', () => {expanded = !expanded; render();});
  narrow.addEventListener('change', render);
  render();
})();
