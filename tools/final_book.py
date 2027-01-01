"""Standalone first volume. Only checked public JSON goes into the reader."""
from collections import Counter, defaultdict
from html import escape
from pathlib import Path
import json
import ds4_notes

PROJECT = Path(__file__).resolve().parents[1]
THEME = PROJECT / 'theme'
DATA = PROJECT / 'content' / 'part-1-final'
BOOK = 'part-1-final/'
NAV = [('index','开篇'),('map','业务地图'),('source','源码指南'),('lab','原仓验证'),('skills','能力缺口'),('verify','独立验收')]
STAR = {5:'关键决策',4:'重要机制',3:'业务支撑',2:'辅助约定',1:'按需查阅'}
KIND = {'局部':'局部实现','原理':'原理可迁移','缺口':'限定缺口','U':'证据不足'}
COURSES = [
    ('远程模型与工具回填','先看收到什么。等整个响应验证完成，再看允许哪些工具进入执行。','84 82 83 85 86 92'),
    ('本地 Agent 的一轮行动','把分片解析、分派、回填和重复结果串起来。区分本地生成与远程 API 循环。','8 6 10 4 87 3'),
    ('文件、后台任务与人工确认','按真实效果读工具。已读、已改、已提交、已获批准四件事分别查证。','12 14 13 15 93 16'),
    ('上下文、会话和重启','先确定保存的对象。文件、聊天文本、模型状态和业务结果各有自己的有效期。','95 7 11 5 96 23 24'),
    ('交互与线程间交接','追一条输入从用户界面移交到工作线程，再回到操作者手中。','97 90 94 17 9 19 18 79'),
    ('模型服务的请求与输出','从请求字段到流式回复，逐个确认状态由谁产生、谁消费。','26 27 28 29 30 31 32'),
    ('排队、取消与服务关闭','比较空闲槽和可复用槽，核中断会释放什么、还有谁在等待。','21 22 20 25 33 34'),
    ('应用与引擎的边界','只跟应用需要的输入、返回、失效和释放。模型内的数值实现留到第二篇。','38 46 59 60 61 88 62'),
    ('运行条件与质量对照','先保证输入、参照与判定器可比，再讨论速度和资源。','80 89 91 65 76 98 77'),
]
def read(path):
    return json.loads(path.read_text(encoding='utf-8'))
R, L, K = [read(DATA/(n+'.json')) for n in ('reading','lab','skills')]
F,T,W = R['fn'],R['topics'],R['files']
A = K['skills']
REF = read(PROJECT / 'content/part-1/references.json')
UP = 'https://github.com/antirez/ds4/'
SHA = R['sha']
BASE = UP+'blob/'+SHA+'/'
def e(s):
    return escape(str(s),quote=True)
def link(href,label,css=''):
    cls=f' class="{css}"' if css else ''
    return f'<a href="{e(href)}"{cls}>{e(label)}</a>'
def src(path, label):
    return link(BASE+path,label,'ref')
def pos(path,a,b=None):
    return path+'#L'+str(a)+(('-L'+str(b)) if b and b!=a else '')
def fun(k,txt=None):
    return link('source.html#'+k,txt or F[k]['name'],'mono')
def lines(ks):
    return sum(F[k]['n'] for k in ks)
def cap(k):
    return link('skills.html#'+k,k+' '+A[k]['title'])
def labkey(no):
    if no.startswith('@'):
        return link('lab.html#case-'+no[1:],no[1:],'mono')
    if no.startswith('#'):
        return link('lab.html#run-'+no[1:],L['groups'][no[1:]]['title'])
    return link('lab.html#'+no,no+' · '+L['stacks'][no]['via'],'mono')
def consecutive(items):
    return '　'.join(items)
def dl(entries,cls=''):
    return f'<dl class="{cls}">'+''.join(f'<div><dt>{k}</dt><dd>{v}</dd></div>'for k,v in entries if v)+'</dl>'
def more(label,html,id='',cls='',opened=False):
    return '<details'+(f' id="{e(id)}"' if id else '')+(f' class="{cls}"'if cls else '')+(' open' if opened else '')+'><summary>'+label+'</summary>'+html+'</details>'
def sec(id,title,html,kicker=''):
    return f'<section id="{e(id)}">'+(f'<p class="eyebrow">{e(kicker)}</p>'if kicker else '')+f'<h2>{title}</h2>'+html+'</section>'
def links(*values):
    return '<div class="links">'+''.join(values)+'</div>'
def opts(items):
    return ''.join(f'<option value="{e(k)}">{e(v)}</option>'for k,v in items)
def select(id,title,items,initial):
    return f'<label for="{id}">{title}<select id="{id}"><option value="">{initial}</option>{opts(items)}</select></label>'
def search(id,title,eg):
    return f'<label class="query" for="{id}">{title}<input type="search" id="{id}" autocomplete="off" placeholder="{e(eg)}"></label>'
