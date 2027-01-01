"""Display a focused reading of two fixed versions while preserving the old catalogue."""
from pathlib import Path
from html import escape
from collections import Counter
from decimal import Decimal, ROUND_HALF_UP
import json

root = Path(__file__).resolve().parents[1]
data = json.loads((root / 'content/dual.json').read_text(encoding='utf8'))
books, gaps = data['books'], data['findings']
census = json.loads((root / 'content/dual-lines.json').read_text(encoding='utf8'))['repositories']
topics = {g['id']:g for book in books.values() for g in book['groups']}
levels = ('起步','深读','对照')
titles = {'03':'把模型提议变成一次可核对的行动','34':'追踪工具执行、观察提交与并发服务'}
intro = {
 '03':'工具明明已被禁用，模型为什么还能看到一条结果？先找出拒绝是在哪里产生的，再追到会话恢复时哪些记录会消失。',
 '34':'工具已经执行，返回值却放不进上下文。程序会再次执行工具、压缩历史，还是写入一条错误说明？沿着这次分叉，再看服务端怎样处理取消与续接。'}
roles = {'03':'01　/　运行时与行动循环','34':'02　/　原生 Agent 与模型服务'}
find = {'H':'hax','D':'ds4'}
def e(x):
    return escape(str(x), quote=True)
def href(path,text,cls=''):
    return f'<a href="{e(path)}" class="{e(cls)}">{e(text)}</a>'
def fmt(n):
    return f'{n:,}'
def percent(n,total):
    return f"{(Decimal(n)*100/total).quantize(Decimal('0.01'),rounding=ROUND_HALF_UP)}%"
def links(items):
    return '<div class="links">' + ''.join(items) + '</div>'
def sec(ident,title,body):
    return f'<section id="{ident}"><h2>{e(title)}</h2>{body}</section>'
def chip(label):
    return f'<span class="dc-id">{e(label)}</span>'
def jump(g):
    return href(find[g[0]]+'.html#feature-'+g, g+' '+topics[g]['title'])
def caps_href(ids,caps):
    return '　'.join(href('gaps.html#gap-'+k, k+' '+caps[k]['title']) for k in ids)
def tags(items):
    return '<dl>'+''.join('<div><dt>'+e(k)+'</dt><dd>'+v+'</dd></div>' for k,v in items if v)+'</dl>'
def tier(b,step):
    return sum(g['net'] for g in b['groups'] if g['stage']==step)
def fileshare(b):
    return [x for x in data['shares'] if x['项目']==b['slug']]
def gate(i,head):
    b=books[i]
    return head('<b>'+b['slug']+'</b>　'+titles[i], '第一篇　/　'+roles[i]+'　·　8.3C 深度研究版',
                intro[i], '<div class="dc-kpis">'+''.join(
                    f'<div><b>{v}</b>{e(label)}</div>' for v,label in [
                    (len(b['groups']),'功能组'),(fmt(b['net']),'选读有效行'),(percent(b['net'],b['own']),'占自有 C 实现'),(percent(b['net'],b['scope']),'占第一篇扩充')])+'</div>'
                +links([href('#first-read' if i=='03' else '#first-ds4','先看 100 行' if i=='03' else '先看 113 行','primary'),
                        href(b['slug']+'-original.html','运行原仓测试'),href('#features','按功能读'),href('#deep','按源码依赖读'),href('#ledger','核算占比'),href('gaps.html','两仓技术缺口')]))
