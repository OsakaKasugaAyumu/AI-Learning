"""A public notebook for ds4. The build never writes the Markdown notes."""
from html import escape
from pathlib import Path
import json
import re

ROOT = Path(__file__).resolve().parents[1]
THEME = ROOT / 'theme'
BOOK = 'ds4-notes/index.html'
GITHUB = 'https://github.com/OsakaKasugaAyumu/AI-Learning'
FOLDER = 'notes/ds4/'
INDEX = GITHUB + '/blob/main/' + FOLDER + 'README.md'
NOTES = json.loads((ROOT / 'content/ds4-notes.json').read_text('utf8'))


def address(n, action='blob'):
    return f"{GITHUB}/{action}/main/{FOLDER}{NOTES[n]['path']}.md"


def check(require):
    from final_book import W, F
    require(set(NOTES) == set(W), 'ds4 notebook IDs')
    index = (ROOT / FOLDER / 'README.md').read_text('utf8')
    require(len({item['question'] for item in NOTES.values()}) == len(W), 'unique prompts')
    for n, item in NOTES.items():
        path = item['path']
        require(path == W[n]['path'] and '..' not in path and
                re.fullmatch(r'[\w./-]+\.[ch]', path), (n, 'source path'))
        dest = ROOT / FOLDER / (path + '.md')
        require(dest.is_file() and not dest.is_symlink() and
                dest.resolve().is_relative_to((ROOT / FOLDER).resolve()), (n, 'note file'))
        require(re.fullmatch('[a-f0-9]{40}', item['blank']), (n, 'original template ID'))
        require(f']({path}.md)' in index and f"]({address(n,'edit')})" in index, (n, 'GitHub index'))
        names = {d[0] for d in W[n]['decl']}
        for symbol in item['focus']:
            require(symbol in names or (symbol in F and F[symbol]['file'] == n), (n, symbol))
    print(f'Notebook OK: {len(W)} matching Markdown paths, edit links and review prompts.')


