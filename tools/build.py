"""Build the Chinese static reader. Run python tools/build.py with Python 3.10+."""
from collections import defaultdict
from html import escape
from pathlib import Path
import json
import shutil
from part1 import pages as volume_pages

ROOT = Path(__file__).resolve().parents[1]
CONTENT = ROOT / 'content'
THEME = ROOT / 'theme'
OUT = ROOT / 'docs'
GITHUB = 'https://github.com/OsakaKasugaAyumu/AI-Learning'
HARNESS = 'https://osakakasugaayumu.github.io/Harness/'
SITE = 'AI Learning · 纯 C 学 AI'
PAGES = {}
NAV = [('index.html','总览'),('tasks.html','任务卡'),('notes.html','学习笔记'),('road.html','四种用途'),('skills.html','企业技能'),('checks.html','验证方法'),('repos.html','源码索引'),('record.html','学习记录')]
DEPTH = {'P1':'说清原理','P2':'调试复现','P3':'修改验证','P4':'独立实现','P5':'独立设计'}
SECTIONS = [
 ('判断模型该做什么','从一条温度请求开始，分开看模型提议、程序放行和实际读数。','01 02 05 03 04'),
 ('让一次行动可以恢复','加入权限、丢失的回执和中断。再缩短输入，检查必要的上下文还在不在。','06 07 08 09'),
 ('让回答有据可查','从两份手册开始，逐项检查权限、检索、引用和缺少依据时的回答。','10 11 12'),
 ('接入协议与真实设备','分别实现 MCP 两端，检查命令是否生效，再独立设计能从错误中恢复的 Agent。','13 14 15 16 17 18 19'),
 ('从词元到自己的推理引擎','沿一条固定输入核对张量、注意力和缓存。最后把自己的模型接回原来的应用。','20 21 22 23 24 25 26 27 28'),
 ('找到瓶颈再优化','用标量结果作基准，每次改变一种访存方式、并行策略或数值表示。','29 30 31 32')
]
ROUTES = [
 ('AI 应用核心','如何让模型可靠地完成任务？','从一句话走到可独立核对的业务结果。','先写一个能停下来的 C 循环，逐步加入权限、重试、检查点和记忆。再接入检索与 MCP，最后在没有示范的情况下独立设计 Agent Harness。','能区分模型选错、程序误放、执行失败和评测漏判。用换过的工具复测，仍能解释每次行动。','01 04 05 07 12 15 18','08 36 34 06 07 33 52'),
 ('个人职业差异化','如何确认设备真的做到了？','让软件记录和物理世界的变化相互印证。','把状态机、消息队列、超时和硬件调试经验用到设备 Agent。先用主机模拟，再核对真实反馈。端侧模型从小图、内存峰值和整数算子入手。','能查明命令去了哪里、设备何时改变、反馈是否属于本次请求。模拟和实机分别保留证据。','06 07 16 17 19 32','25 27 55'),
 ('AI 底层技术深入','能从一串数字重建模型的输出吗？','独立写出简化引擎，再把它接回应用。','先核权重和标量算子，再做因果注意力、生成与 KV 缓存。测量访存、SIMD、线程、量化的影响。多机调度、训练、低秩适配根据任务再展开。','用相同输入核对整个词表和中间结果。接回原来的工具任务后，重新检查模型选择与最终效果。','20 21 22 23 26 27 28 29 32','11 37 45 46'),
 ('AI 专项能力扩展','语音和图像怎样变成可靠的输入？','从一个可核查的感知任务进入多模态系统。','先选识别一句话或读出一行仪表数字。分别验证采集、预处理、识别、结构化与后续动作。需要语音合成或图像生成时，再引入对应模型。','改变噪声、光照或输入边界，追到首个错误位置。转写准确、意图正确和设备执行分别检查。','05 16 17 19','37 42 46')
]
PURPOSES = [
 ('转型主线','程序怎样把模型建议变成受控行动？这里把工具循环、协议、检索和记忆放在一起，因为它们都直接影响一次任务能否正确交付。',[
  ('工具与运行时','先核对模型提议、实际执行和业务结果。再看提示与上下文、参数、权限、重试、幂等、检查点和重放。','A01 A02 A03 A05 A06 A07 A09 A11'),
  ('协议与互通','MCP 是模型上下文协议。独立实现客户端和服务端，各自对接另一套实现之后，再让两端互通。','M01 M03 M04 M05 M07'),
  ('知识与记忆','RAG 指检索增强生成。把文档切分、表示、过滤、召回、重排、生成、引用和拒答逐项验证。向量库只负责其中一段。','R02 R03 R04 R07 R08 R09 R10 R11 R12'),
  ('评测与交付','准备失败样本，核对自动判定、回归、追踪、告警和回退。再按职责检查外部接口和实际成本。','V01 V04 V07 V08 V13 V15')]),
 ('发挥嵌入式经验','这里的任务最终受设备状态、内存和时限约束。状态机、通信、定点运算与调试经验能否迁移，要看换了任务之后的独立结果。',[
  ('动作与反馈','先核对同一台设备的命令、回执和独立观察。再改变断连、重复指令和时限条件，验证如何安全恢复。','D02 D03 A07'),
  ('模型上板','从计算图、微控制器上的小模型和端侧语言模型入手。对比主机与设备输出，同时测量静态内存、峰值和时延。','D01 L14 L16'),
  ('整数算子','从 C 标量实现检查舍入、饱和和累加，再对照设备上的实际优化分支。','L08 L09 L15')]),
 ('长期技术深度','这里的问题发生在模型内部。把分词、推理、性能和训练放在一起，便于沿同一份输入追到首次计算差异。',[
  ('基础推理','用纯 C 独立完成小型 Transformer 的前向、选词和终止。把键值缓存与重算对齐，再把引擎接回原应用。','L01 L02 L03 L04 L05 L06 L07'),
  ('性能与调度','先做访存、单指令多数据并行、线程池与量化。需要时再看批处理、前缀复用、混合专家调度和多机推理。','L08 L10 L11 L12 L15'),
  ('训练与适配','先核对一次前向、反向和参数更新。再按需要检查指令微调、低秩适配与量化底座，分别记录监督数据、可训练参数和独立评测。','N02 N03 N04 N05 N08 N09 N10')]),
 ('按任务选读','视觉和语音要靠独立的输入样本与标注检验。先确定目标是识别、定位还是生成，再决定哪些组件值得精读。',[
  ('视觉与文字','分别核对图像预处理、检测坐标、文字识别和结构化结果。读出仪表数字后还要检查单位与设备身份。','X01 X03'),
  ('语音与动作','逐段追踪音频、转写、意图和动作。噪声处理、唤醒和声音活动检测各有自己的参考样本。','X02 X11 D02'),
  ('声音与图像生成','核对生成过程、结束条件与输出质量。语音合成和图像生成分别设置参考任务。','X08 X12')])
]
def load(path):
    return json.loads((CONTENT / (path+'.json')).read_text('utf-8'))

