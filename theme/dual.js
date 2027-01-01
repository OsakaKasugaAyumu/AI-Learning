/* Search the public findings without sending queries or storing reading history. */
(() => {
  'use strict';
  const get=id=>document.getElementById(id);
  const query=get('g-query');
  if(!query)return;
  const status=get('g-status'), level=get('g-level'), count=get('g-count');
  const rows=Array.from(document.querySelectorAll('details.dc-gap'),el=>[el,el.textContent.toLowerCase()]);
  function update(){
    const words=query.value.toLowerCase().trim().split(/\s+/).filter(Boolean);
    let n=0;
    for(const [el,txt] of rows){
      el.hidden=Boolean((status.value && status.value!==el.dataset.status) ||
        (level.value && level.value!==el.dataset.level) || words.some(w=>!txt.includes(w)));
      if(!el.hidden)n++;
    }
    count.textContent='显示 '+n+' / '+rows.length+' 项'+(n?'':'　请清除部分条件后重试。');
    count.dataset.matches=n;
  }
  function clear(){
    query.value=status.value=level.value='';
    update();
  }
  function reveal(hash){
    if(!hash.startsWith('#gap-'))return;
    const el=get(hash.slice(1));
    if(!el || !el.classList.contains('dc-gap'))return;
    if(el.hidden)clear();
    el.open=true;
    requestAnimationFrame(()=>el.scrollIntoView({block:'start'}));
  }
  for(const ref of [query,status,level])ref.addEventListener('input',update);
  query.addEventListener('compositionend',update);
  get('g-reset').addEventListener('click',()=>{clear();query.focus({preventScroll:true});});
  document.addEventListener('click',event=>{
    const ref=event.target.closest('a[href^="#gap-"]');
    if(ref && !event.ctrlKey && !event.metaKey && !event.shiftKey && !event.altKey) reveal(ref.hash);
  },true);
  window.addEventListener('hashchange',()=>reveal(location.hash));
  update();
  reveal(location.hash);
})();