def breakdown(b,table):
    body='<p>页首主比例以归入自有产品文件的 C 函数实现为分母。文件内的条件测试仍计入分母。首读和原主读已经包含在选读里，不能再加一次。文件数只计含选中实现的文件。</p>'
    body+=table(['分母','选中行','基数','比例'],[[e(t['口径']),fmt(t['选中']),fmt(t['总行']),e(t['占比'])]for t in fileshare(b)])
    body+='<p class="hint">净行对净行，物理行对物理行。详细边界见 '+href('index.html#measure','统计口径')+'。同一文件同一行只分给一个主功能，能力标签可以多选。</p>'
    idx=next(z for z in books if books[z]['slug']==b['slug'])
    inventory=census[idx]['files']
    lines={c[0]:c[3] for c in inventory}
    rows=[[n,'<code>'+href('#chosen-'+n,f)+'</code>',t,
           fmt(s)+' / '+fmt(lines[f])+'<br><b>'+percent(s,lines[f])+'</b>',e(k)] for n,f,s,t,k in b['byFile']]
    body+='<details class="dc-support"><summary>逐文件核对行数与功能</summary><p class="hint">点路径，在深读目录中打开该文件。比例以该文件的自有 C 实现为分母。</p>'+table(['目录号','含选段的文件','函数','选段 / 文件','功能编号'],rows)+'</details>'
    classes=list(dict.fromkeys(x[1] for x in inventory))
    body+='<details class="dc-support"><summary>复算全仓分母 · '+str(len(inventory))+' 份文件</summary>'
    body+='<p class="hint">以下按固定提交的真实路径列出。自有产品包含工具、评测程序、基准程序和文件内的测试分支。单列的测试与对照目录、第三方、其他语言及专用后端头文件不进入自有产品函数数值。空白表示不纳入这类净行统计。</p>'
    for cat in classes:
        subset=[x for x in inventory if x[1]==cat]
        col=3 if cat=='自有产品' else 4 if cat=='测试比照' else None
        body+='<details><summary>'+e(cat)+' · '+str(len(subset))+' 份，物理行 '+fmt(sum(a[2]for a in subset))
        if col:
            body+='，函数净行 '+fmt(sum(a[col]for a in subset))
        body+='</summary>'+table(['路径','物理行','函数净行'],[['<code>'+e(v[0])+'</code>',fmt(v[2]),fmt(v[col]) if col else '']for v in subset])+'</details>'
    body+='</details>'
    body+='<p class="hint">保留原主读与衔接 '+fmt(b['old'])+' 行，按同一地址比对多读 '+fmt(b['net']-b['old'])+' 行。选中 '+fmt(b['defs'])+' 个函数、'+fmt(b['segments'])+' 个区段。原预处理条件可见 '+fmt(b['net']-b['branches'])+' 行，其他条件 '+str(b['branches'])+' 行。另有 '+str(b['external'])+' 个目录内前置函数只需先认接口，按需点回。</p>'
    if b['slug']=='ds4':
        body+='<p>所选实现包括两个头文件。<code>run_agent</code> 仅取 14161–14187 行，链接保留完整函数作为对照。<code>ds4.c</code> 只取应用与引擎交界，训练和推理内核后置。</p>'
    return sec('ledger','本次到底要读多少',body)
def features(i,book,caps):
    b=books[i]
    def loc(k):
        f=book['fn'][k]
        return href('#study-'+k,f['n'],'dc-fn')
    text='<p>按问题找功能，按依赖读文件。建议先看起步的五组，再回查异常和恢复，最后对照另一种做法。H / D 编号在本节指本轮功能组，历史定位请用原书签。每组按顺序列出几个关键函数，点「筛选这组」可查全部选中实现。</p>'
    text+='<p class="hint">功能星级只说明该问题在本次深读中的作用。五星直接决定本轮行为、结果或恢复，四星解释关键支撑和对照。下方源码筛选仍沿用原先一至五星的区段标注。两套星级不相加。</p>'
    text+=links([href('#deep','全部 '+fmt(b['net'])+' 行'),href('#ledger','逐文件计量'),href('gaps.html#coverage','回查未解决的问题')])
    for j,stage in enumerate(levels,1):
        groups=[g for g in b['groups'] if g['stage']==stage]
        text+=f'<div class="dc-tier"><b>0{j}　{stage}</b><span>{len(groups)} 组　·　{fmt(tier(b,stage))} 行</span></div>'
        for g in groups:
            k=g['id']
            text+=('<details class="dc-topic" id="feature-'+k+'"><summary>'+chip(k)+'<span>'+e(g['title'])+
                   '<small>'+e(g['ask'])+'</small></span><span class="dc-num">'+fmt(g['net'])+' 行<small aria-label="功能重要性 '+str(g['rank'])+' 星">'+'★'*g['rank']+'</small></span></summary>')
            text+='<div class="dc-in"><p>'+e(g['flow'])+'</p>'
            text+=links([href('#read-'+k,'筛选这组 · '+str(len(g['keys']))+' 个函数','primary'),href(b['slug']+'-original.html#case-'+k,'原测试与断点'),href('#features','回到功能清单')])
            text+=tags([('关键函数',' → '.join(loc(x) for x in g['anchors'])),
                        ('前置问题','　'.join(href('#feature-'+x,x+' '+topics[x]['title'])for x in g['prev'])or '先认数据结构和生命周期，可直接从这里开始。'),
                        ('状态与资源',e(g['owner'])),('易误判之处',e(g['risk'])),
                        ('独立验收',e(g['test'])),('边界',e(g['omit'])),
                        ('能力与依据',caps_href(g['caps'],caps)),
                        ('相关边界',caps_href(g['extra'],caps)),
                        ('联验入口','　'.join(href('engineering.html#case-'+t,'情形 '+t)for t in g['cases']))])
            text+=('<p class="hint">本组占全仓自有 C 实现 '+percent(g['net'],b['own'])+'。'
                    +'判断来自固定版本的源码阅读。上游实现、限定运行和个人掌握分别核实。</p></div></details>')
    return sec('features','选中的功能与阅读边界',text)