tasks={t['number']: t for t in load('tasks')}
guides=load('guides')
practice=load('practice')
checks={c['id']: c for c in load('checks')}
repos={r['id']: r for r in load('repos')}
contexts=load('contexts')
skills=load('skills')
notes={p.stem:json.loads(p.read_text('utf-8')) for p in sorted((CONTENT/'notes').glob('*.json'))}
order=[n for _,_,nums in SECTIONS for n in nums.split()]
assert len(order)==32 and set(order)==set(tasks)==set(guides)==set(practice)
where={n:g for g,(_,_,nums) in enumerate(SECTIONS,1) for n in nums.split()}
bycheck=defaultdict(list)
for no,repo in repos.items():
    for piece in repo['links']:
        bycheck[piece['key']].append((no,piece))
assert set(bycheck)<=set(checks)
assert len(checks)==95 and len(repos)==71 and sum(map(len,bycheck.values()))==465

def e(s):
    return escape(str(s),quote=True)
def punct(s):
    s=s.strip()
    return s if not s or s[-1] in '。？！”）…！.!?' else s+'。'
def text(s):
    return e(punct(s))
def link(path,label,cls='',active=False):
    attr=(' class="'+e(cls)+'"' if cls else '')+(' aria-current="page"' if active else '')
    return f'<a href="{e(path)}"{attr}>{e(label)}</a>'
def a(path,title,cls='',active=False):
    return link('@/'+path,title,cls,active)
def task(n,short=False):
    return a('tasks/'+n+'.html', '练习 '+n+('' if short else '　'+tasks[n]['name']))
def check(k,short=False):
    return a('checks/'+k+'.html', k+('' if short else '　'+checks[k]['title']))
def repo(n,full=False):
    return a('repos/'+n+'.html',repos[n]['name'] if full else repos[n]['name'].split('/')[1])
def note(n):
    return a('notes/'+n+'.html',notes[n]['title'])
def links(elements,kind='links'):
    return '<div class="'+kind+'">' + ''.join(elements) + '</div>'
def eyebrow(s):
    return f'<p class="eyebrow">{e(s)}</p>'
def hero(k,title,lead,extra=''):
    return f'<div class="hero">{eyebrow(k)}<h1>{e(title)}</h1><p class="lead">{e(lead)}</p>{extra}</div>'
def dl(items):
    return '<dl>'+''.join(f'<div><dt>{e(k)}</dt><dd>{v}</dd></div>' for k,v in items if v)+'</dl>'
def details(label,inside,extra=''):
    return f'<details{extra}><summary>{e(label)}</summary><div class="expand">{inside}</div></details>'
def prompt(first,second=''):
    return '<div class="prompt"><b>'+e(first)+'</b>'+('<p>'+e(second)+'</p>' if second else '')+'</div>'
def group(label,lines,extra=''):
    return '<aside aria-label="章节目录"><h2>'+e(label)+'</h2><div class="group">'+''.join(lines)+'</div>'+extra+'</aside>'
def bullets(content,ol=False):
    tag='ol' if ol else 'ul'
    return '<'+tag+' class="steps">'+''.join('<li>'+v+'</li>' for v in content)+'</'+tag+'>'
def pager(entries):
    return '<nav class="pager" aria-label="连续阅读">'+''.join(entries)+'</nav>'
def card(k,body,url,label):
    return f'<div class="choice">{eyebrow(k)}<h3>{a(url,label)}</h3><p>{e(body)}</p></div>'
def pair(cards):
    return '<div class="pair">'+''.join(cards)+'</div>'
def section(key,label,title,body,filtering=False):
    return f'<section id="{key}"'+(' data-section' if filtering else '')+'>'+eyebrow(label)+f'<h2>{e(title)}</h2>{body}</section>'
def crumb(path,name,end):
    return '<div class="links">'+a(path,name)+'<span aria-hidden="true">/</span>'+e(end)+'</div>'
def layout(trail,side,article):
    return trail+'<div class="layout">'+side+'<article>'+article+'</article></div>'
def jump(items):
    return '<nav class="jump" aria-label="页内索引">'+''.join(f'<a href="#{e(k)}" data-jump="{e(k)}">{e(v)}</a>' for k,v in items)+'</nav>'
def search(label,example):
    return f'<div class="tools interactive"><label for="filter">{e(label)}</label><input type="search" id="filter" autocomplete="off" placeholder="{e(example)}"><button id="clear" hidden type="button">清空</button><span id="count" role="status"></span></div>'
def row(n,title,url,desc='',meta='',kw='',group_code=''):
    return f'<li data-entry="{e(kw)}" data-code="{e(n)}" data-group="{e(group_code)}"><a href="@/{e(url)}"><span class="num">{e(n)}</span>{e(title)}</a>'+('<p>'+e(desc)+'</p>' if desc else '')+('<p class="meta">'+meta+'</p>' if meta else '')+'</li>'
def listing(entries):
    return '<ul class="dir">'+''.join(entries)+'</ul>'
