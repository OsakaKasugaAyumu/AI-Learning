'use strict';
(() => {
  const $ = id => document.getElementById(id);
  const all = (selector, base=document) => Array.from(base.querySelectorAll(selector));
  const clean = text => text.toLowerCase().trim().replace(/\s+/gu,' ');
  const format = n => n.toLocaleString('en-US');
  const delay = fn => { let frame; return () => {cancelAnimationFrame(frame);frame=requestAnimationFrame(fn);}; };
  const anchor = () => {try {return decodeURIComponent(location.hash.slice(1));}catch{return '';}};
  const clearHash = () => {if (location.hash) history.replaceState(null,'',location.href.split('#')[0]);};
  const reveal = node => {
    if (!node) return;
    let p = node;
    while(p) { if(p.tagName==='DETAILS') p.open=true;p=p.parentElement; }
    requestAnimationFrame(() => node.scrollIntoView({block:'start'}));
  };
  let jump = id => reveal($(id));
  const floating=document.querySelector('.float-tools');
  if(floating){
    const showTools=()=>{floating.hidden=window.scrollY<900;};
    window.addEventListener('scroll',delay(showTools),{passive:true});
    showTools();
  }
  if(document.body.dataset.page==='skills') {
    const sets=all('.skillset');
    const make = (key) => $(key).value;
    const filters=['query','scope','depth','level','group'];
    const rows=all('.skill').map(node=>({node,search:clean(node.textContent+' '+node.id)}));
    function find(replace=true) {
      if(replace)clearHash();
      let count=0;
      const terms=clean(make('query')).split(' ');
      for(const {node,search} of rows) {
        const v=node.dataset;
        const hit=(!make('scope')||v.status===make('scope'))&&(!make('depth')||v.depth===make('depth'))&&
           (!make('level')||v.level===make('level'))&&(!make('group')||node.parentElement.dataset.topic===make('group'))&&
           terms.every(t=>search.includes(t));
        node.hidden=!hit;
        if(hit)count++;else node.open=false;
      }
      for(const block of sets)block.hidden=!block.querySelector('.skill:not([hidden])');
      $('total').textContent=count ? '当前 '+count+' / 112 项　·　点击能力查看证据与验收' : '没有相符条目。请减少条件或清空筛选。';
    }
    function reset(){for(const n of filters)$(n).value='';}
    for(const n of filters)$(n).addEventListener(n==='query'?'input':'change',()=>find());
    $('reset').onclick=()=>{ reset();find(); };
    $('only-five').onclick=()=>{reset();$('depth').value='P5';find();};
    $('only-missing').onclick=()=>{reset();$('scope').value='缺口';find();};
    jump=id=>{
      const node=$(id);
      if(node?.hidden&&node.classList.contains('skill')){reset();find(false);}
      reveal(node);
    };
    find(false);
  }

  if(document.body.dataset.page==='source') {
    const {sha,files,fn,topics,reasons,skills,groups,tests,frames}=DS4;
    const ext='https://github.com/antirez/ds4/blob/'+sha+'/';
    const first=new Set(['e0034','e0035','e0042','e0045']);
    const input=['query','file','star','topic','ability','reach','run'];
    const h=x=>String(x).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
    const a=(href,txt,css='')=>'<a class="'+css+'" href="'+h(href)+'">'+h(txt)+'</a>';
    const path=(file,from,to)=>ext+file+(from?'#L'+from+(to&&to!==from?'-L'+to:''):'');
    const fixed=(file,l,msg,end)=>a(path(file,l,end),msg||'L'+l,'ref');
    const def=(k,label)=>a('#'+k,label||fn[k].name,'mono');
    const ff=(i,label)=>a('#F'+i,label||i+' '+files[i].path,'mono');
    const linelist=(file,s)=>s.split(',').filter(Boolean).map(x=>{
      const [start,end]=x.split('-');return fixed(file,start,'L'+x,end);
    }).join(' ');
    const row=(t,c)=>c?'<div><dt>'+h(t)+'</dt><dd>'+c+'</dd></div>':'';
    const fold=(label,body,klass='')=>body?'<details class="'+klass+'"><summary>'+h(label)+'</summary>'+body+'</details>':'';
    const list=(entries,cls='pins')=>entries.length?'<ul class="'+cls+'">'+entries.map(v=>'<li>'+v+'</li>').join('')+'</ul>':'';
    const lite=(links)=>links.length?'<div class="lite">'+links.join('')+'</div>':'';
    const next = {}, entry = {}, called={}, ids=Object.keys(fn), dirs=Object.keys(files);
    const stacks={};
    const visible=new Map();
    let starter=false,previousFilter=null;
    const explanation=$('mode').textContent;
    const back=$('restore');
    const remember=()=>{
      if(starter||input.some(n=>$(n).value)) {
        previousFilter=[starter,...input.map(n=>$(n).value)];
        back.hidden=false;
      }
    };
    back.onclick=()=>{
      if(!previousFilter)return;
      starter=previousFilter[0];
      input.forEach((n,i)=>{$(n).value=previousFilter[i+1];});
      find();reveal($('find'));
    };
    for(const key of ids) {
      const f=fn[key];
      (entry[f.file] ||= []).push(key);
      for(const [other,at,how] of f.uses)(called[other]||=[]).push([key,at,how]);
      const data=clean([key, f.name, files[f.file].path, f.scope, f.types, f.args, f.write, f.iface.map(u=>u[1]).join(' ')].join(' '));
      for(const seg of f.parts) {
        const t=topics[seg.t];
        seg.search=clean([data,seg.title,t.name,t.keys.join(' '),t.keys.map(k=>skills[k][0]).join(' '),seg.id].join(' '));
      }
    }
    for(const id of dirs) {
      const v=files[id], bound=$('F'+id);
      v.search=clean(bound.querySelector('summary').textContent+' '+bound.querySelector('.file-read').textContent+' '+id);
      const deps=v.before.map(n=>ff(n,n+(n>id?' ↩':'')));
      const uses=v.before.map(n=>{
        const rows=v.edges[n];
        const samples=rows.map(([name,role,z,r])=>h(role)+'　'+fixed(files[n].path,z,name)+'　→　'+fixed(v.path,r));
        return fold(n+' '+files[n].path+' · '+samples.length+' 处',list(samples));
      });
      const extra=(v.duo?'<p class="note">024 与 025 合读。先认宿主的工具和状态，再读远程传输。最后返回宿主核对线程切换。</p>':'');
      bound.querySelector('.aux').innerHTML=extra+(deps.length?'<div class="lite">前置与回看　'+deps.join('')+'</div>'+fold('查文件间依赖的真实位置',uses.join('')):'<p class="hint">本目录中无须先读其他业务文件。</p>');
      const seq=entry[id]||[];
      seq.sort((a,b)=>fn[a].i-fn[b].i);
      seq.forEach((k,i)=>{next[k]=[seq[i-1],seq[i+1]];});
    }
    for (const [id,k] of Object.entries(frames)) (stacks[k]||=[]).push(id);

    function graph(k,f,file) {
      const block=[];
      const chain=f.before.map(other=>def(other,fn[other].file+' · '+fn[other].name));
      if(f.cycle)block.push('<p class="note">循环依赖，联合阅读　'+ids.filter(v=>fn[v].cycle===f.cycle).map(v=>def(v)).join('　')+'。先看入口与退出条件，再回到递归下降或嵌套消息。</p>');
      block.push(fold('直接前置与回看 · '+chain.length,chain.length?lite(chain):'<p>没有定位到入选函数前置，仍须检查外部接口。</p>'));
      const pairs=(edges,reverse)=>edges.slice().sort((x,y)=>x[1]-y[1]).map(([other,at,how])=>{
        const a=fn[other],line=reverse?files[a.file].path:file;
        return h(how)+'　'+def(other,a.file+' · '+a.name)+'　'+fixed(line,at,line+':'+at);
      });
      block.push(fold('实际调用或引用点 · '+f.uses.length,list(pairs(f.uses,false))));
      const parents=called[k]||[];
      block.push(fold('上层调用与引用 · '+parents.length,list(pairs(parents,true))));
      const contracts=f.iface.map(([n,name,type,x,y,line])=>h(type)+'　'+fixed(files[n].path,x,n+' · '+name,y)+'　→　'+fixed(file,line));
      block.push(fold('用到的声明与类型 · '+contracts.length,list(contracts)));
      block.push(fold('外部接口与未选符号 · '+f.other.length,list(f.other.map(([n,z,text])=>fixed(file,z,n+' · L'+z)+'　'+h(text)))));
      block.push(fold('动态回调与登记位置',list(f.callbacks.map(([name,at,target,by,line])=>
        fixed(file,at,name)+'　可对照 '+def(target)+'，登记者 '+def(by)+' '+fixed(files[fn[by].file].path,line)+'。实际对象另核。'))));
      return block.join('');
    }
    function test(k,f) {
      const evidence=stacks[k]||[];
      let text=evidence.length?'<p><b>实际断点</b>　'+evidence.map(j=>a('lab.html#'+j,j+' · '+f.name)).join('　')+'</p>':'';
      const r=f.route;
      if(r) {
        const [group,keys,lines]=r;
        const chain=keys.map((id,i)=>{
          const v=tests[id]||fn[id],path=tests[id]?v.path:files[v.file].path;
          const label=tests[id]?fixed(path,v.a,v.name,v.b):def(id);
          return label+(i<lines.length?'　'+fixed(path,lines[i],'查 L'+lines[i]):'');
        });
        text+=fold('同组命中与静态路径 · '+groups[group],
          '<p class="hint">从同组进入的原测试或辅助函数沿静态关系查找。它不能替代栈帧记录，也不能证明每条分支都已走过。</p>'+
          '<ol class="trace">'+chain.map(x=>'<li>'+x+'</li>').join('')+'</ol>'+a('lab.html#run-'+group,'核对本组原命令'));
      }
      return text;
    }

    function showPart(s,file) {
      const t=topics[s.t], title=s.title||t.name;
      const groupLinks=s.observed.split(' ').filter(Boolean).map(code=>{
        const [j,n]=code.split('=');return a('lab.html#run-'+j,groups[j]+' · '+n+' 行');
      });
      const refs=t.keys.map(k=>a('skills.html#'+k,k+' '+skills[k][0]+' · '+skills[k][1]));
      const multi=s.a===s.b?'L'+s.a:'L'+s.a+'–'+s.b;
      return '<div class="part" id="'+s.id+'" data-star="'+s.s+'"><h3><span class="stars">'+('★'.repeat(s.s))+'</span>　'+h(title)+'</h3>'+
        '<div class="lite">'+fixed(file,s.a,multi+' 原文 ↗',s.b)+'<b>'+s.n+' 净行</b>'+a('#'+s.id,'本段链接')+a('map.html#T'+s.t,s.title?t.name:'查看业务主题')+'</div>'+
        (s.title?'':'<p>'+h(reasons[s.why])+'</p>')+
        '<div class="statline"><span>命中 '+s.hit+'</span><span>可计未中 '+(s.meas-s.hit)+'</span><span>无独立计数 '+(s.n-s.meas)+'</span></div>'+
        fold('逐行复核与原仓对照','<dl>'+row('实际取用',linelist(file,s.runs))+row('存在计数',linelist(file,s.counter)||'无独立位置')+
        row('实际命中',linelist(file,s.positive)||'没有记录')+row('原仓组命中',groupLinks.join('　'))+'</dl><p class="hint">按物理位置取并集。不同组可以反复经过同一行。无法由同组计数推断某条断言验证了全部分支。</p>')+
        fold('能力、学习问题与独立核验','<p>'+h(t.why)+'</p><p>独立检查　'+h(t.check)+'</p><p class="hint">本主题的相关能力。每项的实际支撑范围请查对应证据。</p><p>'+refs.join('　')+'</p>')+
        '</div>';
    }
    function output(key) {
      const el=$(key),pane=el.querySelector('.fn-info');
      if(pane.dataset.ready)return;
      const f=fn[key],file=files[f.file].path;
      const use=visible.get(key)||f.parts;
      const jumpTo=next[key];
      const hooks=[
        row('形参与类型',h([f.args,f.types].filter(Boolean).join('　/　'))),
        row('写入字段线索',h(f.write)),
        row('返回与状态',h(f.returns)+' '+linelist(file,f.at)),
        row('条件判断',linelist(file,f.condition)),
        row('循环',linelist(file,f.loop)),
        row('异常线索',linelist(file,f.failure)),
        row('资源收尾线索',linelist(file,f.free))
      ].join('');
      const direct=use.map(x=>x.id);
      const hidden=f.parts.filter(p=>!direct.includes(p.id));
      pane.innerHTML=lite([a('#'+key,'函数直达'),ff(f.file,'文件 '+f.file),a('#find','回到筛选')])+
        '<p class="hint">'+h(file)+' · '+h(f.scope)+' · 取 '+f.n+' 行'+(f.omit?'，另列 '+f.omit+' 行':'')+
        (hidden.length?'。当前隐藏 '+hidden.length+' 个区段。':'')+'</p>'+
        (f.focus?'<div class="inset"><p><strong>阅读重点</strong>　'+h(f.focus)+'</p></div>':'')+
        test(key,f)+use.map(s=>showPart(s,file)).join('')+
        fold('输入、状态、分支与资源','<p class="hint">以下是整个选读函数的静态定位线索。参数名和字段写入不能单独证明资源归属或实际分支。请回到上下文检查输入、所有权和失败返回。</p><dl>'+hooks+'</dl>')+
        graph(key,f,file)+lite([jumpTo[0]?def(jumpTo[0],'← '+fn[jumpTo[0]].name):'',jumpTo[1]?def(jumpTo[1],fn[jumpTo[1]].name+' →'):''])+
        hidden.map(s=>'<span id="'+s.id+'"></span>').join('');
      pane.dataset.ready='1';
    }
    for(const k of ids)$(k).addEventListener('toggle',()=>{if($(k).open)output(k);});
    function reset(){
      starter=false;
      for(const k of input)$(k).value='';
    }
    function find(manual=true) {
      if(manual){
        clearHash();
        previousFilter=null;
        back.hidden=true;
      }
      $('mode').textContent=explanation;
      const [search,only,star,topic,skill,reach,run]=input.map(v=>$(v).value);
      const terms=clean(search).split(' ').filter(Boolean);
      if(run||topic||skill||reach)$('advanced').open=true;
      const active=!!(starter||only||star||topic||skill||reach||run||terms.length);
      if(!run&&!topic&&!skill&&!reach&&(!active||starter))$('advanced').open=false;
      const prev=new Map(visible);
      let n=0,sections=0,hit=0,eligible=0,net=0,inRun=0;
      const showing=[];
      visible.clear();
      for(const id of dirs) {
        const extFile=files[id], el=$('F'+id);
        const narrow=only&&only!==id;
        let count=0,sum=0;
        for(const key of (entry[id]||[])) {
          const f=fn[key];
          const node=$(key);
          const parts=(narrow||(starter&&!first.has(key)))?[]:f.parts.filter(s=>
            (!star||s.s===+star)&&(!topic||s.t===topic)&&(!skill||topics[s.t].keys.includes(skill))&&
            (!reach||(reach==='hit'?s.hit>0:reach==='zero'?s.meas&&!s.hit:!s.meas))&&
            (!run||s.observed.split(' ').some(g=>g.startsWith(run+'=')&&+g.split('=')[1]>0))&&
            terms.every(t=>s.search.includes(t)||extFile.path.toLowerCase().includes(t)||id===t));
          if(node.hidden!==!parts.length)node.hidden=!parts.length;
          if(!parts.length){node.open=false;continue;}
          visible.set(key,parts);
          count++;n++;
          const amount=parts.reduce((t,s)=>t+s.n,0);
          sum+=amount;net+=amount;
          for(const p of parts) {
            sections++;hit+=p.hit;eligible+=p.meas;
            if(run)inRun+=Number(p.observed.split(' ').find(s=>s.startsWith(run+'=')).split('=')[1]);
          }
          if(!prev.has(key)||prev.get(key).map(p=>p.id).join()!==parts.map(p=>p.id).join()) {
            const stars=node.querySelector('.stars'),mark=Math.max(...parts.map(x=>x.s));
            stars.textContent='★'.repeat(mark);stars.setAttribute('aria-label',mark+' 星');
            node.querySelector('.subcount').textContent='L'+(parts.length===f.parts.length?f.a:parts[0].a)+' · '+amount+' 行'+(parts.length!==f.parts.length?' / '+f.n:'');
            const pane=node.querySelector('.fn-info');
            delete pane.dataset.ready;
            if (node.open)output(key);
          }
        }
        const interfaceOnly=!narrow&&!starter&&!star&&!topic&&!reach&&!skill&&!run&&
          (!terms.length||terms.every(t=>extFile.search.includes(t)));
        el.hidden=!count&&!interfaceOnly;
        if(el.hidden){el.open=false;continue;}
        showing.push(id);
        $('count'+id).textContent=count+' 个定义 · '+format(sum)+' 行'+(!count?' · 接口与数据':'');
      }
      for(const id of showing){
        const seq=(entry[id]||[]).filter(k=>visible.has(k));
        seq.forEach((k,i)=>{
          const adjacent=[seq[i-1],seq[i+1]];
          if(adjacent[0]!==next[k][0]||adjacent[1]!==next[k][1]){
            next[k]=adjacent;
            const element=$(k);
            delete element.querySelector('.fn-info').dataset.ready;
            if(element.open)output(k);
          }
        });
        $('F'+id).open=active&&(showing.length<=2||visible.size<14);
      }
      if(!showing.length)$('total').textContent='没有符合条件的区段。请减少筛选条件或清空筛选。';
      else {
        let extra=run?'本组命中 '+format(inRun)+' 行　·　':'';
        $('total').innerHTML=(starter?'开篇　':'')+showing.length+' 份文件 · '+format(n)+' 个定义 · '+format(sections)+' 个区段 · <b>'+format(net)+' 净行</b>'+
          '<br><span class="liveinfo">'+extra+'全部组命中 '+format(hit)+'　·　可计未中 '+format(eligible-hit)+'　·　无独立计数 '+format(net-eligible)+'</span>';
      }
      $('starter').setAttribute('aria-pressed',String(starter));
    }
    const filter=delay(()=>find());
    for(const id of input)$(id).addEventListener(id==='query'?'input':'change',filter);
    $('starter').onclick=()=>{const old=starter;reset();starter=!old;find();};
    $('reset').onclick=()=>{reset();find();};
    $('all-files').onclick=()=>{for (const id of dirs)if(!$('F'+id).hidden)$('F'+id).open=true;};
    $('close-files').onclick=()=>{for (const id of dirs)$('F'+id).open=false;};
    jump=id=>{
      if(!id)return;
      if(id==='first'||/^(star[1-5]|topic\d+|run-\w+)$/.test(id)){
        reset();
        if(id==='first')starter=true;
        else if(id.startsWith('star'))$('star').value=id.slice(4);
        else if(id.startsWith('topic'))$('topic').value=id.slice(5);
        else $('run').value=id.slice(4);
        find(false);reveal($('total'));return;
      }
      const key=id.split('-')[0];
      if(Object.hasOwn(fn,key)){
        if(!visible.has(key)||(id!==key&&!visible.get(key).some(x=>x.id===id))){
          remember();reset();find(false);
          $('mode').textContent='已临时显示全目录。查看目标后可恢复之前的筛选。';
        }
        const el=$(key);$('F'+fn[key].file).open=true; el.open=true;output(key);
        all('.focused').forEach(node=>node.classList.remove('focused'));
        if(id!==key)$(id)?.classList.add('focused');
        reveal($(id)||el);return;
      }
      if(/^F\d\d\d$/.test(id)&&$(id)?.hidden){remember();reset();find(false);}
      reveal($(id));
    };
    find(false);
  }
  window.addEventListener('hashchange',()=>jump(anchor()));
  document.addEventListener('click',e=>{
    const a=e.target.closest('a');
    if(a?.hash&&a.origin===location.origin&&a.pathname===location.pathname&&a.hash===location.hash){
      e.preventDefault();jump(anchor());
    }
  });
  if(anchor())jump(anchor());
})();