def book(key,title,subtitle,intro,content,js='',style=''):
    n=[k for k,_ in NAV].index(key)
    css='\n'.join((THEME/p).read_text('utf-8') for p in ('reader.css','final.css'))
    tabs=''.join((f'<a href="{k}.html" aria-current="page">{text}</a>' if key==k else link(k+'.html',text))for k,text in NAV)
    left=link(NAV[n-1][0]+'.html','← '+NAV[n-1][1]) if n else link('../index.html','← 书架')
    right=link(NAV[n+1][0]+'.html',NAV[n+1][1]+' →') if n+1<len(NAV) else link('index.html','回到开篇 →')
    program=(THEME/'final.js').read_text('utf8')
    return f'''<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)} · ds4 · 第一篇最终版</title><meta name="description" content="{e(subtitle)}"><style>{css}</style></head>
<body id="top" data-page="{key}">
<a class="skip" href="#reading">跳至正文</a><header><div class="wrap">
<a class="brand" href="index.html"><b>AI Learning</b>　第一篇最终版</a><nav class="nav" aria-label="篇内导航">{tabs}</nav>
</div></header><main id="reading" class="{style}"><div class="hero">
<div class="eyebrow">DS4　/　{n+1:02}　·　{e(subtitle)}</div><h1>{e(title)}</h1>{intro}</div>
{content}
<nav class="pager" aria-label="前后页">{left}<a href="#top">回到页首 ↑</a>{right}</nav></main>
<footer><div>第一篇最终版　·　纯 C 学 AI　/　{link(UP+'tree/'+SHA,'antirez/ds4 @ '+SHA[:12],'mono')}　·　核对日 {R['checked']}</div>
<div>可将本页单独保存为 HTML。离线跨页请保留同一目录，访问上游原文需要联网。　{link('../index.html','返回书架')}</div></footer>
<script>{js}
{program}</script></body></html>
'''
def home():
    ks=['e0034','e0035','e0042','e0045']
    assert lines(ks)==144
    intro='''<p class="lead">四个工具调用都收齐了，却少了最后的结束事件。程序能写文件吗？</p>'''
    intro+=links(link('#first','先读 4 个函数 · 144 行 →','primary'),link('lab.html#api','对照上游用例'),link('source.html','打开完整目录'))
    intro+=links(link(ds4_notes.address('025','edit'),'写 025 公开笔记 ↗'),link('../ds4-notes/index.html','源码笔记与面试复习'))
    rows=[]
    for j,(k,question,answer) in enumerate(zip(ks,[
        '这一批请求完整吗？','谁能把响应交出去？','每一个结果交给谁？','什么时候继续下一轮？'],[
        '先查结束原因和事件尾标记，再逐笔核名称、编号与参数。如果有一笔解析失败，整批不会交给工具执行。这里仍未检查每种业务的真实权限。',
        '传输结束后把缓冲区尾部处理完。第 594 行同时检查传输结果、整批校验与中断状态，它决定上层拿到成功还是失败。',
        '按顺序处理工具，把结果挂回原调用号。图像另放在后面，避免插进尚未回齐的工具消息。中途取消也要交代剩余调用。',
        '先看第 845–857 行。成功时记录回答，有工具才执行，再释放本轮响应。无工具或已中断时结束，有工具时还要看下一轮输入。']),1):
        f=F[k]
        rows.append((f'<span class="num">{j:02}</span>'+fun(k)+f'<br><span class="hint">{f["n"]} 净行　'+src(pos(W[f['file']]['path'],f['a'],f['b']),f'L{f["a"]}–{f["b"]}')+'</span>',
                     '<strong>'+question+'</strong><br>'+answer))
    page=sec('first','先找到“允许执行”的那一行',
        '<p>从文件 <code>025　ds4_agent_api.h</code> 读起。这份头文件实现了远程模型会话。先读校验，再读谁调用它，最后把执行和下一轮接起来。</p>'+
        dl(rows,'start-list')+
        '<p class="note"><b>读完再回放一次。</b> 实际调用从 <code>api_turn</code> 进入，<code>api_complete</code> 调用 <code>api_validate</code>。完成检查后，<code>api_turn</code> 才可能调用 <code>api_execute</code>。工具分派继续到 '+fun('f0298')+'。</p>'+
        links(link('source.html#first','在源码指南中只看这 144 行'),link('source.html#F025','看同一文件的 50 个定义')),'01　/　从底向上')
    page+=sec('witness','对照两次运行，文件为什么只出现了一次？',
        '<p>上游的 Python 脚本扮演模型服务，真正接收响应、校验和执行的是 C 程序 <code>ds4-agent</code>。这两例都在本地回环完成，无需真实模型账号。</p>'+
        dl([(labkey('@tools'),'收到完整工具批次。原脚本检查输出文件的实际内容、四个回填编号、下一轮消息次序和图像。'),
            (labkey('@missing_done'),'即使已有结束原因，流式响应还少了最后的 <code>[DONE]</code>。进程返回失败，目标文件没有创建。')])+
        '<p>这能解释一次提议如何被拦住。若文件已改好、回执却丢了，光看会话记录还不知道该不该重试。</p>'+
        links(link('lab.html#build','查看原仓命令和实测条件'),link('verify.html#joint05','继续看回执丢失的边界')),'02　/　看得到的结果')
    page+=sec('next','沿着一个项目读下去',dl([
        (link('map.html','业务地图'),'按九类问题查 60 个主题，区分本地行动轮、远程模型调用和服务端请求。'),
        (link('source.html','从底向上源码阅读指南'),'33 份文件、1,601 个函数定义、1,729 个区段。五档星级全部保留，按原件链接回看前置、调用点和分支。'),
        (link('lab.html','原仓验证'),'查 15 组运行、21 组双断点记录和仍需真实模型或产物的入口。'),
        (link('skills.html','能力与缺口'),'112 项逐一标明源码能支持到哪里，再看岗位、课程、研究依据与独立验收。'),
        (link('verify.html','独立验收'),'用接收端记录检查一次动作和一次重启。五个独立设计目标都需要本人完成。')]),'03　/　按问题选读')
    page+=sec('edition','本版读到哪里',f'''<p>第一篇只读 ds4 的 Agent Harness 与 AI 应用工程。本版固定在 2026 年 12 月 30 日的上游提交 {link(UP+'commit/'+SHA,SHA[:12],'mono')}。与上次固定版本相隔 12 个提交，17 个文件有变化。其中，{link(UP+'commit/2be6726c4a424bdd9950c48951cf461ff2fceab4','12 月 28 日的更新')} 增加了远程工具循环和回环测试。</p>
<p>第一篇共取 <strong>37,929 个有效净行</strong>，占本版 54 份自有产品 C 文件与头文件中 144,867 个函数净行的 26.18%。这是可检索的阅读范围。首次对照只需上面的四个函数。引擎内部算法留到第二篇。</p>'''+
        links(link('map.html#measure','核对计量与星级'),link(UP+'compare/'+R['prior']+'...'+SHA,'查看上游差异'),link('source.html#F020','应用与引擎接口')))
    return book('index','读懂一次 Agent 行动','Agent Harness 与 AI 应用工程',intro,page,style='prose')