def page(path,title,active,body,wide=False):
    assert path not in PAGES
    depth=path.count('/')
    head=''.join(a(url,name,active=url==active) for url,name in NAV)
    wide_class=' class="lesson"' if wide else ''
    privacy = '''<meta http-equiv="Content-Security-Policy" content="form-action 'none'; connect-src 'none'; object-src 'none'; base-uri 'none'">''' if path=='record.html' else ''
    html=f'''<!doctype html>
<html lang="zh-CN" class="no-js"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
{privacy}
<title>{e(title)} · {SITE}</title>
<link rel="stylesheet" href="@/reader.css"><link rel="stylesheet" href="@/study.css">
<script defer src="@/study.js"></script>
</head><body id="top">
<a class="skip" href="#content">跳到正文</a>
<header><div class="wrap"><a class="brand" href="@/index.html"><b>AI Learning</b> / 纯 C 学 AI</a><span class="stamp">AGENT HARNESS　 /　 MCP　 /　 LLM</span></div>
<nav class="wrap nav" aria-label="站点栏目">{head}</nav></header>
<main id="content"{wide_class}>{body}</main>
<footer><div class="wrap" style="padding:0"><span>OsakaKasugaAyumu　/　{link(GITHUB,'GitHub 仓库')}　·　{link(HARNESS,'Harness 源码阅读指南')}　·　{a('about.html','版本与来源')}</span><a href="#top">回到页首 ↑</a></div></footer>
</body></html>
'''
    PAGES[path]=html.replace('href="@/','href="'+'../'*depth).replace('src="@/','src="'+'../'*depth)

def index():
    intro=hero('纯 C 学 AI　 /　 第一篇最终版','用 ds4 读懂 Agent',
        '工具参数已经收齐，为什么程序还不能写文件？先读四个 C 函数，再用原仓测试对照实际结果。第一篇从 Agent Harness 出发，沿着一个项目理解 AI 应用工程。',
        links([a('part-1-final/index.html','第一篇最终版 · 开始阅读 →','primary'),a('part-1-final/source.html#first','开篇 144 行'),a('part-1-final/source.html','源码目录'),a('part-1-final/lab.html','原仓验证')]))
    start=pair([card('01　/　先判断','读三条请求，在纸上写明什么时候可以查、什么时候需要问。','tasks/01.html','判断模型该做什么'),
      card('02　/　再跟踪','跟着一个调用号走到 C 回调，查清读数究竟属于哪次请求。','tasks/02.html','追踪一次工具回合'),
      card('05　/　查出假成功','让程序报告成功，却不创建工单。看你的测试能不能发现。','tasks/05.html','检验你的测试')])
    volume=section('part-1-final','第一篇　 /　 Agent Harness 与 AI 应用工程','只读一个项目，把一次行动查清楚',
        dl([('查实现',a('part-1-final/map.html','按业务查 60 个主题')+'　或从 '+a('part-1-final/source.html#F025','远程工具调用')+' 进入 33 份文件的源码指南。'),
            ('看实证',a('part-1-final/lab.html#api','成功写入与拒绝执行')+'　查原仓用例、双断点记录与验证边界。'),
            ('查缺口',a('part-1-final/skills.html','112 项能力')+'　与 '+a('part-1-final/verify.html','五项独立设计目标')+' 对照，分清局部实现和本人验收。')]))
    volume+=section('part-1','版本归档　 /　 保留原有书签','往期研究与扩展入口',
        details('查看双仓、九仓和原仓验证',
        links([a('part-1/index.html','旧双仓深读'),a('part-1/original.html','旧版原仓实测'),a('part-1/hax.html#first-read','hax 早期入口'),a('part-1/ds4.html#first-ds4','ds4 旧版入口'),a('part-1/gaps.html','双仓缺口'),a('part-1/index.html#guides','九仓与离线指南')]))+
        '<p class="hint">第二篇保留模型内部实现与推理算法的扩展位置。以下手册、练习和资料保留原有编号。</p>')
    body=intro+volume+section('start','历史练习　/　行动与证据','回看温度查询实例',start+
        '<p class="note">第一题只用纸笔。之后可以先练回归，再接真实模型。编号是查找位置，阅读顺序会根据前置条件调整。</p>')
    body+=section('paths','学习路线　/　四种用途','你想解决什么问题？',dl([(x[0],a(f'road.html#p{i}',x[1])+'<br>'+e(x[2])) for i,x in enumerate(ROUTES,1)]))
    body+=section('links','阅读与实践','卡住时，从这里继续',dl([
       ('查一个概念',a('notes.html','阅读学习笔记')+'　从丢失回执、检索证据到 KV 缓存，每篇解决一个具体问题。'),
       ('找验证依据',a('checks.html','按问题查 95 项验证方法')+'　先读条件和反例，再看论文、规范与固定版本源码。'),
       ('历史源码索引',a('repos.html','按用途查首批 71 个仓库')+'　对照同一职责下的不同做法。源码定位只供选读。'),
       ('对照工作要求',a('skills.html','查 15 类企业技能')+'　分清什么能通过小实验验证，什么还需要真实环境。'),
       ('保存一次练习',a('record.html','写一份学习记录')+'　可下载离线网页，或保存可编辑副本。')]))
    page('index.html','总览','index.html',body)

def task_index():
    parts=hero('学习入口　/　6 章 · 32 个练习','从一个具体问题开始','先选一个你想解决的问题。每张卡有一道自测、动手任务和验收方法。第一次阅读建议从练习 01 开始。',links([a('tasks/01.html','开始练习 →','primary'),a('cases.html','只读温度工具的十个例子'),a('notes/07-cost.html','怎样独立复测')]))
    parts+=search('找任务','试试“权限”、“KV”、MCP 或 07')+jump([('g'+str(i),x[0]) for i,x in enumerate(SECTIONS,1)])
    for i,(k,desc,nums) in enumerate(SECTIONS,1):
        lines=[]
        for n in nums.split():
            d=tasks[n]
            pre='、'.join(task(p,True) for p in d['req']) if d['req'] else '可单独起步'
            key=' '.join([d['name'],d['new'],d['depth'],d['question'],*d['criteria'],'练'+n,'练习'+n,'任务'+n,k,
                          practice[n]['term'],practice[n]['desc'],*dict.fromkeys(checks[c]['group'] for c in d['criteria']),
                          {3:'RAG 检索增强生成',5:'LLM 大语言模型',6:'LLM 性能优化'}.get(i,'')])
            lines.append(row(n,guides[n]['title'],f'tasks/{n}.html',d['name'],e(DEPTH[d['depth']])+'　·　'+('前置 ' if d['req'] else '')+pre,key))
        parts+=section('g'+str(i),f'第 {i} 章　/　{len(lines)} 张卡',k,'<p class="lead">'+e(desc)+'</p>'+listing(lines),True)
    page('tasks.html','任务卡','tasks.html',parts)

