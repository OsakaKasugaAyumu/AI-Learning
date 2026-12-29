'use strict';
document.documentElement.classList.replace('no-js','js');
const one = (selector, scope=document) => scope.querySelector(selector);
const all = (selector, scope=document) => [...scope.querySelectorAll(selector)];
const toc = one('.layout > aside');
if (toc) {
  const menu = document.createElement('details');
  menu.className = 'mobile-only';
  const summary = document.createElement('summary');
  summary.textContent = '本章目录';
  const copy = toc.cloneNode(true);
  all('[id]',copy).forEach(e => e.removeAttribute('id'));
  menu.append(summary,copy);
  one('.layout').before(menu);
  menu.addEventListener('click', e => { if (e.target.closest('a')) menu.open = false; });
}
function showAnchor() {
  let id;
  try { id = decodeURIComponent(location.hash.slice(1)); } catch { return; }
  if (!id) return;
  const item = document.getElementById(id);
  if (!item) return;
  let parent = item.parentElement;
  while (parent) {
    if (parent.tagName === 'DETAILS') parent.open = true;
    parent = parent.parentElement;
  }
  if (item.tagName === 'DETAILS') item.open = true;
}
showAnchor();
window.addEventListener('hashchange',showAnchor);
const field = one('#filter');
if (field) {
  const entries = all('[data-entry]');
  const sections = all('[data-section]');
  const normalized = s => s.normalize('NFKC').toLowerCase().replaceAll(/\s+/g,'');
  const contents = entries.map(item => normalized(item.textContent + ' ' + item.dataset.entry));
  const numbered = entries.length && /^\d+$/.test(entries[0].dataset.code);
  const grouped = entries.some(item => item.dataset.group);
  const filter = () => {
    const q=normalized(field.value);
    const number=numbered && q.match(/^(?:任务卡?|练习|练|仓库|仓)?(\d{1,2})$/);
    const exact=number ? number[1].padStart(2,'0') : !numbered && /^[a-z]\d\d$/.test(q) ? q : '';
    const group=grouped && /^g\d\d$/.test(q);
    const words = field.value.trim().split(/\s+/).map(normalized);
    let count = 0;
    entries.forEach((item,i) => {
      item.hidden = exact ? normalized(item.dataset.code)!==exact :
        group ? normalized(item.dataset.group)!==q : !words.every(w => contents[i].includes(w));
      if (!item.hidden) count++;
    });
    sections.forEach(s => { s.hidden = !one('[data-entry]:not([hidden])', s); });
    all('[data-jump]').forEach(a => { a.hidden = document.getElementById(a.dataset.jump)?.hidden === true; });
    one('#count').textContent = count ? '找到 ' + count + ' 项' : '没有找到。试试更短的词或编号。';
    one('#clear').hidden = !field.value;
  };
  field.addEventListener('input',filter);
  one('#clear').addEventListener('click', () => { field.value='';filter();field.focus(); });
  field.addEventListener('keydown',e => { if(e.key==='Escape'){ field.value='';filter(); } });
  filter();
}
all('[data-quiz]').forEach(q => {
  const buttons=all('button',q);
  buttons.forEach((b,i)=>b.addEventListener('click',()=>{
    buttons.forEach(x=>x.setAttribute('aria-pressed',String(x===b)));
    const right=i===Number(q.dataset.quiz);
    const feedback=one('.result', q);
    feedback.hidden=false;
    feedback.classList.toggle('retry',!right);
    one('b',feedback).textContent=right?'这个判断有依据。':'再看一下条件。';
    one('span',feedback).textContent=q.dataset.reason;
  }));
});
let closed=[];
addEventListener('beforeprint',()=>{closed=all('main details:not([open]):not(.mobile-only)');closed.forEach(d=>d.open=true)});
addEventListener('afterprint',()=>{closed.forEach(d=>d.open=false)});
const form=one('#journal');
if(form){
  const parts = all('[data-note]',form);
  const dateField=one('#date',form);
  const taskField=one('#task',form);
  const status=one('#status',form);
  const now=new Date();
  dateField.value=new Date(now.getTime()-now.getTimezoneOffset()*60000).toISOString().slice(0,10);
  const requested=new URLSearchParams(location.search).get('task');
  if (requested && [...taskField.options].some(o=>o.value===requested)) taskField.value=requested;
  const collect=()=>Object.fromEntries(parts.map(k=>[k.name,k.value]));
  const taskLink=one('#go-task');
  function sync(){
    taskLink.hidden=!taskField.value;
    if (taskField.value) taskLink.href='tasks/'+taskField.value+'.html';
  }
  taskField.addEventListener('change',sync);sync();
  let dirty=false;
  const say=(s,error=false)=>{status.textContent=s;status.classList.toggle('error',error)};
  form.addEventListener('submit',e=>e.preventDefault());
  form.addEventListener('input',e=>{
    if (e.target.matches('[data-note]')) {dirty=true;say('还未导出。离开前记得保存。')}
  });
  window.addEventListener('beforeunload',e=>{if(dirty){e.preventDefault();e.returnValue=true;}});
  const safe=t=>String(t).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  function documentText(){
    const obj=collect();
    const title=obj.title.trim() || (taskField.value?taskField.selectedOptions[0].textContent:'学习记录');
    const blocks=parts.filter(f=>!['title','date','task'].includes(f.name) && f.value.trim()).map(f=>
      '<section><h2>'+safe(f.dataset.note)+'</h2><p style="white-space:pre-wrap">'+safe(f.value)+'</p></section>'
    ).join('');
    const style=one('#paper-style').content.querySelector('style').textContent;
    return '<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta http-equiv="Content-Security-Policy" content="default-src \'none\'; style-src \'unsafe-inline\'"><title>'+safe(title)+'</title><style>'+style+'</style></head><body><header><div class="wrap"><span class="brand"><b>AI Learning</b> / 学习记录</span><span>'+safe(obj.date)+'</span></div></header><main><div class="hero"><p class="eyebrow">'+safe(taskField.selectedOptions[0].textContent)+'</p><h1>'+safe(title)+'</h1></div>'+blocks+'</main><footer>个人学习记录　/　离线副本</footer></body></html>';
  }
  const preview=one('#preview');
  one('#show').addEventListener('click',()=>{
    preview.hidden=!preview.hidden;
    if(!preview.hidden)preview.srcdoc=documentText();
    one('#show').textContent=preview.hidden?'预览排版':'收起预览';
    one('#show').setAttribute('aria-expanded',String(!preview.hidden));
  });
  let delay;
  form.addEventListener('input',e=>{if(e.target.matches('[data-note]')&&!preview.hidden){clearTimeout(delay);delay=setTimeout(()=>{preview.srcdoc=documentText()},240);}});
  function save(kind){
    const base='AI-Learning-'+(taskField.value?'task-'+taskField.value:'note')+'-'+(dateField.value||'draft');
    const markup=kind==='html';
    const blob=new Blob([markup?documentText():JSON.stringify({format:'AI-Learning-notebook-v1',data:collect()},null,2)],{type:markup?'text/html;charset=utf-8':'application/json;charset=utf-8'});
    if (!markup && blob.size>5000000) {
      say('可编辑记录超过 5 MB。请先导出阅读版，再分成较小的记录保存。',true);
      return;
    }
    const a=document.createElement('a');
    a.download=base+'.'+kind;
    a.href=URL.createObjectURL(blob);
    document.body.append(a);a.click();a.remove();
    setTimeout(()=>URL.revokeObjectURL(a.href),10000);
    dirty=false;
    say(markup?'已请求下载独立网页。需要继续编辑时，请另存一份可编辑记录。':'已请求下载可编辑记录。下次选“继续编辑”可重新载入。');
  }
  one('#save-html').addEventListener('click',()=>save('html'));
  one('#save-json').addEventListener('click',()=>save('json'));
  const file=one('#load');
  one('#choose').addEventListener('click',()=>file.click());
  file.addEventListener('change',async()=>{
    const f=file.files[0];if(!f)return;
    try {
      if(f.size>5000000)throw new Error('size');
      const obj=JSON.parse(await f.text());
      if(obj.format!=='AI-Learning-notebook-v1' || !obj.data || !parts.every(x=>typeof obj.data[x.name]==='string'))throw new Error('bad format');
      if(![...taskField.options].some(o=>o.value===obj.data.task))throw new Error('unknown task');
      const dateTest=dateField.cloneNode();
      dateTest.value=obj.data.date;
      if(dateTest.value!==obj.data.date)throw new Error('invalid date');
      if(dirty&&!confirm('载入会替换当前内容。尚未导出的内容将丢失，确定继续吗？'))return;
      parts.forEach(x=>x.value=obj.data[x.name]);sync();dirty=false;
      if(!preview.hidden)preview.srcdoc=documentText();
      say('已从本地文件载入，可以继续编辑。');
    } catch { say('无法读取。请选择这里导出的可编辑 JSON 文件，大小请控制在 5 MB 内。',true); }
    finally{file.value=''}
  });
}