def map_page():
    cards=[];index=[]
    for i,(title,why,ids) in enumerate(COURSES,1):
        keys=ids.split()
        n=sum(T[t]['net'] for t in keys)
        index.append((link('#family'+str(i),f'{i:02}　'+title),f'{len(keys)} 个主题 · {n:,} 行　'+e(why)))
        choices=[]
        for t in keys:
            r=T[t]
            data=[(k,s)for k,f in F.items()for s in f['parts']if s['t']==t]
            marks=Counter()
            for k,s in data:
                marks[s['s']]+=s['n']
            direct=[link('lab.html#'+m,m+' '+d['via'],'mono')for m,d in L['stacks'].items()if d['key'] in {u for u,_ in data}]
            topiclab=consecutive(link('lab.html#run-'+j,z['title'])for j,z in L['groups'].items()if t in z['topic'])
            label=f'<strong>{e(r["name"])}</strong> <span class="subcount">{len(set(k for k,_ in data))} 个定义 · {r["net"]:,} 行</span>'
            morebody='<p>'+e(r['why'])+'</p>'+dl([
               ('源码切入点',consecutive(fun(k)for k in r['focus'])),
               ('分星净行','　'.join(f'{v} 星 {marks[v]:,} 行' for v in STAR if marks[v])),
               ('原仓对照',topiclab),('有断点的函数',consecutive(direct)),
               ('能力对照',consecutive(cap(k)for k in r['keys'])),
               ('独立核验',e(r['check']))]) + links(link('source.html#topic'+t,'筛出本主题全部区段 →'))
            choices.append(more(label,morebody,'T'+t,'spread'))
        cards.append(sec('family'+str(i),title,'<p>'+why+'</p>'+''.join(choices)+links(link('#atlas','回到九类问题 ↑')),f'{i:02}　/　{n:,} 净行'))
    intro='<p class="lead">按业务查实现，按文件查依赖。展开一个主题，看它要解决的问题、关键函数、验证方法和实际阅读量。</p>'+links(link('#atlas','九类问题'),link('#measure','统计口径'),link('#bound','只取一部分的函数'))
    page=sec('atlas','你想追到哪一步？',dl(index)+'<p class="note">每一行只归一个主主题，同一函数可以在不同区段承担不同职责。能力与测试链接供对照，结论以各自的范围为准。</p>')
    page+=''.join(cards)
    cats=Counter()
    for f in F.values():
        for s in f['parts']:cats[s['s']]+=s['n']
    labels={5:'先读放行、提交、回填、停止和恢复的决策点。',4:'查会改变后续状态或输出的重要分支。',3:'把上下游输入、转换和结果接起来。',2:'在首次遇到时确认参数、资源和错误约定。',1:'需要定位配置、格式或辅助入口时回查。'}
    page+=sec('measure','为什么读这些行？',
       '<p>先按任务、课程、先修和可独立验收的职责选区段。星级表示这个区段在学习中值得投入多少注意力。它不衡量作者水平、代码质量、实验成功率或岗位权重。</p>'+
       dl([(link('source.html#star'+str(v),'★'*v+'　'+STAR[v]),f'<b>{cats[v]:,} 行</b>　'+labels[v])for v in STAR])+
       '<p>统计按提交、相对路径和物理行号去重。计入签名、花括号和函数体的有效代码行，排除空行、纯注释及预处理指令行。含实现的头文件只计一次。单列的声明、类型、数据和宏不会额外计入函数净行。</p>'+
       dl([('分母','核对上游 3,562 个普通文件。54 份自有产品 C 与头文件包含 4,580 个函数定义，合计 144,867 净行。第三方、独立测试文件、非 C 脚本和专用后端等不属于这一分母。'),
           ('分子','第一篇 33 份文件中 21 份计入函数行，另 12 份仅查接口或数据。计入 1,601 个定义中的 1,729 段，共 37,929 净行。同一文件中的测试条件分支也不会算进第一篇。'),
           ('条件编译','按受审源码分支取并集。远程传输开启时的实现与关闭时的替代逻辑分别记录。单次 CPU 构建不会进入所有分支。'),
           ('链接与行数','原文链接保留阅读上下文，净行按区段内的有效地址累计。打开区段可查逐行范围、可计位置和实测命中。扣除空白、注释与未选分支后再比较数量。'),
           ('实验观察','13,590 行在指定构建有命中，14,438 行有计数位置但未命中，9,901 行无独立计数位置。三者覆盖本版选区。某行执行过也可能返回错误。')])+
       more('查看分母内另列的 106,938 行',dl([(e(n),f'{v:,} 行')for n,v in sorted(R['omitted'].items(),key=lambda p:-p[1])])+'<p class="hint">对仅选部分代码的函数，类别指它的归属，数量只统计未选部分。</p>'))
    page+=sec('bound','跨篇或测试区段怎样处理？','<p>11 个引擎相关定义只取调用契约、状态变化或错误返回。另一个评分程序入口剔除了测试钩子。同名定义按原文件与起始行区分。</p>'+
       dl([(fun(k),f'{e(W[f["file"]]["path"])}　L{f["a"]}　·　读 {f["n"]} 行，另列 {f["omit"]:,} 行')for k,f in F.items()if f['omit']])+
       more('查看上游 17 个变化文件', '<ul>'+''.join('<li>'+src(p,p)+'</li>'for p in R['changes'])+'</ul>'))
    return book('map','业务地图','九类问题与 60 个技术主题',intro,page,style='prose')