def page():
    from final_book import W, F, T, BASE, SHA
    css = '\n'.join((THEME / name).read_text('utf8') for name in ('reader.css', 'ds4-notes.css'))
    js = (THEME / 'ds4-notes.js').read_text('utf8')
    cards = []
    index = {}
    categories = ['Agent 与工具', '会话与上下文', '服务与并发', '输入与协议', '资源与配置', '评测与性能']
    options = ''.join(f'<option>{escape(s)}</option>' for s in categories)
    for n, item in NOTES.items():
        file = W[n]
        path = file['path']
        functions = {k: v for k, v in F.items() if v['file'] == n}
        names = {f['name'] for f in functions.values()} | {r[0] for r in file['decl']}
        topics = {T[p['t']]['name'] for f in functions.values() for p in f['parts']}
        index[n] = [item['blank'], ' '.join(sorted(names | topics))]
        focus = []
        for key in item['focus']:
            if key in functions:
                name, line = functions[key]['name'], functions[key]['a']
            else:
                name, _, line, _ = next(d for d in file['decl'] if d[0] == key)
            focus.append(f'<a href="{BASE}{escape(path)}#L{line}"><code>{escape(name)}</code></a>')
        question = escape(item['question']).replace('[DONE]', '<code>[DONE]</code>')
        cards.append(f'''<article id="F{n}" data-no="{n}" data-file="{escape(path)}" data-group="{escape(item["group"])}">
<div class="head">
<h3><span class="num">{n}</span> <a class="file" href="#F{n}"><code>{escape(path)}</code></a>
<span class="subject">{escape(file['title'])}</span></h3>
<div class="actions"><a href="../part-1-final/index.html#F{n}">读源码</a>
<a class="pen" href="{address(n,'edit')}" aria-label="写笔记 · {escape(path)}">写笔记 ↗</a></div></div>
<details class="promptbox"><summary>{question}</summary>
<div class="answerbox">
<div class="hint pointers">源码定位　{'　'.join(focus)}</div>
<p class="dates" role="status">起始日期与最近修改可在提交记录中核对。</p>
<details class="answer"><summary>看我的回答</summary><div class="mine" aria-live="polite">请在 GitHub 查看原笔记。</div></details>
<div class="links"><a href="{address(n)}">GitHub 原笔记</a><a href="{address(n,'commits')}">提交记录</a>
<a class="back" href="#search">回到检索 ↑</a></div>
</div></details></article>''')
    data = json.dumps(index, ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c')
    return f'''<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>ds4 源码笔记 · 面试复习</title><meta name="description" content="按 ds4 文件名、函数名或问题找笔记，直接用 GitHub 编辑，面试前先答再看。">
<style>{css}</style></head>
<body id="top"><a class="skip" href="#reading">跳至正文</a>
<header><div class="wrap"><a class="brand" href="../part-1-final/index.html"><b>AI Learning</b>　第一篇</a>
<nav class="nav" aria-label="阅读导航"><a href="../part-1-final/index.html">单页阅读</a><a href="../part-1-final/index.html#witness">原仓测试</a>
<a href="#top" aria-current="page">源码笔记</a></nav></div></header>
<main id="reading"><div class="hero"><p class="eyebrow">DS4　/　源码自读　·　面试复习</p>
<h1>ds4 源码笔记</h1>
<p class="lead">读到一个判断，记下它为什么成立。复习时先用 30 秒讲一遍，再对照自己的笔记。</p>
<div class="links"><a class="primary" href="{address('025','edit')}">写 025 · ds4_agent_api.h ↗</a>
<a href="#F025">复习首篇</a><a href="{INDEX}">GitHub 笔记目录 ↗</a></div>
<p class="note">登录 GitHub 后可直接编辑，点 <b>Commit changes…</b> 提交到 <code>main</code>。笔记和历史<b>公开可见</b>，私人内容请用<a href="../record.html">本地记录</a>。</p></div>
<section id="search"><h2>按文件找，按问题复习</h2>
<div class="filters" hidden>
<label>搜索<input type="search" id="query" autocomplete="off" placeholder="文件、编号、函数名或问题"></label>
<label>主题<select id="area"><option value="">全部主题</option>{options}</select></label></div>
<div class="tools" hidden><button id="mine" type="button" aria-pressed="false">只看已写</button>
<button id="draw" type="button">随机一题</button><button id="reset" type="button">清空筛选</button></div>
<p id="count" class="hint" role="status">共 {len(W)} 份文件。点问题展开复习，点文件名可分享单篇链接。</p>
<p id="network" class="hint" role="status" hidden></p>
<details class="help"><summary>日期、检索与保存</summary>
<p>起始日默认取空模板建档后的首次修改，也可在笔记顶部的「起始日期」处填入实际开读日，格式为 <code>YYYY-MM-DD</code>。最近修改取该文件最后一次提交，按北京时间显示。</p>
<p>打开问题时按需读取 GitHub 公开记录。点「只看已写」会核对与初始模板有差异的文件，并可检索其中的正文。检索词留在当前页面。手动修改标题或格式也会算作改动。</p>
<p>网页只摘出笔记正文，完整 Markdown 排版、图片和历史可在 GitHub 查看。提交后若尚未刷新，重新打开页面。离线或 GitHub 暂时无法提供数据时，目录和问题仍可用。</p></details>
<noscript><p>请选择「写笔记」或「GitHub 原笔记」。自动日期与筛选需开启 JavaScript。</p></noscript>
<div id="cards">{''.join(cards)}</div></section>
<nav class="pager" aria-label="返回"><a href="../part-1-final/index.html#first">← 首读四函数</a><a href="#top">回到页首 ↑</a><a href="{INDEX}">GitHub 目录 ↗</a></nav>
</main><footer>第一篇　·　<a href="https://github.com/antirez/ds4/tree/{SHA}">antirez/ds4 @ {SHA[:12]}</a>　·　笔记沿用源码相对路径并追加 <code>.md</code>。</footer>
<script>const noteIndex={data};
{js}</script></body></html>
'''