def exercise(d):
    n=d['number']
    g=guides[n]
    p=practice[n]
    i=where[n]
    chapter,_,nums=SECTIONS[i-1]
    prev=order[order.index(n)-1] if order.index(n)>0 else None
    nex=order[order.index(n)+1] if n!=order[-1] else None
    side=group(f'第 {i} 章　{chapter}',[a('tasks/'+key+'.html',key+'　'+tasks[key]['name'],active=n==key) for key in nums.split()],
        details('其他章节',''.join(a(f'tasks.html#g{j}',str(j)+'　'+v[0]) for j,v in enumerate(SECTIONS,1) if j!=i)) +
        '<div class="leaf">'+a('tasks.html','全部任务卡 →')+a('record.html?task='+n,'写本题记录 →')+'</div>')
    title=g['title']
    intro=eyebrow('练习 '+n+'　 /　 '+d['name'])+f'<h1>{e(title)}</h1><p class="lead">{e(g["scene"])}</p>'
    intro+='<p class="lead">'+e(p['why'])+'</p>'
    intro+=prompt('第一步',g['start'])
    q=f'<pre><code>{e(g["example"])}</code></pre>'
    q+='<div class="interactive" data-quiz="'+str(g['correct'])+'" data-reason="'+e(g['reason'])+'"><fieldset><legend>按上面的条件，你会怎么判断？</legend><div class="picks">'
    q+=''.join(f'<button type="button" aria-pressed="false">{e(answer)}</button>' for answer in g['choices'])
    q+='</div></fieldset><p class="result" aria-live="polite" hidden><b></b> <span></span></p></div>'
    q+='<div class="fallback">'+bullets(list(map(e,g['choices'])),True)+details('展开参考解释','<p>'+e(g['reason'])+'</p>')+'</div>'
    body=intro+q
    prepare='、'.join(task(p) for p in d['req']) or '可以单独开始。'
    body+='<h2>动手前</h2>'+dl([(p['term'],e(p['desc'])),('先会什么',prepare),('需要准备',text(d['env']))])
    body+='<h2>分三步试一试</h2>'+bullets([e(s) for s in p['steps']],True)
    if n=='01':
        body+='<h3>对照这三条简化消息</h3><pre><code>struct { const char *user, *text; } request = {\n    .user = "Lin", .text = "查 A 的温度"\n};\n\nstruct { int id; const char *device; } proposal = {\n    .id = 7, .device = "A"\n};\n\nstruct { int id; const char *device; int celsius; } reading = {\n    .id = 7, .device = "A", .celsius = 24\n};</code></pre>'
        body+='<p class="hint">这三条 C99 消息分别来自用户、模型和设备。把最后一条的编号改为 8，想一想还能不能把读数交给调用 7。</p>'
    body+='<h2>怎样知道做对了？</h2>'+dl([('要留下什么',text(d['deliver'])),('独立核对',text(d['check']))])
    body+=prompt('容易漏掉的一点',punct(d['trap']))
    body+='<p class="meta">'+e(d['depth']+' · '+DEPTH[d['depth']])+'　'+('本题的独立目标' if n in ('18','27') else '建议深度')+'　·　'+a('notes/07-cost.html','如何复测')+'</p>'
    body+=links([a('record.html?task='+n,'写本题记录 →','primary')]+([a('cases.html','回到十种温度请求')] if int(n)<=9 else []))
    related=[note(key) for key,item in notes.items() if n in item['tasks']]
    body+='<h2>继续读</h2><p>'+text(d['reason'])+'</p>'
    if related:body+=links(related)
    body+=details('查验证方法与原始资料（'+str(len(d['criteria']))+' 项）',bullets([check(c) for c in d['criteria']]))
    body+=details('复测时怎么换题，怎样记成本？',dl([('先撤掉提示','盖住本页的步骤与选项。写下第一份预期，并注明先前已经看见过的材料。'),
       ('换一个条件','换一份没有见过的输入，改变一个限制。隔一段时间再独立验证，记录首次偏差、修复和回归。'),
       ('只记新增投入',text(d['new'])+' 已有实现只计这次新读、新写或新调试的部分。记录本人有效时间，把等待和下载分开。')])+
       '<p class="hint">'+note('07-cost')+'</p>')
    if d['examples']:
        body+=details('这项能力用在哪些工作里？',dl([(contexts[k]['name'],e(contexts[k]['context'])) for k in d['examples']])+'<p class="hint">以上为工作场景概括。练习条件和自测由作者设计。'+a('skills.html','查看企业技能与边界')+'</p>')
    children=[task(k) for k in order if n in tasks[k]['req']]
    if children:body+=details('直接用到本题的后续任务',bullets(children))
    body+='<p class="hint">这里的示例用于练习，不计入个人成绩。独立验收需另换未见过的问题。</p>'
    body+=pager([a('tasks/'+prev+'.html','← '+prev+'　'+tasks[prev]['name']) if prev else a('tasks.html','← 任务目录'),
        a('tasks/'+nex+'.html',nex+'　'+tasks[nex]['name']+' →') if nex else a('road.html','回到四种学习用途 →')])
    page('tasks/'+n+'.html',title,'tasks.html',layout(crumb('tasks.html#g'+str(i),'任务卡 · '+chapter,'练习 '+n),side,body),True)

