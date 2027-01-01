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
    panels = {}
    opening = '''<p>模型发来了四个工具调用，却少了最后的 <code>[DONE]</code>。程序还会写文件吗？</p>'''
    summary = '''<p class="takeaway">按实际运行顺序再走一遍。<code>api_turn</code> 发起这一轮，<code>api_complete</code> 收完响应后请 <code>api_validate</code> 校验。回到 <code>api_turn</code>，只有成功且存在工具调用，才会进入 <code>api_execute</code>。</p>'''
    for i, (anchor, name, key, mark, text) in enumerate(STEPS, 1):
        panels[anchor] = f'''<section id="{anchor}" class="step-read" data-file="025">
<h2><span>0{i}</span><code>{e(F[key]["name"])}</code><small>{name}</small></h2>
{opening if i == 1 else ''}<p>{text}</p>{example(key, mark)}{summary if i == 4 else ''}</section>'''
    panels['next'] = f'''<section id="next" class="step-read" data-file="024">
<h2><span>05</span>追到文件写入</h2>
<p>如果收到了完整响应，写文件的请求会去哪儿？跟着第 773 行的 <code>agent_execute_tool_call</code>，在 <code>ds4_agent.c</code> 找到 <code>write</code> 分支。</p>
{example('f0298','10104',(10098,10109))}
<p><code>agent_tool_write</code> 取出路径和内容。缺任意一项都会提前返回。第 7587 行把写入交给 <code>agent_replace_file</code>。</p>
{example('f0507','7583,7584,7587')}
<p>只看替换文件的关键分支。旧文件通过检查后用 <code>rename</code> 替换。新文件用 <code>link</code>，如果别人抢先创建了同名文件，这一步会失败。</p>
{example('f0511','7768,7771',(7760,7776))}</section>'''
    panels['witness'] = f'''<section id="witness" class="step-read" data-file="025">
<h2><span>06</span>对照两次原仓测试</h2>
<p>原仓的 Python 脚本在本机模拟模型服务，接收消息和执行工具的是 C 程序 <code>ds4-agent</code>。先看脚本怎样控制最后一个事件。</p>
<div class="origin"><code>{TEST}</code>{original(TEST,114,116)}</div>{listing(TEST, [[114,116]],'115,116')}
<p><strong>完整响应 · <code>tools</code></strong>　程序发出第二次请求。第 161 行直接读回文件，接着核对工具消息的顺序和四个调用编号。</p>
<div class="origin"><code>{TEST}</code>{original(TEST,158,164)}</div>{listing(TEST,[[158,164]],'161,164')}
<p><strong>少了结尾 · <code>missing_done</code></strong>　这个用例进入下方的失败分支。第 181 行同时检查退出状态和目标文件是否存在。</p>
<div class="origin"><code>{TEST}</code>{original(TEST,180,181)}</div>{listing(TEST, [[180,181]],'181')}
<p class="takeaway"><b>不会写。</b> 第 528 行发现响应缺尾，第 594 行的条件不成立，第 847 行拦住整批调用。测试确认没有创建 <code>out</code>。这个结论只适用于这里的模拟响应和宿主行为。</p></section>'''
    return panels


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
        yield [ident, symbols, a, b, kind if len(symbols)==1 else '接口']


