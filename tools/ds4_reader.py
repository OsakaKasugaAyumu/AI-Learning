"""The public ds4 reading surface. The repository contains references, never source copies."""
import json
from collections import defaultdict
from pathlib import PurePosixPath
import ds4_notes
from final_book import BASE, DATA, F, SHA, T, THEME, UP, W, e, link, pos, read

TEST = 'tests/test_agent_api.py'
PINS = read(DATA / 'source-pins.json')
FIRST = ('e0034', 'e0035', 'e0042', 'e0045')
# The first four are whole functions. Everything after them is a separate example.
STEPS = [
    ('first', '检查响应', 'e0034', '528,530',
     '从第 <b>528</b> 行开始。<code>finish</code> 记录模型为什么停下来，<code>done</code> 记录流里有没有收到最后的标记。这里是流式响应，少了标记就会在第 530 行返回 <code>false</code>。'),
    ('complete', '处理传输结果', 'e0035', '569,575,594,601',
     '先看第 <b>594</b> 行。网络传输成功只是第一个条件，还要通过刚才的整批校验，并且没有收到中断。再往前看第 569 行，找到接收每段数据的回调。'),
    ('execute', '执行与回填', 'e0042', '767,773,779,783',
     '假设这一批通过了校验。第 <b>773</b> 行把普通工具交给宿主执行。第 779 行写入调用编号，让模型能认出这是谁的结果。已经取消的调用也会收到一条说明。'),
    ('turn', '串起一轮调用', 'e0045', '845,847,849,852,857',
     '现在回到真正的入口。第 845 行取得结果，第 <b>847</b> 行检查 <code>ok</code>。即使工具数量大于零，校验失败也到不了第 849 行。最后看第 857 行，判断是否还要再请求一次模型。'),
]
ROUTE = [(anchor, name) for anchor, name, *_ in STEPS] + [('next', '追到文件写入'), ('witness', '对照两次测试')]


def merged(pairs):
    """Keep the physical addresses. Never bridge unselected model or test branches."""
    spans = []
    for a, b in sorted(pairs):
        if spans and a <= spans[-1][1]+1:
            spans[-1][1] = max(spans[-1][1], b)
        else:
            spans.append([a, b])
    return spans


def ranges(key):
    f = F[key]
    if not f['omit']:
        return [[f['a'], f['b']]]
    return merged((seg['a'], seg['b']) for seg in f['parts'])


def original(path, a, b):
    label = f'L{a}' + (f'–{b}' if b > a else '')
    return (f'<a class="original" href="{BASE}{e(pos(path, a, b))}" target="_blank" '
            f'rel="noopener noreferrer" aria-label="GitHub 原文 {e(path)} {label}">{label} ↗</a>')


def listing(path, pairs, mark='', hint=''):
    spans = ','.join(f'{a}-{b}' for a, b in pairs)
    size = sum(b-a+1 for a, b in pairs) + len(pairs)-1
    chosen = f' data-mark="{mark}"' if mark else ''
    title = f'{hint or path} · {spans}'
    return (f'<div class="listing" data-path="{e(path)}" data-lines="{spans}"{chosen} '
            f'style="--rows:{size}" role="group" aria-label="{e(title)}">'
            '<p class="loading">正在读取固定版本的源码…</p></div>')


def example(key, mark, sub=None):
    f = F[key]
    path = W[f['file']]['path']
    a, b = sub or (f['a'], f['b'])
    assert f['a'] <= a <= b <= f['b'] and not f['omit']
    return (f'<div class="origin"><code>{e(path)}</code>{original(path, a, b)}</div>'
            + listing(path, [[a, b]], mark, f['name']))