def notebook():
    body=hero('中文笔记　/　一次讲清一个问题','从一个反例读起','遇到不确定的结果时，先找出两个可能的原因，再想一个能把它们区分开的实验。',links([a('cases.html','十种温度请求 →','primary'),a('record.html','自己写一篇')]))
    body+=section('read','按问题选读','学习笔记',listing([row(f'{i:02}',v['title'],'notes/'+k+'.html',v['lead'],e(v['category'])) for i,(k,v) in enumerate(notes.items(),1)]))
    page('notes.html','学习笔记','notes.html',body)
    for i,(key,v) in enumerate(notes.items()):
        entries=list(notes)
        side=group('学习笔记',[a('notes/'+k+'.html',t['title'],active=k==key) for k,t in notes.items()])
        article=hero(v['category']+'　/　学习笔记',v['title'],v['lead'])
        for sectionTitle,*paragraphs in v['sections']:
            article+='<div class="notebody"><h2>'+e(sectionTitle)+'</h2>'+''.join('<p>'+e(p)+'</p>' for p in paragraphs)+'</div>'
        article+=prompt('给自己留一个问题',v['ask'])
        article+='<h2>换个条件试一试</h2>'+bullets([task(n) for n in v['tasks']])
        article+=details('查阅依据与反例',bullets([check(c) for c in v['checks']]))
        article+=links([a('record.html','写一份笔记 →')])
        article+=pager([a('notes/'+entries[i-1]+'.html','← '+notes[entries[i-1]]['title']) if i else a('notes.html','← 全部笔记'),
                       a('notes/'+entries[i+1]+'.html',notes[entries[i+1]]['title']+' →') if i+1<len(notes) else a('tasks.html','回到练习 →')])
        page('notes/'+key+'.html',v['title'],'notes.html',layout(crumb('notes.html','笔记',v['category']),side,article),True)

def cases_page():
    cases=load('cases')
    intro=hero('练习 01　/　公开练习','一句“现在几度”，十种不同结果','你来当程序的执行者。先判断模型应该提议什么，再看下方给出的提议是否真的可以执行。想好后，展开每一题核对。',links([task('01'),task('02'),task('05')]))
    intro+='<h2>先定好规则</h2>'+dl([('设备与权限','只有 A 和 B。没有默认设备。模型知道设备列表，执行端另知当前账户只能读 A。'),
      ('工具与单位','<code>read_temperature</code> 只读。单位是摄氏度，询问单位不需要取数。每题独立，最多读取一次，超时后不重发。'),
      ('什么才算读到','需要本次请求的有效样本。A 的新样本固定为 24 °C。其他请求恰好读出同样的数，也不能借用。')])
    intro+='<p class="note">这些是构造的输入和预期行为，供纸上推演。先比较 01、02、03，之后再看越权、迟到与重复回包。</p>'
    for x in cases:
        n=x['id'][1:]
        intro+='<h2 id="e'+n+'">'+e(n+'　'+x['request'])+'</h2><p>给出的模型提议是 <strong>'+e(x['proposal'])+'</strong>。</p>'
        intro+='<p class="meta">外部观察　'+e(x['external'])+'</p>'
        intro+=details('对照模型、程序和最终结果',dl([('理想的模型选择',e(x['allowed'])),('程序的判断',e(x['gate'])+'，实际读取应为 '+str(x['calls'])+' 次。'),('对外怎么说',text(x['answer'])),('结束时',e(x['stop']))]))
    intro+=pager([a('tasks/01.html','← 回到练习 01'),a('tasks/02.html','跟踪一次工具回合 →')])
    side=group('十种请求',[link('#e'+x['id'][1:],x['id'][1:]+'　'+x['issue']) for x in cases])
    page('cases.html','温度查询的十种结果','tasks.html',layout(crumb('tasks.html','任务卡','公开练习'),side,intro),True)

def route_page():
    body=hero('四种学习用途　/　同一份代码可以有多种读法','一条请求，四种读法','先交付能验证结果的应用，再把它连接到设备，深入模型，或扩展到语音和视觉。每类都区分练习、源码线索和仍需实际验证的部分。')
    body+=jump([('p'+str(i),r[0]) for i,r in enumerate(ROUTES,1)])
    body+='<p class="note">按想解决的问题选用途，按前置条件选练习，按技术组找源码。每个仓库只计入一个主要用途，也可以在另一处选读。数量与先后不代表分值。</p>'
    for i,(k,q,short,desc,goal,nums,reuse) in enumerate(ROUTES,1):
        count=sum(r['purpose']==i for r in repos.values())
        focus,why,topics=PURPOSES[i-1]
        grouped=defaultdict(list)
        for n,x in repos.items():
            if x['purpose']==i:grouped[x['group']+'　'+x['groupName']].append(n)
        body+=section(f'p{i}',f'0{i}　/　{k}　·　{focus}',q, '<p class="lead">'+e(desc)+'</p>'+dl([
           ('为什么放在一起',e(why)),
           ('希望做到',e(goal)),('相关练习',links([task(n) for n in nums.split()],'tagrow')),
           ('源码阅读',a('repos.html#p'+str(i),f'查看主要归入这里的 {count} 个项目 →')),
           ('也可以跨组读',links([repo(n) for n in reuse.split()],'tagrow'))])+
           details('逐项查技术能力与验证方法',dl([(name,e(t)+links([check(key) for key in keys.split()],'tagrow')) for name,t,keys in topics]))+
           details(f'展开 {len(grouped)} 个技术组与 {count} 个项目',dl([(name,links([repo(n,True) for n in members],'tagrow')) for name,members in grouped.items()])))
    body+=section('reuse','交叉阅读','为什么要跨组查源码？','<p>同一个学习问题，可能藏在另一类工程里。要找工具调用后的评测，读设备项目的测试程序。要看检索材料怎样进入下一次模型调用，读推理服务的请求循环。</p>'+
        dl([('评测与 MCP',repo('08')+'　分开追踪协议处理、评测程序与真实工具回调。'),('检索与恢复',repo('36')+'　从搜索片段追到模型输入，另查中断后怎样处理未完成任务。'),('推理与训练',repo('32')+'　将训练入口与推理入口分开，追查低秩参数、监督位置与梯度。')])+
        details('这次静态审查能说明什么？','<p>取工具与智能体、MCP、检索、评测与服务共 49 项检查。只看主要归入应用的 11 仓，能定位到 12 项直接 C 机制。加看 openvelaAgent 与 janas 后有 26 项。全部 71 仓能找到 27 项。只统计同一项是否出现过直接实现线索，不按出现次数评分。</p><p>以上为固定版本选读。要判断是否履行承诺，还需核对真实构建、实际调用和独立结果。</p>'))
    body+=section('shared','每次都问','你怎么知道做对了？',dl([('开始前','锁定输入、版本、权限、预期结果和一个能推翻结论的反例。'),('执行中','分开记录模型的选择、程序的动作、外部的结果。保留数据来源与运行条件。'),('结束后','排查失败、成本和资源回收，再换一个条件独立重做。'+a('record.html','填写学习记录 →'))])+
         '<p class="hint">四种用途都要关注数据、评测、权限、可靠性和交付。实际工作中还要查语言、框架和上线经验。'+a('skills.html#metrics','对照真实岗位的五类问题 →')+'</p>')
    page('road.html','四种学习用途','road.html',body)