def lab_page():
    intro='<p class="lead">上游已经准备了能运行的脚本与 C 测试。先复核工具实际做了什么，再从测试断点追到业务函数。</p>'+links(link('#build','构建条件'),link('#api','12＋1 个原仓用例'),link('#runs','15 组运行'),link('#frames','断点与调用栈'),link('#pending','仍缺条件'))
    page=sec('build','先确认这条路径能跑',
       '<p>本轮用原仓固定提交、Linux CPU 构建、可用的 libcurl 开发库与 pkg-config、Python 3、C 编译器和 make。先核对提交，在隔离的临时工作区运行。脚本使用自己的本地响应端，测试会写临时文件。无需模型权重或真实账户。</p>'+
       f'<pre><code>git rev-parse HEAD\n# {SHA}\npkg-config --modversion libcurl\nmake cpu\npython3 tests/test_agent_api.py</code></pre>'+
       '<p>保持 <code>DS4_AGENT_LOCAL_MODEL</code> 未设置。这样运行的是本轮复核过的无本地权重交互分支。检查输出中的每个用例和退出状态。不要给 Python 开启优化模式，脚本使用断言。缺少 libcurl 时，二进制可能仍能构建，但远程入口不可用。切换构建条件时使用新的干净工作区。</p>'+
       links(src('Makefile','原仓 Makefile'),src('tests/test_agent_api.py#L132-L184','原仓输入与断言'),fun('e0052','关闭传输时的路径'))+
       more('继续构建原仓前端测试与调试目标',
          '<p>标准 CPU 构建只负责五个程序。下面的上游测试目标还会构建单独的测试程序，执行服务端、Agent 和网页恢复检查。命令按本次 Linux 环境列出。</p>'+
          '<pre><code>'+e(L['build'][1]+' test-frontends')+'</code></pre>'+
          '<p>要跟断点时，另取相同提交的干净副本，以低优化的计数配置构建。先备好 GDB，再按后面的具体原测试设置断点。</p>'+
          '<pre><code>'+e(L['build'][2]+' cpu ds4_agent_test ds4_test')+'</code></pre>'+
          links(src('Makefile#L1492-L1522','前端测试目标'),src('tests/test_agent_api.py#L343-L345','交互测试分支')))+
       more('本轮实测环境与限制','''<p>两次空白无盘虚拟机，4 vCPU、4 GiB 锁定内存，只有回环网络，普通用户执行。Alpine 3.22.8、GCC 14.2.0、libcurl 8.14.1、Python 3.12.16。全新重建时，五个普通前端程序的二进制指纹与首次一致。</p>
<p>另用关闭远程依赖的构建作对照，入口返回 1 并提示重新构建。这个对照未计入主计数。计数构建与普通构建分别运行。服务端日志包含时间，原始摘要有差异，复跑剔除时间前缀后其余输出相同。</p>
<p>所有结论限助手的本轮环境。没有新的演示程序、外部真实模型或个人独立复测。</p>'''))
    page+=sec('api','工具调用写进文件了吗？','<p>前 12 项逐一调用原版 <code>ds4-agent</code>。最后一项在伪终端中验证交互。替身给出模型响应，只能用来判断宿主行为。</p>'+
       dl([(f'<span class="mono" id="case-{k}">{e(k)}</span>',f'<b>{e(r["title"])}</b><br>{e(r["seen"])}<br><span class="lite">'+src(r['input'],'模拟输入')+src(r['source'],'原断言')+''.join(fun(n)for n in r['focus'])+'</span>') for k,r in L['api'].items()])+
       '<p class="note">每个用例后的函数给出阅读方向。同一组计数没有拆到每个输入。<code>conflict</code> 故意给出冲突的结束原因。调用编号重复的判断另见 '+fun('e0034')+'，该用例没有直接验证编号冲突。压缩后只写一次标记也无法证明并发幂等。</p>'+
       links(link('source.html#first','回到 4 个关键函数'),link('verify.html#S-03','看独立幂等要求')))
    tests=[]
    for k,x in L['groups'].items():
        tests.append(more('<strong>'+e(x['title'])+'</strong>　<span class="subcount">两种构建均返回 0</span>',
            '<pre><code>'+e(x['run'])+'</code></pre><p>'+e(x['result'])+'</p><p class="note">'+e(x['limit'])+'</p>'+
            links(src(x['source'],'上游入口'),link('source.html#run-'+k,'查看本组命中的业务区段'),*(link('map.html#T'+t,T[t]['name']) for t in x['topic'])),'run-'+k,'spread'))
    page+=sec('runs','15 组原仓运行分别证明什么？','<p>命令按原仓根目录给出。先备好对应构建目标，部分脚本另需 Python 包、伪终端或 Bash。上面的 API 脚本算一组。附属的七份 Python 脚本另有 62 个用例，不累加为 62 个应用闭环。</p>'+
        ''.join(tests)+more('理解执行计数','<p>另以低优化的 GCC 覆盖构建对 15 组分别计量，共 107 个对象。程序退出后比对两种报告的文件和行号，按物理位置求并集。不同测试可能命中同一行，同组命中也不能证明某个输入触发了全部路径。</p><p>1,009 个入选定义至少有一个命中行。其中 858 个可从同一组的原仓入口沿静态关系找到路线。只有下列实际停下并核过调用栈的个案，才给出动态帧证据。</p>'))
    traces=[]
    for k,x in L['stacks'].items():
        frames=[]
        for code,n,p,line in x['frames']:
            target=fun(code)if code in F else '<code>'+e(n)+'</code>'
            frames.append('<li>'+target+'　'+src(pos(p,line),f'{p} · {line}')+'</li>')
        traces.append(more('<span class="num">'+k+'</span>'+e(x['when']),'<p><b>观察点</b>　'+e(x['check'])+'</p>'+
            '<p class="hint">按调用者到被调者排列。帧的行号是调试器停留位置，可能与函数定义起点不同。</p><ol class="trace">'+''.join(frames)+'</ol>'+
            dl([('原测试',src(x['source'],x['test'])),('跟踪入口',fun(x['key'])+'　'+link('source.html#'+x['key'],'打开业务依赖'))])+
            more('查看原仓命令与断点顺序','<pre><code>'+e('gdb --args '+x['cmd']+'\nbreak '+x['test']+'\nrun\nbreak '+x['via']+'\ncontinue\nbt')+'</code></pre><p class="hint">使用带调试符号的同版程序。核对当前栈内仍有原测试，再继续运行到退出。函数被内联或有同名实现时要按文件和行号定位。</p>'),k,'spread'))
    page+=sec('frames','从测试跟到业务函数','<p>21 组使用测试入口与业务入口两个断点，保留 95 个实际栈帧。问题按本次核验编号查阅，编号不连续。上游测试函数和应用实现分开计量。</p>'+''.join(traces))
    page+=sec('pending','哪些应用还不能算跑通？','<p>原仓本地 Agent 和 Server 分别尝试了三份不兼容的 GGUF，六次都因缺少 <code>deepseek4.block_count</code> 退出。没有带兼容权重的真实推理结果。</p>'+
        dl([(src(x['source'],x['title']),e(x['status'])+'　'+e(x['limit']))for x in L['pending']])+
        links(link('skills.html#T-09','看宿主能力边界'),link('verify.html#joint18','换题与个人复验')))
    return book('lab','原仓验证','从测试到实际行为',intro,page,style='prose')