def intro():
    first = ['''<div class="opening">
<p class="overline">第一篇　 /　 ds4 源码阅读</p>
<h1>模型说要写文件，程序就会写吗？</h1>
<p>模型发来了四个工具调用，却少了最后的 <code>[DONE]</code>。先读 <code>ds4_agent_api.h</code> 的四个函数，共 144 个有效代码行。顺着高亮往下看，找出程序停在哪一步。</p>
</div>''']
    for i, (anchor, name, key, mark, text) in enumerate(STEPS, 1):
        first.append(f'''<section id="{anchor}" class="step-read" data-file="025">
<h2><span>0{i}</span><code>{e(F[key]["name"])}</code><small>{name}</small></h2>
<p>{text}</p>{example(key, mark)}</section>''')
    first.append('''<p class="takeaway">按实际运行顺序再走一遍。<code>api_turn</code> 发起这一轮，<code>api_complete</code> 收完响应后请 <code>api_validate</code> 校验。回到 <code>api_turn</code>，只有成功且存在工具调用，才会进入 <code>api_execute</code>。</p>''')
    first.append(f'''<section id="next" class="step-read" data-file="024">
<h2><span>05</span>追到文件写入</h2>
<p>如果收到了完整响应，写文件的请求会去哪儿？跟着第 773 行的 <code>agent_execute_tool_call</code>，在 <code>ds4_agent.c</code> 找到 <code>write</code> 分支。</p>
{example('f0298','10104',(10098,10109))}
<p><code>agent_tool_write</code> 取出路径和内容。缺任意一项都会提前返回。第 7587 行把写入交给 <code>agent_replace_file</code>。</p>
{example('f0507','7583,7584,7587')}
<p>只看替换文件的关键分支。旧文件通过检查后用 <code>rename</code> 替换。新文件用 <code>link</code>，如果别人抢先创建了同名文件，这一步会失败。</p>
{example('f0511','7768,7771',(7760,7776))}</section>''')
    first.append(f'''<section id="witness" class="step-read" data-file="025">
<h2><span>06</span>对照两次原仓测试</h2>
<p>原仓的 Python 脚本在本机模拟模型服务，接收消息和执行工具的是 C 程序 <code>ds4-agent</code>。先看脚本怎样控制最后一个事件。</p>
<div class="origin"><code>{TEST}</code>{original(TEST,114,116)}</div>{listing(TEST, [[114,116]],'115,116')}
<p><strong>完整响应 · <code>tools</code></strong>　程序发出第二次请求。第 161 行直接读回文件，接着核对工具消息的顺序和四个调用编号。</p>
<div class="origin"><code>{TEST}</code>{original(TEST,158,164)}</div>{listing(TEST,[[158,164]],'161,164')}
<p><strong>少了结尾 · <code>missing_done</code></strong>　这个用例进入下方的失败分支。第 181 行同时检查退出状态和目标文件是否存在。</p>
<div class="origin"><code>{TEST}</code>{original(TEST,180,181)}</div>{listing(TEST, [[180,181]],'181')}
<p class="takeaway"><b>不会写。</b> 第 528 行发现响应缺尾，第 594 行的条件不成立，第 847 行拦住整批调用。测试确认没有创建 <code>out</code>。这个结论只适用于这里的模拟响应和宿主行为。</p></section>''')
    return '\n'.join(first)


def name_plate(label, name, path, a, b, suffix=''):
    return (f'<div class="plate"><h3><span>{e(label)}</span><code>{e(name)}</code></h3>'
            + original(path, a, b) + '</div>' + (f'<p class="context">{e(suffix)}</p>' if suffix else ''))


def declarations(path, file):
    # Short contiguous declarations share a code block. Search still locates each symbol.
    decls = []
    for sym, typ, a, b in sorted(file['decl'], key=lambda row:row[2]):
        if decls and a <= decls[-1][1]+1 and b-decls[-1][0] < 32:
            decls[-1][1] = max(b, decls[-1][1])
            decls[-1][2].append(sym)
        else:
            decls.append([a, b, [sym], typ])
    for a, b, symbols, kind in decls:
        ident = f'decl-{file["path"].split("/")[-1].replace(".", "-")}-{a}'
        label = symbols[0] + (f' 等 {len(symbols)} 项' if len(symbols)>1 else '')
        yield (f'<article id="{ident}" class="entry" data-symbols="{e(" ".join(symbols))}">'
               + name_plate(kind if len(symbols)==1 else '接口', label, path, a, b)
               + listing(path, [[a,b]]) + '</article>')


def function(key):
    f = F[key]
    path = W[f['file']]['path']
    spans = ranges(key)
    topics = list(dict.fromkeys(T[p['t']]['name'] for p in f['parts']))
    subject = ' · '.join(topics) if len(topics) <= 2 else topics[0] + f'等 {len(topics)} 个主题'
    label = f'{f["i"]:03d}'
    part = ' · 只显示第一篇选段' if f['omit'] else ''
    focus = f'<p class="guide">{e(f["focus"])}</p>' if f.get('focus') else ''
    extra = f' data-topics="{e(" ".join(topics))}"' if len(topics)>2 else ''
    return (f'<article class="entry" id="{key}"{extra}>'
            + name_plate(label, f['name'], path, f['a'], f['b'], subject + part)
            + focus + listing(path, spans, hint=f['name']) + '</article>')