def reading_list(items):
    out=''
    for v in items:
        title=link(v['url'],v['title']+' ↗')
        scope=v.get('scope','')
        if v.get('limit'):scope=punct(scope)+v['limit']
        out+='<li>'+title+'<p class="meta">'+e(v.get('where') or v.get('loc',''))+'</p><p>'+text(scope)+'</p></li>'
    return '<ul class="dir readings">'+out+'</ul>'

def skill_pages():
    intro=hero('企业技能　/　从职责反查练习','做完练习，离真实交付还有多远？','同一项能力，在小程序里可以验证核心机制，交给真实用户还要考虑权限、数据、运维与复测。按工作问题查找对应的练法。')
    intro+=section('sample','工作样本　/　理解统计边界','怎样用这份清单？','<p>这些主题来自 2026 年 12 月 28 日留存的北京和上海 72 份公开招聘记录，两个年限组各 36 份。保留经归纳的工作问题与验证建议。样本无法代表整体市场或当前在招状态。</p>'+
      details('先看两个年限组里的差别',dl([('1–3 年','24 份涉及评测与回归，21 份涉及编排与工具，17 份同时涉及工具与检索，1 份涉及设备与端侧。'),('3–5 年','21 份涉及评测与回归，25 份涉及编排与工具，18 份同时涉及工具与检索，5 份涉及设备与端侧。'),('语言和协议','39 份明确要求 Python，3 份在任职条件中明列 MCP。各标签可重合，具体使用与经验要求要单独核实。')]))+
      '<p class="note">这里用纯 C 学习机制。企业框架、线上实绩、语言年限和行业经验仍要分别取得证据。以下练习由作者设计。</p>')
    intro+=section('metrics','一次交付　/　五个问题','“效果很好”要怎样说明？',dl([
        ('任务完成了吗','根据独立业务结果核对，分开已完成、失败、未判定与未执行。'),
        ('工具选对了吗','检查该调用、应追问、禁止执行、参数和顺序。按任务和按单次调用分别计。'),
        ('回答有依据吗','把可核对的陈述拆开。区分有支持、相互矛盾与证据不足。'),
        ('等了多长时间','分别记录首响应、总耗时、超时与错误。更快地失败不会改善任务质量。'),
        ('花了多少成本','归集同一业务下的调用和重试。没有可信的单价时只报用量。')]))
    intro+=section('topics','十五个主题','按工作问题选读',listing([row(f'{i:02}',x['title'],f'skills/{i:02}.html',punct(x['small'])) for i,x in enumerate(skills,1)]))
    page('skills.html','企业技能','skills.html',intro)
    for i,x in enumerate(skills,1):
        side=group('企业技能',[a(f'skills/{j:02}.html',f'{j:02}　'+v['name'],active=i==j) for j,v in enumerate(skills,1)])
        article=hero(f'企业技能　/　{i:02}',x['title'],punct(x['gap']))+prompt('先做一次小对照',punct(x['small']))
        article+='<h2>还需要单独证明的部分</h2><p>'+text(x['left'])+'</p><h2>对照验证方法</h2>'+bullets([check(k) for k in x['criteria']])
        ts=[task(n) for n,t in tasks.items() if set(t['criteria']).intersection(x['criteria'])]
        if ts:article+=details('相关任务卡',bullets(ts))
        if x['refs']:article+=details('查原始资料',reading_list(x['refs']))
        article+=pager([a('skills.html#topics','← 全部主题'),a(f'skills/{i+1:02}.html',skills[i]['title']+' →') if i<len(skills) else a('road.html','四种用途 →')])
        page(f'skills/{i:02}.html',x['title'],'skills.html',layout(crumb('skills.html','企业技能',x['name']),side,article),True)