def field_text(d):
    lo,hi=d['direct']
    a,b=d['infer']
    visible=f'岗位字段或摘录涉及 {lo} / {hi} 岗。' if lo+hi else '没有可直接对照的岗位字段或摘录。'
    if d['nature']:visible+='原栏性质涵盖'+'、'.join(d['nature'])+'。'
    return e(visible+(f'另有 {a} / {b} 岗用于工程推导，两类可能重叠。' if a+b else ''))
def floatlinks():
    return '<div class="float-tools" hidden><a href="#find">回到筛选 ↑</a></div>'
def skill_page():
    categories=list(dict.fromkeys(d['group']for d in A.values()))
    levels=list(dict.fromkeys(d['level']for d in A.values()))
    filters=search('query','查能力、技术或课程编号','如 幂等、T-09、HA01')+select('scope','证据边界',KIND.items(),'全部边界')+select('level','学习范围',[(n,n)for n in levels],'全部范围')+select('depth','掌握目标',[(k,k+' · '+v)for k,v in [('P2','调试复现'),('P3','修改验证'),('P4','独立实现'),('P5','独立设计')]],'全部深度')+select('group','能力领域',[(n,n)for n in categories],'15 个领域')
    intro='<p class="lead">从业务能力反查 ds4。有的函数能直接讲清一个机制，有的只适合说明思路。对照动作是否真的完成，还需要独立证据。</p>'+links(link('#find','筛选 112 项'),link('verify.html','查看 5 项独立设计目标'),link('#limits','怎么理解数字'))
    page=sec('limits','先分清四种判断',dl([
      ('局部实现　36','找到能承担部分职责的具体实现。其中一些仅依据源码，已运行的部分另列原仓观察。'),
      ('原理可迁移　23','思路可以借鉴，业务对象或适用条件有变化，需独立实现并复验。'),
      ('限定缺口　4',consecutive(cap(k)for k,v in A.items()if v['status']=='缺口')+'。已定位的机制无法单独履行这些约定。'),
      ('证据不足　49','在固定版本与本轮证据内仍无充分依据。其中 21 项属交付主干。不能据此断定仓库没有相关代码。')])+
      '<p class="note">72 项交付主干中有 29 项局部、18 项原理、4 项限定缺口、21 项待证。岗位深化、场景专项、跨篇接口和就业配套按需查。所有深度都是目标，个人掌握均待独立验证。</p>'+
      more('岗位、课程与技术依据怎么读？','''<p>岗位计数依次为京沪 1–3 年 / 3–5 年，每档 36 岗，来自 2026 年 12 月 28 日留存的有效社招样本。样本按目标定向选择，不能推断当前在招、市场占比或录用概率。按能力与岗位去重，标签可重叠。</p>
<p>原栏可能是职责、任职、备选或加分。工程推导分列，27 项没有直接主题或摘录。频次不折分。课程依据来自尚硅谷 185 项 AI 核心与 19 项配套，课程题名或图示只能支持定位。保留 95 项原判据的适用范围，未强配无关项目。</p>
<p>论文、规范与上游实现按历史索引列出处，未全部重新下载。MCP 按指定版本分别验收。本卷中模型服务的格式与 MCP 协商分开判断。岗位语言、框架和履历要求独立保留。</p>'''))
    page+='<section id="find"><h2>按学习目标查证据</h2><div class="toolbar"><div class="filters">'+filters+'</div><div class="tools"><button id="reset" type="button">清空筛选</button><button id="only-five" type="button">只看 P5</button><button id="only-missing" type="button">只看限定缺口</button></div><p id="total" class="results" aria-live="polite">112 项能力</p></div></section>'
    for group in categories:
        contents=[]
        for k,v in A.items():
            if v['group']!=group:continue
            morelinks=consecutive(labkey(o)for o in v['lab'])
            note='没有取用同题实测。' if not morelinks else '只作同题对照。逐例以原断言为限，整组计数无法定位到单个输入。'
            index=consecutive(fun(n)for n in v['entry'])
            use='源码定位'if v['status']=='局部' else '对照位置'
            lesson='<br>'.join(e(t+'　'+K['courses'][t][0]+' · '+K['courses'][t][1]+'　'+K['courses'][t][2])for t in v['courses'])
            crit='<br>'.join(e(t+'　'+K['criteria'][t]) for t in v['checks'])or '未强配旧判据，按原始依据和独立任务核验。'
            references='<br>'.join(link(REF[t][1],t+'　'+REF[t][0])for t in v['sources'])
            de='<div class="inset"><p>'+e(v['read'])+'</p><p><strong>还要补什么</strong>　'+e(v['remain'])+'</p></div>'
            de+=dl([('学习目的',e(v['goal'])),('原理',e(v['principle'])),('前置能力',consecutive(cap(n)for n in v['deps'])or '无图内前置'),
              (use,index or '没有合适的函数定位。'),('原仓观察',(morelinks+'<br>' if morelinks else '')+'<span class="hint">'+note+'</span>'),
              ('独立验收',e(v['verify'])),('易误判处',e(v['limit'])),('设计目标',link('verify.html#'+k,'查看同一目标的真值与迁移要求')if v['depth']=='P5'else '')])
            de+=more('岗位、课程、判据与出处',dl([('京沪样本　1–3 / 3–5',field_text(v['field'])),('课程定位',lesson),('适用判据',crit),('依据索引',references)]))
            label=f'<span class="key">{k}</span><strong>{e(v["title"])}</strong> <span class="subcount">{v["level"]} · {v["depth"]} · {KIND[v["status"]]}</span>'
            box=more(label,de+links(link('#'+k,'本项直达'),link('#find','回到筛选')),k,'spread skill')
            contents.append(box.replace('<details ',f'<details data-status="{v["status"]}" data-depth="{v["depth"]}" data-level="{v["level"]}" ',1))
        page+=f'<section class="skillset" data-topic="{e(group)}"><h2>{e(group)}</h2>'+''.join(contents)+'</section>'
    return book('skills','能力与缺口','15 个领域 · 112 项能力',intro,page+floatlinks(),style='prose')