def files():
    entries = defaultdict(list)
    for k, f in F.items():
        entries[f['file']].append(k)
    yield '''<section id="catalogue" class="break">
<p class="overline">按文件阅读</p><h2>从接口到实现</h2>
<p>下面按依赖排出第一篇的 33 份文件。想继续跟工具调用，直接在左栏找 <code>024</code> 和 <code>025</code>。想读请求排队，找 <code>026</code> 的 <code>enqueue</code>。</p>
<p>文件内按阅读顺序排列，右侧保留原行号。跳过的区段以省略号标出。首读示例也会出现在所属文件里，净行只统计一次。</p></section>'''
    for n, w in W.items():
        path = w['path']
        keys = sorted(entries[n], key=lambda k:F[k]['i'])
        focus = '、'.join(f'<code data-key="{e(k)}">{e(F[k]["name"] if k in F else k)}</code>'
                          for k in ds4_notes.NOTES[n]['focus'])
        amount = f'{w["count"]} 个定义 · {w["lines"]:,} 净行' if keys else '接口或数据入口'
        yield f'''<section id="F{n}" class="file-read" data-file="{n}">
<p class="overline">{n}　 /　 {amount}</p><h2><code>{e(path)}</code></h2>
<p><b>{e(w['title'])}。</b>{e(w['read'])}</p>
<p class="targets">重点看 {focus}。</p>'''
        yield from declarations(path, w)
        for k in keys:
            yield function(k)
        yield '<p class="takeaway"><b>读完想一想</b>　'+e(ds4_notes.NOTES[n]['question'])+'</p></section>'


def sidebar():
    def item(key, num, title, filename=False):
        return (f'<a href="#{key}" class="{"path-link" if filename else "jump"}">'
                f'<span>{num}</span><span>{e(title)}</span></a>')
    steps = ''.join(item(anchor, f'{i:02d}', name)
                    for i, (anchor, name) in enumerate(ROUTE, 1))
    anchors = ''.join(item('F'+n,n,PurePosixPath(w['path']).name, True) for n,w in W.items())
    return f'''<button hidden id="menu" aria-expanded="false" aria-controls="locator"><span class="bars" aria-hidden="true"></span>目录</button>
<div hidden id="shade"></div>
<aside id="locator" aria-label="阅读定位">
<div class="brand-line"><a href="#top"><strong>ds4</strong> 源码阅读</a>
<button hidden id="close" aria-label="关闭目录">×</button></div>
<div class="lookup" hidden><input type="search" id="lookup" autocomplete="off" spellcheck="false" aria-label="定位文件、函数、主题或行号" placeholder="找文件、函数或主题" title="试试 api_turn 或 ds4_agent_api.h:528"></div>
<nav id="locations" aria-label="本页位置">
<div id="contents"><h2>先读一次工具调用</h2>{steps}
<h2><a href="#catalogue">按文件定位 <span>33</span></a></h2>{anchors}
<a href="#edition" class="references">版本与备查</a></div>
<div id="matches" hidden><p role="status" id="match-status"></p><div id="hit-list"></div></div></nav>
<div class="notebook"><div id="current-file">ds4_agent_api.h</div>
<div id="points" hidden></div>
<div><a id="edit-note" href="{ds4_notes.address('025','edit')}" target="_blank" rel="noopener noreferrer">写公开笔记 ↗</a>
<a id="review" href="../ds4-notes/index.html#F025" target="_blank" rel="noopener">复习笔记 ↗</a></div></div>
</aside>'''


def references():
    return f'''<section id="edition" class="break">
<p class="overline">第一篇　 /　 备查</p><h2>版本与资料</h2>
<p>按 {link(UP+'tree/'+SHA,'antirez/ds4 @ '+SHA[:12],'mono')} 阅读。第一篇共 1,601 个定义，37,929 个有效净行。类型、声明和原仓测试另列。模型内部算法留给第二篇。</p>
<p>滚动到代码附近时，浏览器从 GitHub 读取固定版本并验证文件摘要，仅按文本展示。{link(BASE+'LICENSE','源码许可与署名')}。离线时可查标题、原行号与读法。笔记在 GitHub 公开保存。</p>
<p class="extra">{link('source.html','完整函数索引与筛选')} · {link('map.html','业务地图')} · {link('lab.html','原仓验证')} · {link('skills.html','能力与缺口')} · {link('verify.html','独立验收')}</p>
<p class="extra">{link('../ds4-notes/index.html','笔记目录')} · {link('../index.html','学习手册')}</p></section>'''


def page():
    css = '\n'.join((THEME/x).read_text('utf8') for x in ('reader.css','ds4-reader.css'))
    data = dict(sha=SHA, pins=PINS, paths={n:w['path'] for n,w in W.items()})
    config = json.dumps(data, ensure_ascii=False, separators=(',',':')).replace('<','\\u003c')
    js = (THEME/'ds4-reader.js').read_text('utf8')
    return f'''<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>ds4 源码阅读 · 第一篇</title>
<meta name="description" content="顺着一笔写文件的请求，读四个 C 函数和原仓测试。左侧可定位第一篇 33 份文件与函数。">
<style>{css}</style></head>
<body id="top"><a class="skip" href="#reading">跳至正文</a>
{sidebar()}
<main id="reading" tabindex="-1">
<noscript><p class="takeaway">启用 JavaScript 后本页会显示上游代码。也可以通过行号打开原文。</p></noscript>
{intro()}
{''.join(files())}
{references()}
</main>
<script>const readerData={config};
{js}</script></body></html>
'''