def ds4_first(book):
    text='<p>在一条工具请求上标出三个时刻。动作发生之后，才知道观察能否装进上下文。沿四个位置检查，遇到分支先记下外部事实，再判断模型接下来会看到什么。</p>'
    desc=['记录真正执行的次数。日志与工具返回分别观察。','分别找构造出错、容量不足、可容纳三个返回出口。','找出候选状态何时替换旧状态。失败时谁释放临时对象？','把三步放回同一轮。第一次装不下会尝试压缩，再次失败可改写为较短的错误说明，最后仍可能中止。']
    for idx,x in enumerate(data['excerpts']):
        url='https://github.com/'+book['repo']+'/blob/'+book['sha']+'/ds4_agent.c#L'+str(x['lo'])+'-L'+str(x['hi'])
        text+=('<div class="dc-slice">'+chip('0'+str(idx+1))+'<div><b>'+e(x['label'])+'</b><p>'+e(desc[idx])+'</p><small>'+
               href('#study-'+x['id'],x['name'],'dc-fn')+'　'+href(url,'L'+str(x['lo'])+'–'+str(x['hi'])+' ↗')+'　'+str(x['net'])+' 行</small></div></div>')
    text+='<p class="note">四段共 113 行，已经计入功能 D03 和 D05。准备一个与运行时分离的提交计数器，区分「未执行」与「已执行但观察丢失」。这里提供静态阅读和独立验收建议，未声称原生 Agent 已全程实测。</p>'
    return sec('first-ds4','工具已执行，结果却放不下',text)
def deep_meta(i):
    if i not in books:return None
    b=books[i]
    return dict(own=b['own'],lines=b['net'],files=b['files'],cuts=b['cut'],
        topics={g['id']:{k:g[k]for k in ('title','stage','keys','caps','net')} for g in b['groups']})
def deep_ui(i):
    b=books[i]
    return ('<label id="dwhere">功能组<select id="xdtopic"><option value="">全部选中功能</option>'+
        ''.join('<option value="'+g['id']+'">'+e(g['id']+'　'+g['title'])+'</option>'for g in b['groups'])+'</select></label>'
        '<label id="dstep">阅读层次<select id="xdstage"><option value="">全部层次</option>'+
        ''.join('<option>'+h+'</option>' for h in levels)+'</select></label>')
def page_intro(book):
    i=book['key']
    return ('<div class="dc-section"><div class="eyebrow">'+roles[i]+'</div><h3>'+
            href(book['slug']+'.html',book['slug']+'　'+titles[i]+' →')+'</h3><p>'+intro[i]+'</p>'
            '<p class="dc-amount"><b>'+fmt(book['net'])+'</b> / '+fmt(book['own'])+' 自有 C 净行　·　'+percent(book['net'],book['own'])+'</p>'+
            '<div class="dc-bar" role="img" aria-label="选中占自有 C 实现 '+percent(book['net'],book['own'])+'"><span style="width:'+percent(book['net'],book['own'])+'"></span></div>'
            '<p class="hint">'+'　·　'.join(s+' '+fmt(tier(book,s))+' 行'for s in levels)+'</p>'+
            links([href(book['slug']+'.html#'+('first-read' if i=='03'else'first-ds4'),'首读 '+('100'if i=='03'else'113')+' 行'),href(book['slug']+'.html#features',str(len(book['groups']))+' 组功能'),href(book['slug']+'.html#deep','按依赖查源码')])+'</div>')