def book():
    """Only local reading hints and positions. Do not pre-render the code entries."""
    panels = intro()
    panels['catalogue'] = '''<section id="catalogue" class="break">
<p class="overline">第一篇　 /　 33 份文件</p><h2>按文件阅读</h2>
<p>在目录点一个文件，从它的第一处声明或函数开始。点「下一处」顺序读，或用「查本文件」找函数。长函数分段显示，每段最多 96 行。</p>
<p>跟工具调用看 <code>024</code> 和 <code>025</code>，查请求排队看 <code>026</code> 的 <code>enqueue</code>。按行号搜索可以输入 <code>ds4_agent_api.h:528</code>。</p></section>'''
    definitions = defaultdict(list)
    for key, f in F.items():
        definitions[f['file']].append(key)
    entries = {}
    for n, w in W.items():
        path = w['path']
        keys = sorted(definitions[n], key=lambda k:F[k]['i'])
        amount = f'{w["count"]} 个定义 · {w["lines"]:,} 净行' if keys else '接口或数据入口'
        panels['F'+n] = f'''<section id="F{n}" class="file-read" data-file="{n}">
<p class="overline">{n}　 /　 {amount}</p><h2><code>{e(path)}</code></h2>
<p class="file-guide"><b>{e(w['title'])}。</b>{e(w['read'])}</p>
<p class="takeaway"><b>读完想一想</b>　{e(ds4_notes.NOTES[n]['question'])}</p></section>'''
        # [old anchor, symbol(s), start, end, ordinal or kind, topics?, selected spans?, hint?]
        entries[n] = list(declarations(path, w))
        for key in keys:
            f = F[key]
            row = [key, f['name'], f['a'], f['b'], f['i'],
                   list(dict.fromkeys(p['t'] for p in f['parts']))]
            if f['omit'] or f.get('focus'):
                row.append(ranges(key) if f['omit'] else None)
            if f.get('focus'):
                row.append(f['focus'])
            entries[n].append(row)
    panels['edition'] = references()
    return dict(sha=SHA, pins=PINS, panels=panels, entries=entries,
                paths={n:w['path'] for n,w in W.items()},
                focus={n:ds4_notes.NOTES[n]['focus'] for n in W},
                topics={k:v['name'] for k,v in T.items()})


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
<div class="notebook" hidden><div class="note-head"><span id="current-file"></span>
<button id="in-file" hidden>查本文件</button></div>
<div id="points" hidden></div>
<div><a id="edit-note" href="{ds4_notes.address('025','edit')}" target="_blank" rel="noopener noreferrer">写公开笔记 ↗</a>
<a id="review" href="../ds4-notes/index.html#F025" target="_blank" rel="noopener">复习笔记 ↗</a></div></div>
</aside>'''


def references():
    return f'''<section id="edition" class="break">
<p class="overline">第一篇　 /　 备查</p><h2>版本与资料</h2>
<p>按 {link(UP+'tree/'+SHA,'antirez/ds4 @ '+SHA[:12],'mono')} 阅读。第一篇共 1,601 个定义，37,929 个有效净行。类型、声明和原仓测试另列。模型内部算法留给第二篇。</p>
<p>点选后才从 GitHub 读取当前文件并校验摘要。切换文件会清除上一份源码。{link(BASE+'LICENSE','源码许可与署名')}。离线时可查标题、原行号与读法。笔记在 GitHub 公开保存。</p>
<p class="extra">{link('source.html','完整函数索引与筛选')} · {link('map.html','业务地图')} · {link('lab.html','原仓验证')} · {link('skills.html','能力与缺口')} · {link('verify.html','独立验收')}</p>
<p class="extra">{link('../ds4-notes/index.html','笔记目录')} · {link('../index.html','学习手册')}</p></section>'''


def page():
    css = '\n'.join((THEME/x).read_text('utf8') for x in ('reader.css','ds4-reader.css'))
    config = json.dumps(book(), ensure_ascii=False, separators=(',',':')).replace('<','\\u003c')
    js = (THEME/'ds4-reader.js').read_text('utf8')
    return f'''<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>ds4 源码阅读 · 第一篇</title>
<meta name="description" content="点选一个章节、文件或函数，单独阅读对应的 ds4 源码和原仓测试。">
<style>{css}</style></head>
<body id="top"><a class="skip" href="#reading">跳至正文</a>
{sidebar()}
<main id="reading" tabindex="-1">
<div class="opening" id="welcome">
<p class="overline">第一篇　 /　 ds4 源码阅读</p>
<h1>模型说要写文件，程序就会写吗？</h1>
<p><span class="desk">在左侧点</span><span class="phone">点左上角「目录」，再选</span>「<a href="#first">01　检查响应</a>」，从 <code>api_validate</code> 第 528 行开始。</p>
<p class="hint">一次只打开你选的内容。按行号查找时，输入 <code>ds4_agent_api.h:528</code>。</p>
<noscript><p class="takeaway">请启用 JavaScript 按需阅读，或打开<a href="source.html">完整函数索引</a>查看原文链接。</p></noscript>
</div>
<div id="panel"></div>
</main>
<script>const readerData={config};
{js}</script></body></html>
'''