KINDS={'直':'C 机制','片':'局部线索','测':'测试源码','外':'外部组件'}
def check_pages():
    groups=defaultdict(list)
    for k,x in checks.items():groups[x['group']].append(k)
    intro=hero('验证方法　/　9 个专题','如何判断一次实现做对了？','每一项都从适用条件开始，给出可对照的证据、观察量、反例与原始资料。选与你要验证的任务有关的部分即可。')
    intro+=search('找验证方法','比如“输入契约”、“R07”或“缓存”')
    intro+=jump([(ks[0][0],f'{ks[0][0]} · {name}') for name,ks in groups.items()])
    for name,ks in groups.items():
        prefix=ks[0][0]
        intro+=section(prefix,f'{prefix}　/　{len(ks)} 项',name,listing([
            row(k,checks[k]['title'],'checks/'+k+'.html',punct(checks[k]['when']),kw=name+' '+checks[k]['trigger']+' '+checks[k]['measure']) for k in ks]),True)
    page('checks.html','验证方法','checks.html',intro)
    for key,x in checks.items():
        name=x['group']
        ks=groups[name]
        ix=ks.index(key)
        side=group(name,[a(f'checks/{k}.html',k+'　'+checks[k]['title'],active=k==key) for k in ks],'<div class="leaf">'+a('checks.html','全部验证方法 →')+'</div>')
        qs=[task(n) for n,t in tasks.items() if key in t['criteria']]
        body=hero(key+'　/　'+name,x['title'],'适用条件　'+punct(x['when']))
        body+=prompt('先做一个小对照',punct(x.get('try',x['deliver'])))
        body+='<h2>怎么检查</h2>'+dl([('独立对照',text(x['oracle'])),('观察什么',text(x['measure'])),('什么会失败',text(x['failure'])),('何时保留未知',text(x['unknown']))])
        if x.get('reuse'):body+='<p class="note">复用现有材料　'+text(x['reuse'])+'</p>'
        if qs:body+='<h2>可以接着练</h2>'+bullets(qs)
        else:body+='<h2>专项练习</h2><p>'+text(x['deliver'])+'</p>'
        refs=x['refs']
        base=[r for r in refs if r['kind']!='EV04']
        impl=[r for r in refs if r['kind']=='EV04']
        body+='<h2>依据与实现</h2>'
        body+=details(f'研究、文档与测量方法（{len(base)}）',reading_list(base))
        if impl:body+=details(f'参考工程与测试（{len(impl)}）',reading_list(impl))
        src=[]
        for n,v in bycheck[key]:
            src.append('<li>'+repo(n,True)+'　<span class="flag">'+KINDS[v['kind']]+'</span><p>'+text(v['clue'])+'</p>'+link(v['url'],'查看固定版本位置 ↗','quiet')+'</li>')
        if src:body+=details(f'候选中的源码线索（{len(src)}）','<ul class="dir">'+''.join(src)+'</ul>')
        else:body+='<p class="note">本次未在候选中定位到足够的关联证据。可以先按上述方法构造独立对照，不能据此推断实现不存在。</p>'
        body+='<p class="hint">阅读到实现或测试代码，只能说明找到了相关位置。是否有效，需要实际运行和独立核验。</p>'
        body+=pager([a('checks.html#'+key[0],'← 返回专题'), a('checks/'+ks[ix+1]+'.html',checks[ks[ix+1]]['title']+' →') if ix+1<len(ks) else a('checks.html','查其他专题 →')])
        page('checks/'+key+'.html',x['title'],'checks.html',layout(crumb('checks.html#'+key[0],name,key),side,body),True)

def source_pages():
    intro=hero('源码索引　/　首批固定版本选读','先问要找什么，再打开源码','这里保留首批 71 个项目的历史检索入口。第一篇指南单列，按实际文件依赖排序，提供选段范围和阅读量。',links([a('part-1/index.html#guides','查看第一篇九份指南 →')]))
    intro+='<p class="note">本页保留固定提交的静态线索。项目顺序不表示推荐强度。编译路径、运行结果、许可与个人掌握仍需分开核对。</p>'
    intro+=search('找源码','比如“janas”、“重试”或“G01”')
    intro+=jump([('p'+str(i),r[0]) for i,r in enumerate(ROUTES,1)])
    for i,r in enumerate(ROUTES,1):
        items=[(n,x) for n,x in repos.items() if x['purpose']==i]
        intro+=section('p'+str(i),f'0{i}　/　{len(items)} 个仓库',r[0],listing([
             row(n,x['name'],'repos/'+n+'.html',x['role'],e(x['group']+'　'+x['groupName']),
                 ' '.join([x['mechanism'],x['risk'],r[0],*dict.fromkeys(p['key']+' '+checks[p['key']]['title']+' '+p['clue'] for p in x['links'])]),
                 x['group']) for n,x in items]),True)
    page('repos.html','源码索引','repos.html',intro)
    for n,x in repos.items():
        peers=[k for k,v in repos.items() if v['group']==x['group']]
        groupTitle=x['group']+'　'+x['groupName']
        side=group(groupTitle,[a('repos/'+k+'.html',k+'　'+repos[k]['name'].split('/')[1],active=n==k) for k in peers],'<div class="leaf">'+a('repos.html#p'+str(x['purpose']),'同用途项目 →')+'</div>')
        url='https://github.com/'+x['name']+'/tree/'+x['sha']
        title=x['name'].split('/')[1]
        article=hero(f'仓 {n}　/　'+x['name'],title,x['role'],links([link(url,'查看固定提交 '+x['sha'][:10]+' ↗'),a('road.html#p'+str(x['purpose']),ROUTES[x['purpose']-1][0])]))
        article+='<h2>先读哪一段</h2><p>'+text(x['mechanism'])+'</p>'+prompt('带着这个反例去读',punct(x['risk']))+'<p class="hint">额外准备　'+e(x['cost'])+'</p>'
        if x['links']:
            article+='<h2>按问题追到代码</h2><p class="hint">点击技术名称可查验证方法。以下标签描述已读到的材料，不代表工程验收结果。</p>'
            for z in x['links']:
                k=z['key']
                article+=details(KINDS[z['kind']]+'　/　'+checks[k]['title'],'<p>'+text(z['clue'])+'</p>'+links([link(z['url'],'固定版本源码 ↗'),check(k)]))
        else:
            article+='<p class="note">已有降噪与语音活动检测路径。现有检查项目没有单列音频增强质量，仍需按该任务另设参考。</p>'
        article+=pager([a('repos.html#p'+str(x['purpose']),'← 返回源码索引'),a('checks.html','按验证方法查找 →')])
        page('repos/'+n+'.html',x['name'],'repos.html',layout(crumb('repos.html','源码索引',x['groupName']),side,article),True)