def main_intro(table):
    blocks=''.join(page_intro(dict(**b,key=i)) for i,b in books.items())
    body=sec('both','第一篇先读这两个项目',blocks+'<p>先用 hax 解释一轮行动。再看 ds4，分别研究原生 Agent 的工具执行和服务端对工具结果的处理。两条调用链独立核对。两个项目都是选段深读。首读只用来找到问题，已经包括在起步范围内。</p>')
    body+=sec('compare-paths','同一件事，两种实现',tags([
        ('模型提出动作',jump('H02')+'　↔　'+jump('D01')+'<br>对照事件流与模型专用语法，判断什么时刻具备完整参数。'),
        ('工具结果回填',jump('H04')+'　↔　'+jump('D03')+'<br>一边检查拒绝如何回填，一边检查已执行的观察能否提交。'),
        ('恢复与丢回执',jump('H07')+'　↔　'+jump('D06')+'<br>比较聊天条目与模型缓存可恢复到哪里，再向独立接收端核实动作。'),
        ('流式数据',jump('H08')+'　↔　'+jump('D14')+'<br>前者接收，后者发送。两端均有实现不能证明两仓直接互通。'),
        ('评测的边界',jump('H05')+'　↔　'+jump('D17')+'<br>固定提议与答案复判之间还缺一份独立业务终态。')]))
    tbl=[]
    for r in data['shares'][:5]:
        def value(x):return fmt(x['选中'])+' / '+fmt(x['总行'])+'<br><b>'+e(x['占比'])+'</b>'
        tbl.append([r['口径']]+[value(v) for v in data['shares'] if v['口径']==r['口径']])
    body+=sec('measure','选了多少，分母是什么',table(['口径','hax','ds4','合并'],tbl)+
        '<p>按自有产品文件归类的 C 函数净行合计 <b>180,536</b> 行，选中 <b>21,925</b> 行，占 <b>12.14%</b>。第一篇的 62,151 行是两仓原扩充范围。分母改变，含义也会变。</p>'
        '<p>有效行按固定版本逐函数统计，包含头文件实现。剔除空行、纯注释、预处理指令和第三方，单独的测试及对照文件另列。产品文件内的测试分支仍在分母中。不同条件分支按物理位置并集，同一仓的同一行只分给一个功能。类型、声明与宏仍要查阅。</p>'
        + links([href('original.html#numbers','核对条件测试与实际执行行'),href('hax-original.html','跑 hax 原仓测试'),href('ds4-original.html','跑 ds4 原仓测试')])+
        '<details><summary>看全仓物理行，包括其他语言、测试与构建文件</summary>'
        '<p>全仓物理行以文件原始行数为准，包含注释、空行、测试、随仓依赖和构建脚本。选中范围在此也改用对应源码区段的物理跨度。只比较相同口径。hax 为 477 份源文件与构建文件，ds4 为 411 份。文档、数据集、图片和仓库配置不计。</p>'
        '<p>文件后缀包括 .c、.h、.py、.sh、.m、.metal、.cu、.cuh、.cpp、.inc、.mk、.build，另计 Makefile 与 version.h.in。物理行比例不表示技术覆盖或学习工时。</p></details>'
        '<p class="hint">净行统计按静态分支并集。ds4 有 6 行在原对照配置外。比例保留两位小数，合并时先相加再相除。</p>')
    body+=sec('extension','学完以后，只按缺口扩展',
        '<p>先用一个陌生业务检验两仓读过的机制。留下独立作品、失败记录和换题结果，再决定哪些能力值得补。当前不安排第三个主读项目。</p>'+
        links([href('gaps.html','两仓技术缺口 →','primary'),href('gaps.html#goals','五项独立目标'),href('gaps.html#scenarios','18 种情形')]))
    return body