def verify_page():
    intro='<p class="lead">如果答复、日志和实际结果互相矛盾，应该相信哪一份记录？从五个独立设计目标查验收条件。所有条目都待本人完成。</p>'+links(link('#goals','5 项 P5'),link('#joint','18 种联合情形'),link('#subjects','27 个工程主题'))
    page=sec('goals','同一笔请求，分五件事查',
        '<p>先明确允许做什么，再从独立接收方确认动作是否生效。若回执丢失，要能说清何时应当等待、查账或请求人工判断。之后再检查重启后的行为与最终答复。</p>'+
        '<p class="note">下面是独立验收要求。原仓脚本与双断点能支持局部阅读。真实模型、跨进程、异源双端、独立设备反馈、本人换题实现和延迟复验分别收证。</p>')
    for v in K['goals']:
        k=v['id'];x=A[k]
        page+=sec(k,e(x['title']),'<p class="lead">'+e(v['topic'])+'？</p>'+dl([
            ('已有边界',e(x['read'])),('本人设计',e(v['task'])),('谁给出真值',e(v['truth'])),('验收条件',e(v['require'])),('换题复查',e(v['transfer'])),
            ('联合情形',consecutive(link('#joint'+t,t+' '+K['cases'][int(t)-1]['title'])for t in v['cases']))])+
            links(cap(k),link('skills.html#G-02','分层真值')),k+'　/　'+v['course']+'　·　'+KIND[x['status']])
    page+=sec('joint','18 种联合情形','<p>对照入口只说明可以从哪里观察，不代表对应情形整体已通过。</p>'+
      ''.join(more('<span class="num">'+z['id']+'</span><strong>'+e(z['title'])+'</strong>',dl([
        ('本仓观察',e(z['note'])),('可对照',consecutive(labkey(x)for x in z['obs'])),('另行验证',e(z['more'])),
        ('独立通过条件',e(z['accept'])),('范围',e(z['limit'])),('对应能力',consecutive(cap(k)for k in z['keys']))]),'joint'+z['id'],'spread')for z in K['cases']))
    page+=sec('subjects','27 个工程主题','<p>同一项能力可能同时影响多个主题。先用具体业务结果确定验收责任，再回查需要读的代码。</p>'+
        ''.join(more('<span class="num">'+z['id']+'</span>'+e(z['title']),'<p>'+e(z['scope'])+'</p>'+links(*(cap(k)for k in z['keys'])),'item'+z['id'],'spread')for z in K['subjects'])+
        '<p class="note">个人耗时、提示依赖、迁移和延迟复验目前均无实测。页面记录的是要求和研究证据，未自动给出学习成绩。</p>')
    return book('verify','独立验收','Agent Harness · P5',intro,page,style='prose')