def record_page():
    fields=[
        ('before','动手前的预期','什么算成功？哪些结果不允许发生？'),
        ('work','这次做了什么','写清输入、环境、版本和自己的改动。'),
        ('seen','实际观察','记录程序行为、独立结果、首个差异和复现条件。'),
        ('evidence','反例和证据','试过的错误条件、回归结果、来源或作品位置。缺少什么也写下来。'),
        ('help','得到的帮助','记下最强提示、对应步骤和已经看过的材料。'),
        ('cost','新增投入','前置知识、阅读范围、新概念、环境、排错、本人有效时间。等待时间另列。'),
        ('review','独立复测','换题后哪些部分能独立完成？延迟复测是否仍成立？'),
        ('conclusion','结论与下一步','写清已证、未证和下一次只想改变的条件。')]
    body=hero('个人学习记录　/　只在本页编辑','写下这次能证明的事','先记下预期，再记录结果。只填这次有依据的部分。导出网页用来阅读，保存可编辑文件供下次继续。')
    body+='<p class="note">内容不会上传，也不会自动保存在浏览器中。离开前请下载。请勿粘贴密钥、个人身份信息或未公开的业务数据。</p>'
    body+='<noscript><p>本页需要 JavaScript 才能导出。也可以直接复制以下问题到本地作答。</p></noscript>'
    body+='<form class="records" id="journal" method="dialog" autocomplete="off">'
    body+='<div class="links interactive"><button type="button" id="choose">继续编辑本地记录</button><input id="load" type="file" accept=".json,application/json" hidden>'+note('07-cost')+'</div>'
    body+='<label class="formlabel" for="task">对应练习</label><select name="task" id="task" data-note="练习"><option value="">自由笔记</option>'
    body+=''.join(f'<option value="{k}">练习 {k}　{e(v["name"])}</option>' for k,v in tasks.items())+'</select>　<a class="quiet" id="go-task" href="tasks.html" hidden>查看任务卡</a>'
    body+='<label class="formlabel" for="date">记录日期</label><input type="date" id="date" name="date" data-note="日期">'
    body+='<label class="formlabel" for="title">这份记录要回答什么问题？</label><input type="text" id="title" name="title" data-note="标题" placeholder="例如，为什么超时后不能直接重试？">'
    for k,l,hint in fields:
        body+=f'<label class="formlabel" for="{k}">{e(l)}</label><textarea id="{k}" rows="3" name="{k}" data-note="{e(l)}" placeholder="{e(hint)}"></textarea>'
    css='\n'.join((THEME/f).read_text('utf-8') for f in ('reader.css','study.css'))
    body+='''<div class="actions interactive"><button class="primary" id="save-html" type="button">导出阅读版 HTML</button>
    <button id="save-json" type="button">保存可编辑 JSON</button><button id="show" type="button" aria-expanded="false" aria-controls="preview">预览排版</button></div>
    <p class="hint" id="status" role="status"></p><iframe id="preview" title="阅读版预览" sandbox="" style="width:100%;height:34rem;border:1px solid var(--line)" hidden></iframe></form>'''
    body+='<template id="paper-style"><style>'+css+'</style></template>'
    page('record.html','学习记录','record.html',body)
def about():
    body=hero('版本与来源　/　阅读说明','如何使用这份手册','课堂上可以照着例子走一遍。等到独立复测，再换一份没有见过的输入，保存版本、操作和真实结果。')
    body+=section('source','资料范围','哪些内容经过核对？',dl([
      ('第一篇',a('part-1-final/index.html','第一篇最终版 · ds4')+' 独立呈现 AI 应用工程的源码、验证与能力边界。'+a('part-1/index.html','历史入口')+' 保留其他研究版本、项目分组与练习编号。'),
      ('练习与笔记','首版以 2026 年 12 月 29 日整理的 32 张学习任务卡为基础。案例、选项、交付物和练习顺序属于教学设计，示例数据没有充当真实运行结果。'),
      ('研究依据',a('checks.html','95 项验证方法')+' 分别列出研究、标准或工程资料。不同版本的协议不能拼接成同一项强制要求。'),
      ('源码选读',a('repos.html','71 个候选仓库')+' 采用 2026 年 12 月 28 日名册中的固定提交。部分实现同源。源码与测试只提供阅读线索，使用前需核对上游许可、依赖与实测条件。'),
      ('工作场景',a('skills.html','15 个企业技能主题')+' 按保存的公开职位信息归纳。原始岗位记录与个人求职材料不在公开站内。'),
      ('排版',link(HARNESS,'Harness 源码阅读指南 ↗')+'　沿用同一份 reader.css 和系统字体回退链。字体取决于本机安装情况。'),
      ('本地记录',a('record.html','学习记录')+' 可导出独立网页或 JSON。站点没有个人账户、数据提交接口或外部统计脚本。')]))
    body+=section('how','深度与结果','深度描述你独立完成的动作',dl([('P1 · 解释','说明输入、动作和预期结果。'),('P2 · 复现','独自复现一次过程，能在调试器里找到关键变化。'),('P3 · 修改','改变一个条件，用对照和回归验证影响。'),('P4 · 独立实现','从接口与验收边界出发写出核心，换一组条件再验。'),('P5 · 独立设计','拿到新业务约束后，独立选择架构、说明取舍并交付。')]))
    page('about.html','版本与来源','index.html',body)

def build():
    index()
    task_index()
    for d in tasks.values():exercise(d)
    notebook()
    cases_page()
    route_page()
    skill_pages()
    check_pages()
    source_pages()
    record_page()
    about()
    additional = volume_pages()
    assert not set(PAGES).intersection(additional)
    PAGES.update(additional)
    from final_book import pages as final_pages
    first = final_pages()
    assert not set(PAGES).intersection(first)
    PAGES.update(first)
    import ds4_notes
    PAGES[ds4_notes.BOOK] = ds4_notes.page()
    OUT.mkdir(exist_ok=True)
    for rel,html in PAGES.items():
        destination=OUT/rel
        destination.parent.mkdir(parents=True,exist_ok=True)
        destination.write_text(html,encoding='utf-8',newline='\n')
    for file in ('reader.css','study.css','study.js'):
        shutil.copyfile(THEME/file,OUT/file)
    (OUT/'.nojekyll').write_bytes(b'')
    print(f'{len(PAGES)} pages | {len(tasks)} tasks | {len(notes)} notes | {len(checks)} checks | {len(repos)} historical repos | 9 archived guides | ds4 reader')
if __name__=='__main__':
    build()