def gap_page(head,page,navlinks,table,caps,eng,refs):
    introtext=head('读完 hax 和 ds4，还缺什么？','第一篇　/　技术缺口与独立验收',
        '先确认能否亲自核实一笔动作，再决定要补哪项技术。只按这两个固定版本的选读内容判断，不按仓库功能数量推断个人掌握。',
        links([href('#coverage','查询 112 项能力','primary'),href('#goals','五项 P5 目标'),href('#scenarios','18 种联合情形'),href('original.html#joint','查原仓验证边界')]))
    nav=navlinks([('priorities','最值得留意的缺口'),('grounds','岗位与课程'),('goals','五项独立目标'),('coverage','逐项反查'),('scenarios','联合情形'),('extension','何时扩展')])
    out=sec('priorities','一条会话不能证明一次提交',tags([
        ('动作能否查实','hax 重读会话时可能清理没有结果的调用。ds4 的动作已经执行，模型仍可能只看到短错误。保留独立业务流水，区别未发送、未生效、已生效和暂时未知。'+href('#gap-S-04','查业务对账')),
        ('谁来判定成功','固定模型响应和离线答案重判都能辅助排错。应另存允许动作、禁止结果和真实终态，检查错误标签、重复提交和未判样本。'+href('#gap-G-02','查分层真值')),
        ('检索与知识','补文档版本、租户权限、向量与词项检索、重排、必需证据、引用及拒答。文件搜索与窗口压缩只借局部原理。'+href('#gap-R-08','查证据集齐')),
        ('协议与授权','模型服务不能直接顶替 MCP 客户端或工具服务端。两端分别验证协商与取消，再用异源实现核对。浏览器启动确认无法覆盖所有工具。'+href('#gap-M-06','查授权与互通')),
        ('交付与设备','另验可观测性、发布回退、配额、现场协作与真实硬件反馈。工具返回成功还需要读回真实物理状态。'+href('#gap-X-02','查独立反馈'))]))
    j=data['market']
    out+=sec('grounds','哪些需求仍值得优先关注',
        '<p>2026 年 12 月 28 日留存的京沪 72 个定向样本中，有 31 个智能体平台与应用岗位。下表按原页面年限分组，岗位正文可能另有年限要求。各主题可重叠。</p>'+
        table(['年限','岗位','检索知识','提及 RAG','评测回归','状态故障','明确 Python'],[[r[k] for k in ('年限','智能体','检索','出现RAG','评测','状态','Python明列')]for r in j])+
        '<p>提及包含职责、任职和加分等不同情形。只代表留存样本，未核当前在招，不用于直接计分。纯 C 学习与企业语言要求分开记录。</p>'
        '<p>对照尚硅谷 185 项 AI 技术和 19 项配套、95 项研究判据、第一篇 112 项能力与 251 条知识依赖。每项可回查原理、课项、来源与验收。课程名称、源码和运行观察各有边界。</p>'
        '<p class="note">实验只复用同版本的六项历史观察。hax 有禁用拒绝与重读对照，ds4 有服务端断连、缓存与封包的局部观察。29 条子题关系仍然只有六项原观察。没有新增原生 Agent 全程运行，也没有个人试学数据。</p>')
    goals=''
    for g in eng['goals']:
        k=g['id']
        goals+=f'<h3>{href("#gap-"+k,k+"　"+caps[k]["title"])}</h3>'+tags([('独立证据',e(g['truth'])),('过关条件',e(g['require'])),('换题复验',e(g['transfer']))])
    out+=sec('goals','五项 P5，均待本人独立验证',goals)
    explanations={'有直接机制':'选段内能找到相应的具体动作，仍需独立验收。','可借鉴':'能迁移局部原理或学习反例，职责或深度有差距。','需独立补足':'当前选读缺少必要职责。未据此认定整个仓库不存在该功能。','证据不足 U':'只有线索或仍缺可核实原件。','企业另证':'须本人另交语言、框架与项目实绩。'}
    count=Counter(r['status'] for r in gaps.values())
    pane=tags([(f'{d} · {count[d]} 项',explanations[d])for d in explanations])
    pane+='<p class="hint">这里统计两仓选段。旧九仓的四项限定缺口 G-02、S-03、S-04、R-08 仍需补足。旧范围其余未决事项保留在原能力页。部分可迁移能力仍需自行补完。</p>'
    def options(items):return ''.join('<option>'+e(x)+'</option>'for x in items)
    pane+=('<div class="dc-tools"><label>搜索能力、课项或功能<input type="search" id="g-query" placeholder="如 幂等、MCP、HA01、D03"></label>'
           '<label>证据类型<select id="g-status"><option value="">全部类型</option>'+options(explanations)+'</select></label>'
           '<label>学习用途<select id="g-level"><option value="">所有用途</option>'+options(dict.fromkeys(x['level']for x in caps.values()))+'</select></label>'
           '<button type="button" id="g-reset">清除筛选</button></div><p class="hint" id="g-count" role="status">112 / 112 项</p>')
    for k,t in gaps.items():
        q=caps[k]
        summary=(f'<summary>{chip(k)}<span>{e(q["title"])}<small>{e(q["level"])}　·　{q["depth"]}</small></span>'
                 f'<span class="dc-kind">{e(t["status"])}</span></summary>')
        causes='　'.join(jump(z)for z in t['features']) or '本次没有对应选段。'
        evidence='<br>'.join(map(e,t['history'])) or '两仓未取同题工程观察。'
        basis='　'.join(href(refs[v][1],v+' '+refs[v][0]) for v in q['sources'] if v in refs and refs[v][1].startswith('https://'))
        dependency='　'.join(href('#gap-'+d,d+' '+caps[d]['title'])for d in q['deps'])
        split='，'.join(f'{title} {a} / {b} 岗'for title,(a,b)in zip(('字段主题','摘录','工程推导'),t['fields']))
        pane+=(f'<details id="gap-{k}" class="dc-topic dc-gap" data-status="{e(t["status"])}" data-level="{e(q["level"])}">'+summary+
               '<div class="dc-in"><p>'+e(t['reason'])+'</p>'+tags([('功能或反例',causes),('限定工程观察',evidence),
               ('已留存岗位',e(split+'。按 1–3 年 / 3–5 年分列，三类可重叠。'+('涉及'+'、'.join(t['grades'])+'。'if t['grades']else''))),
               ('课程与判据',e((q['course']or q.get('resources')or'未强配课项')+'　·　'+('、'.join(q['checks'])or'依独立依据'))),
               ('直接前置',dependency),('独立验收',e(q['verify'])),('原始依据',basis),
               ('联合验证','　'.join(href('engineering.html#case-'+v,'情形 '+v) for v in t['tests']))])+
               links([href('abilities.html#'+k,'原能力与证据边界'),href('#coverage','回到筛选')])+'</div></details>')
    out+=sec('coverage','逐项查两仓的支撑与缺口',pane)
    out+=sec('scenarios','18 种情形，核对同一笔业务',
        '<p>以下为验收设计。改变故障时点后，除了最终结果，还要核对过程中的禁止动作、额外开销和外部真实次数。</p>'+
        ''.join('<div class="dc-slice">'+chip(s['id'])+'<div><b>'+href('engineering.html#case-'+s['id'],s['title'])+'</b><p>'+e(s['accept'])+'</p><small>'+e(s['limit'])+'</small></div></div>' for s in eng['joint']))
    out+=sec('extension','学完两仓后再判断是否需要扩展',
        '<p>用未见任务保存第一次独立实现、得到的提示、错误定位、复测与迁移结果。先确认确切失效点，再区分现有选段未读、需独立实现、企业经验待证或需要额外材料。当前不增加新项目。</p>'+
        '<p>阅读行数只是代码负担的一部分。另记前置缺口、并行概念、环境与模型、修改和回归、本人有效用时。K06 尚未实测，不预测天数。旧知识只有经独立复验后才抵扣。</p>'+
        links([href('hax.html#features','回到 hax'),href('ds4.html#features','回到 ds4'),href('index.html#measure','核对范围')]))
    return page('双项目之后的技术缺口',introtext,(nav,out),'gaps')