def code_page():
    intro='<p class="lead">先看一条调用如何结束，再从最小依赖往上读。每个文件独立编号，筛选只改变显示范围。展开函数即可查逐段原文、调用位置、命中证据和独立核验。</p>'
    intro+=links(link('#first','只看开篇 144 行','primary'),link('#F024','024 行动轮'),link('#F025','025 远程会话'),link('#F026','026 模型服务'),link('map.html#measure','计量口径'))
    intro+=links(link('../ds4-notes/index.html','源码笔记与面试复习'),link(ds4_notes.address('025','edit'),'写 025 公开笔记 ↗'))
    keys={k for z in T.values()for k in z['keys']}
    controls=(search('query','搜索函数、文件、区段或符号','如 api_turn、回填、ds4_server.c')+
        select('star','区段星级',[(s,'★'*s+' '+v)for s,v in STAR.items()],'全部星级')+
        select('file','文件',[(n,n+' '+v['path'])for n,v in W.items()],'全部文件')+
        '</div><details id="advanced"><summary>更多筛选　·　知识点、能力、原仓计数和测试组</summary><div class="filters">'+
        select('topic','知识点',[(n,T[n]['name'])for _,_,group in COURSES for n in group.split()],'全部 60 个主题')+
        select('ability','能力线索',[(k,k+' '+v['title'])for k,v in A.items()if k in keys],'全部主题关联')+
        select('reach','原仓计数',[('hit','至少一行命中'),('zero','可计但未命中'),('na','无独立计数位置')],'全部区段')+
        select('run','按原仓组命中',[(n,v['title'])for n,v in L['groups'].items()],'不限运行组'))
    ids=['first']+['star'+str(s)for s in STAR]+['topic'+n for n in T]+['run-'+n for n in L['groups']]
    targets=''.join(f'<span id="{s}"></span>' for s in ids)
    page='''<section id="find"><h2>查找源码</h2>'''+targets+'''<div class="toolbar"><div class="filters">'''+controls+'''</div></details>
<div class="tools"><button id="reset" type="button">清空筛选</button><button type="button" id="starter" aria-pressed="false">开篇四函数</button>
<button type="button" id="all-files">展开文件</button><button type="button" id="close-files">收起文件</button><button type="button" id="restore" hidden>恢复之前的筛选</button></div>
<p class="results" id="total" role="status" aria-live="polite">33 份文件 · 1,601 个定义 · 1,729 个区段 · 37,929 净行</p>
<p class="booknote" id="mode">星级按区段筛选，函数显示所见区段的最高星。按运行组选择会保留命中区段的全部净行，命中行单列。能力仅作主题线索。</p></div>
<noscript><p>展开文件可直接查原文。组合筛选与依赖详情需要启用本页内嵌 JavaScript，无须联网。</p></noscript></section>'''
    page+=more('如何读这份目录和行号？','''<p>文件从 001 起按接口、状态和调用依赖排列。文件内用独立的三位序号，原文行号保持不变。12 份仅列声明、类型或题库入口的文件仍值得先看，净行为零。</p>
<p>先读命中的源段，查直接前置，再沿上层返回。024 提供工具分派和宿主状态，025 提供远端会话，两份文件合读。同名实现可能处在互斥的编译路径上，尤其要区分启用远程支持的实现和关闭后的本地替代。</p>
<p>读左侧星级时把它当作当前主题的精读提示。单击函数行查看输入与返回、状态线索、调用方、声明与对应源码。静态符号和调用顺序需要用实测收窄。没有计数位置的行无法按“未执行”处理。</p>'''+
           links(link('map.html#measure','净行与星级口径'),link('lab.html#frames','实测调用栈'),link('skills.html','核对真实能力边界')),'how','spread')
    byfile=defaultdict(list)
    for k,z in F.items():byfile[z['file']].append(k)
    for n,v in W.items():
        title=f'<span class="num">{n}</span><code>{e(v["path"])}</code><span class="about-file">{e(v["title"])}</span><span class="subcount" id="count{n}">{v["count"]} 个定义 · {v["lines"]:,} 行</span>'
        info='<div class="file-read"><p>'+e(v['read'])+'</p><p><b>核验</b>　'+e(v['test'])+'</p>'
        info+=links(src(v['path'],'固定原件 ↗'),link(ds4_notes.address(n,'edit'),'写公开笔记 ↗'),
                    link('../ds4-notes/index.html#F'+n,'复习本文件'),link('#F'+n,'文件直达'),link('#find','回到筛选'))+'<div class="aux"></div>'
        if v['decl']:
            decl=''.join('<li>'+e(typ)+'　'+src(pos(v['path'],a,b),name)+'　<span class="numsmall">L'+str(a)+('–'+str(b) if a!=b else '')+'</span></li>'for name,typ,a,b in v['decl'])
            info+=more(f'接口、类型与数据入口 · {len(v["decl"])}','<ul class="split">'+decl+'</ul>',cls='decl',opened=not v['count'])
        info+='</div>'
        subs=[]
        for k in sorted(byfile[n],key=lambda p:F[p]['i']):
            z=F[k]
            star=max(o['s'] for o in z['parts'])
            label = ' · 关闭远程' if z['parts'][0]['t']=='92' else (' · 启用远程' if n=='025' else '')
            row=(f'<span class="numsmall">{z["i"]:03}</span><code>{e(z["name"])}<span class="label">{label}</span></code><span class="stars" aria-label="{star} 星">{"★"*star}</span>'
                 f'<span class="subcount">L{z["a"]} · {z["n"]:,} 行</span>')
            body='<div class="fn-info">' + ''.join(f'<span id="{o["id"]}"></span>'for o in z['parts'])+'<noscript>'+consecutive(src(pos(v['path'],o['a'],o['b']),f'{o["s"]} 星 · {o["n"]} 行原文')for o in z['parts'])+'</noscript></div>'
            subs.append(more(row,body,k,'fn'))
        page+=more(title,info+''.join(subs),'F'+n,'file')
    page+=floatlinks()
    model=dict(sha=SHA,files={n:{k:p[k]for k in ('path','before','duo','edges')}for n,p in W.items()},fn=F,topics=T,reasons=R['reasons'],
               skills={k:[v['title'],KIND[v['status']]]for k,v in A.items()},tests=L['tests'],
               groups={j:r['title'] for j,r in L['groups'].items()},frames={t:c['key']for t,c in L['stacks'].items()})
    js='const DS4='+json.dumps(model,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')+';\n'
    return book('source','从底向上源码阅读指南','33 份文件 · 全星级阅读',intro,page,js)
def pages():
    makers=[home,map_page,code_page,lab_page,skill_page,verify_page]
    return {BOOK+n+'.html':fn() for (n,_),fn in zip(NAV,makers,strict=True)}
