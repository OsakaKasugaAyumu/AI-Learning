// The website only reads public files. All editing and saving happens on GitHub.
(() => {
  'use strict';
  const $ = id => document.getElementById(id);
  const repo = 'OsakaKasugaAyumu/AI-Learning';
  const api = 'https://api.github.com/repos/' + repo;
  // Each note started with one empty template, then a narrow-screen layout fix.
  // Ignore the first edition and count changes *after* the final blank template.
  const initialEdition = '073cd116f7c701f19e657f6ba41ec5c9dacd5c5f';
  const cards = Array.from(document.querySelectorAll('#cards article'));
  const byId = new Map(cards.map(card => [card.id, card]));
  const notes = new Map();
  const loading = new Map();
  let edited = null;
  let onlyEdited = false;
  let generation = 0;
  let lastQuestion = '';
  const pathFor = card => 'notes/ds4/' + card.dataset.file + '.md';
  const normalize = s => s.toLowerCase().trim();
  const keywords = new Map(cards.map(card => [card, normalize([
    card.dataset.no, card.dataset.file, card.dataset.group, card.querySelector('h3').textContent,
    card.querySelector('summary').textContent, noteIndex[card.dataset.no][1]
  ].join(' '))]));

  function filter() {
    const terms = normalize($('query').value).split(/\s+/);
    let found = 0;
    for (const card of cards) {
      const body = onlyEdited ? notes.get(card)?.text || '' : '';
      const index = keywords.get(card) + ' ' + normalize(body);
      card.hidden = (onlyEdited && !edited.has(card)) ||
        ($('area').value && $('area').value !== card.dataset.group) ||
        !terms.every(term => index.includes(term));
      if (!card.hidden) found++;
    }
    $('draw').disabled = !found;
    $('mine').setAttribute('aria-pressed', String(onlyEdited));
    $('query').placeholder = onlyEdited ? '搜索问题、函数或笔记正文' : '文件、编号、函数名或问题';
    $('count').textContent = onlyEdited && !edited.size
      ? '还没有修改过的笔记。可以从 025 开始写。'
      : !found ? '没有匹配的文件，试试函数名或清空筛选。'
      : '显示 ' + found + ' / ' + cards.length + ' 份文件。' +
        (onlyEdited ? '含已改动笔记的正文检索。' : '点问题展开复习，点文件名可分享单篇链接。');
  }

  async function get(url) {
    const controller = new AbortController();
    const timeout = setTimeout(() => controller.abort(), 12000);
    try {
      const response = await fetch(url, {signal: controller.signal, credentials: 'omit',
        referrerPolicy: 'no-referrer', cache: 'no-store'});
      if (!response.ok) throw Error('read');
      return {body: await response.text(), link: response.headers.get('link') || ''};
    } finally {
      clearTimeout(timeout);
    }
  }

  function calendar(value) {
    const d = new Date(value);
    if (!Number.isFinite(d.valueOf())) return '待核对';
    return new Intl.DateTimeFormat('sv-SE', {timeZone: 'Asia/Shanghai', year: 'numeric',
      month: '2-digit', day: '2-digit'}).format(d);
  }

  async function historyFor(card) {
    const url = api + '/commits?sha=main&per_page=100&path=' + encodeURIComponent(pathFor(card));
    const result = await get(url);
    const recent = JSON.parse(result.body);
    if (!Array.isArray(recent) || !recent.length) throw Error('no history');
    const last = result.link.match(/<([^>]+)>;\s*rel="last"/);
    let oldest = recent;
    if (last) {
      const page = Number(new URL(last[1]).searchParams.get('page'));
      if (!Number.isSafeInteger(page) || page < 2) throw Error('pagination');
      oldest = JSON.parse((await get(url + '&page=' + page)).body);
      if (oldest.length <= 2) {
        // The last page may contain only template revisions.
        const prior = page === 2 ? recent : JSON.parse((await get(url + '&page=' + (page - 1))).body);
        oldest = prior.slice(-2).concat(oldest);
      }
    } else if (result.link.includes('rel="next"')) {
      throw Error('incomplete history');
    }
    oldest = oldest.filter(entry => entry.sha !== initialEdition);
    const change = oldest[oldest.length - 2];
    if (!change && (recent.length > 2 || last)) throw Error('missing first edit');
    return {rev: recent[0].sha,
      start: change ? calendar(change.commit.committer.date) : '',
      last: change ? calendar(recent[0].commit.committer.date) : ''};
  }

  function parseNote(source) {
    const date = source.match(/^\*\*起始日期\*\*\s*(\d{4}-\d{2}-\d{2})(?!\d)/m)?.[1];
    const start = date && Number.isFinite(Date.parse(date)) &&
      new Date(date).toISOString().slice(0,10) === date ? date : '';
    // Show only the study sections. Native GitHub is the complete Markdown view.
    const paragraphs = [];
    const text = source.replace(/\r/g, '').replace(/<!--[\s\S]*?-->/g, '')
      .split(/\n---\s*\n+\*\*定位\*\*/)[0].replace(/^[\s\S]*?^## /m, '## ');
    let heading = '', lines = [], code = false;
    function flush() {
      const value = lines.join('\n').trim();
      if (value) {
        if (heading) paragraphs.push(['h4', heading]);
        paragraphs.push([code ? 'pre' : 'p', value]);
        heading = '';
      }
      lines = [];
    }
    for (const line of text.split('\n')) {
      if (/^\s*```/.test(line)) {
        flush();
        code = !code;
      } else if (!code && /^##\s/.test(line)) {
        flush();
        heading = line.slice(2).trim();
      } else {
        lines.push(line);
      }
    }
    flush();
    return {start, paragraphs, text: paragraphs.map(p => p[1]).join('\n')};
  }

  async function readNote(card, revision, version = '') {
    const url = 'https://raw.githubusercontent.com/' + repo + '/' + revision + '/' + pathFor(card);
    const parsed = parseNote((await get(url + (version ? '?v=' + version : ''))).body);
    notes.set(card, parsed);
    return parsed;
  }

  function display(card, note, dates) {
    const stamp = card.querySelector('.dates');
    const body = card.querySelector('.mine');
    const start = note?.start || dates?.start || '—';
    stamp.textContent = '起始日期　' + start + (note?.start ? '（自填）' : '') +
      '　·　最近修改　' + (dates ? dates.last || '—' : '请查提交记录') +
      (dates?.last ? '（北京时间）' : '');
    body.replaceChildren();
    if (!note) {
      body.textContent = '暂时无法读取笔记，请打开下方的 GitHub 原笔记。';
    } else if (!note.paragraphs.length) {
      body.textContent = '这里还没有回答。点「写笔记」记下你的一句话结论。';
    } else {
      for (const [tag, value] of note.paragraphs) {
        const element = document.createElement(tag);
        element.textContent = value;
        body.append(element);
      }
    }
  }

  async function openCard(card) {
    if (loading.has(card)) return loading.get(card);
    const job = (async () => {
      card.querySelector('.dates').textContent = '正在核对起始与修改日期…';
      card.querySelector('.mine').textContent = '正在读取公开笔记…';
      let dates = null;
      try { dates = await historyFor(card); } catch { /* Public API may be offline or rate limited. */ }
      let note = notes.get(card);
      if (dates && !dates.last) {
        note = {start: '', text: '', paragraphs: []};
      } else if (!note || dates) {
        try { note = await readNote(card, dates?.rev || 'main'); } catch { /* Keep GitHub link available. */ }
      }
      display(card, note, dates);
      if (!note || !dates) loading.delete(card);
    })();
    loading.set(card, job);
    return job;
  }

  function message(text) {
    $('network').hidden = !text;
    $('network').textContent = text;
  }

  async function toggleEdited() {
    if (onlyEdited) {
      onlyEdited = false;
      message('');
      filter();
      return;
    }
    const ticket = ++generation;
    $('mine').disabled = true;
    message('正在核对公开笔记与初始模板…');
    try {
      const tree = JSON.parse((await get(api + '/git/trees/main?recursive=1')).body);
      if (tree.truncated || !Array.isArray(tree.tree)) throw Error('incomplete inventory');
      const files = new Map(tree.tree.filter(f => f.type === 'blob').map(f => [f.path, f.sha]));
      if (!cards.every(card => files.has(pathFor(card)))) throw Error('missing file');
      if (ticket !== generation) return;
      edited = new Set(cards.filter(card => files.get(pathFor(card)) !== noteIndex[card.dataset.no][0]));
      onlyEdited = true;
      filter();
      const pending = Array.from(edited);
      let missed = 0;
      async function next() {
        while (ticket === generation && pending.length) {
          const card = pending.shift();
          try { await readNote(card, 'main', files.get(pathFor(card))); }
          catch { missed++; }
        }
      }
      await Promise.all([next(),next(),next()]);
      if (ticket !== generation) return;
      filter();
      message(missed ? missed + ' 份正文暂时无法检索，可打开 GitHub 原笔记复核。' : '');
    } catch {
      if (ticket === generation) message('暂时无法核对改动。仍可按文件和问题查找，或从 GitHub 目录进入。');
    } finally {
      if (ticket === generation) $('mine').disabled = false;
    }
  }

  function reset() {
    generation++;
    onlyEdited = false;
    $('mine').disabled = false;
    $('query').value = '';
    $('area').value = '';
    message('');
    filter();
  }
  function show(id) {
    const card = byId.get(id);
    if (!card) return;
    if (card.hidden) reset();
    card.querySelector('.answer').open = false;
    card.querySelector('.promptbox').open = true;
    lastQuestion = id;
    requestAnimationFrame(() => card.scrollIntoView({block: 'start'}));
  }
  for (const card of cards) {
    const disclosure = card.querySelector('.promptbox');
    disclosure.addEventListener('toggle', () => {
      if (disclosure.open) openCard(card);
      else card.querySelector('.answer').open = false;
    });
  }
  for (const anchor of document.querySelectorAll('a[href^="#F"]')) {
    anchor.addEventListener('click', () => show(anchor.hash.slice(1)));
  }
  $('query').addEventListener('input', filter);
  $('area').addEventListener('change', filter);
  $('mine').addEventListener('click', toggleEdited);
  $('reset').addEventListener('click', reset);
  $('draw').addEventListener('click', () => {
    let pool = cards.filter(c => !c.hidden);
    if (pool.length > 1) pool = pool.filter(c => c.id !== lastQuestion);
    if (!pool.length) return;
    const pick = pool[Math.floor(Math.random() * pool.length)];
    for (const answer of document.querySelectorAll('.answer[open]')) answer.open = false;
    show(pick.id);
    if (location.hash !== '#' + pick.id) location.hash = pick.id;
  });
  document.querySelector('.filters').hidden = false;
  document.querySelector('.tools').hidden = false;
  window.addEventListener('hashchange', () => show(location.hash.slice(1)));
  filter();
  show(location.hash.slice(1));
})();
