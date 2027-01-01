"""Build the offline, source-free reading pages using only public data."""

import json
import re
from collections import defaultdict
from html import escape
from pathlib import Path
from urllib.parse import quote
from expand import Expansion
import dual
import original

base = Path(__file__).resolve().parents[1]
here = base / "content" / "part-1"
theme = base / "theme"
out = base / "docs" / "part-1"


def load(n):
    return json.loads((here / (n + ".json")).read_text("utf-8"))


keys = (
    "hax",
    "openvela-agent",
    "tclaw",
    "vdb",
    "sqlite-memory",
    "graft",
    "janas",
    "ds4",
    "esp-openclaw-node",
)
guides = {g["key"]: g for g in map(load, keys)}
caps = load("capabilities")
css = "\n".join((theme / f).read_text("utf-8") for f in ["reader.css", "part1.css", "expand.css", "dual.css"])
js = "\n".join((theme / v).read_text("utf-8") for v in ("part1.js", "expand.js", "dual.js"))


def e(s):
    return escape(str(s), quote=True)


def a(path, title, css=""):
    return f'<a class="{e(css)}" href="{e(path)}">{e(title)}</a>'


def span(text, css="meta"):
    return f'<span class="{css}">{text}</span>'


def code(s):
    return f"<code>{e(s)}</code>"


def p(s, cls=""):
    return f'<p class="{cls}">{s}</p>'


def section(sid, title, body):
    return f'<section id="{e(sid)}"><h2>{e(title)}</h2>{body}</section>'


def grid(pairs):
    return (
        '<div class="figures">'
        + "".join(f"<div><b>{v:,}</b>{e(k)}</div>" for k, v in pairs)
        + "</div>"
    )


def dl(rows):
    return (
        "<dl>"
        + "".join("<div><dt>" + e(k) + "</dt><dd>" + v + "</dd></div>" for k, v in rows if v)
        + "</dl>"
    )


def details(title, body):
    return "<details><summary>" + e(title) + "</summary>" + body + "</details>"


def ref(g, path="", first=None, last=None):
    url = "https://github.com/" + g["repo"] + ("/blob/" if path else "/tree/") + g["sha"]
    if path:
        url += "/" + quote(path)
    if first:
        url += "#L" + str(first) + ("-L" + str(last) if last and last != first else "")
    return url


def guide(k):
    return guides[k]["slug"] + ".html"


def tag(k):
    return f'<span class="letter">{e(k)}</span>'


def head(title, label, lead, after=""):
    return f'<div class="hero" id="top"><div class="eyebrow">{e(label)}</div><h1>{title}</h1><p class="lead">{e(lead)}</p>{after}</div>'


def page(title, body, nav, active="guide", pager=""):
    ll = [
        ("home", "index.html", "第一篇"),
        ("hax", "hax.html", "hax"),
        ("ds4", "ds4.html", "ds4"),
        ("original", "original.html", "原仓实测"),
        ("gaps", "gaps.html", "技术缺口"),
        ("guide", "index.html#guides", "九仓档案"),
        ("design", "engineering.html", "综合工程"),
        ("matrix", "abilities.html", "能力索引"),
    ]
    menu = "".join(
        '<a href="' + v + '"' + (' aria-current="page"' if k == active else "") + ">" + t + "</a>"
        for k, v, t in ll
    )
    return (
        '<!doctype html><html lang="zh-Hans"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
        "<title>" + e(title) + " · 纯 C 学 AI</title><style>" + css + ("\n"+original.css if active=="original" else "") + "</style></head><body>"
        '<a class="part-skip" href="#reading">跳到正文</a><header><div class="wrap"><a class="brand" href="../index.html"><b>AI Learning</b>　纯 C 学 AI</a><nav class="nav" aria-label="第一篇导航">'
        + menu
        + "</nav></div></header>"
        '<main class="chapter">'
        + body
        + '<div class="layout"><aside aria-label="本页目录"><div class="aside-title">这一页</div><button type="button" id="openMenu" aria-controls="partmenu" aria-expanded="true" hidden>本页目录</button><div id="partmenu">'
        + nav[0]
        + '</div></aside><article id="reading">'
        + nav[1]
        + '<div class="pager reading-nav">'
        + (pager or a("index.html", "← 第一篇入口"))
        + a("#top", "返回页首 ↑")
        + "</div></article></div></main>"
        "<footer>第一篇　·　Agent Harness 与 AI 应用工程　　"
        + a("index.html", "第一篇目录")
        + "　·　"
        + a("route.html", "原学习路线") + "　·　" + a("contrast.html", "原同题对读") + "　·　"
        + a("../about.html", "版本与来源")
        + "<br>静态阅读页。正文和交互可离线使用。仓库源码与外部资料需联网查阅。</footer><script>"
        + js + ("\n"+original.js if active=="original" else "")
        + "</script></body></html>\n"
    )


def navlinks(ls):
    return "".join(a("#" + k, v) for k, v in ls)


def table(headers, rows):
    return (
        '<div class="scroll" tabindex="0"><table><thead><tr>'
        + "".join('<th scope="col">' + e(z) + "</th>" for z in headers)
        + "</tr></thead><tbody>"
        + "".join("<tr>" + "".join("<td>" + str(v) + "</td>" for v in r) + "</tr>" for r in rows)
        + "</tbody></table></div>"
    )


def csvsplit(s):
    return re.findall("[A-Z]-[0-9]{2}", s)


def caplist(ks):
    return "、".join(a("abilities.html#" + k, k + " " + caps[k]["title"]) for k in ks)


def loclink(g, key, prefix=""):
    for f in g["files"]:
        for x in f["loc"]:
            if x[0] == key:
                return a(prefix + "#" + key, f["id"] + " " + f["role"])
    raise KeyError(key)


def details_for(g, f, allrows):
    n = f["id"]
    path = f["path"]
    L, main, opt, test, bridge = f["lines"]
    baseurl = ref(g, path)

    def linkline(lo, hi, txt):
        return a(ref(g, path, lo, hi), txt)

    items = []
    sel = f["selected"]
    relevant = bool(f["loc"])
    if f.get("note"):
        items.append(("状态与取舍", e(f["note"][0])))
    localnums = [j for j in f["deps"] if j < n]
    back = [j for j in f["deps"] if j > n]

    def jump(j):
        return a("#f" + j, j + " " + allrows[j]["role"])

    if localnums:
        hints = [j for j in localnums if f["deps"][j][0] != "包含"] or localnums
        items.append(
            (
                "直接前置",
                " · ".join(jump(j) for j in hints[:4])
                + ("。全部 " + str(len(localnums)) + " 项见下方依赖。" if len(localnums) > 4 else ""),
            )
        )
    else:
        items.append(
            (
                "前置",
                "本目录里没有更早的直接前项。"
                + ("先看组内接口。" if f["group"] else "从输入约定和错误路径读起。"),
            )
        )
    if f["group"]:
        items.append(
            (
                "合读 " + str(f["group"]),
                e(g["cycles"][f["group"] - 1])
                + (" 回看 " + " · ".join(jump(j) for j in back) if back else ""),
            )
        )
    if not relevant:
        aim = "只查调用方需要的约定。遇到输入、返回或释放责任不清时再展开，暂不重复实现。"
        if f["mode"] == "待核":
            aim = "当前配置缺少可确认的定位，先核条件分支，暂不抵扣学习成本。"
    elif sel:
        aim = (
            "下列区段按定位号查找，内部先修见函数顺序。其余内容按依赖回查。"
            if path != "vdb.h"
            else "先认对象，再沿函数依赖顺序读单线程路径。额外补齐删除、释放和边界。"
        )
    else:
        aim = "只补完整调用链上的接口与收尾。保留在全表，8.2 筛选时可从上方的衔接入口返回这里。"
    items.append(("阅读取舍", aim))
    items.append(
        (
            "固定原文",
            a(baseurl, "打开文件 ↗")
            + "　"
            + e(f["kind"])
            + " · "
            + ("生产函数 " + str(L) + " 净行" if f["kind"] == "核心" else "仅作测试对照")
            + (f" · 取读 {main + opt + test + bridge} 净行" if relevant else ""),
        )
    )
    st = f["symbols"] or f["prot"] or f["macro"]
    if st:
        items.append(
            (
                "先认对象" if f["symbols"] else "接口符号",
                "、".join(code(x) for x in st[:6]) + (" 等" if len(st) > 6 else ""),
            )
        )
    if f["context"]:
        items.append(
            (
                "库的边界",
                "、".join(code(x) for x in f["context"]) + "。核实输入有效期、失败返回与释放契约。",
            )
        )
    if f["soft"]:
        items.append(
            (
                "动态分派",
                "、".join(code(x) for x in f["soft"][:5])
                + " 的实际目标与运行时绑定有关。回到注册点核对。",
            )
        )
    parts = ""
    ids = []
    related = []
    for k, x, y, kind, why, limit, net, cp, cf, types, hits in f["loc"]:
        ks = csvsplit(cp)
        ids.extend(ks)
        rs = csvsplit(cf)
        related.extend(rs)
        label = f"{k}　{kind} · L{x}–{y} ↗"
        key = linkline(x, y, label.replace("接线", "衔接")) + (
            "　新增 " + str(net) + " 行" if net else "　声明或已计区段"
        )
        piece = p(key, "meta") + p(e(why)) + p(e(limit), "hint")
        if hits:
            piece += p(code(hits), "meta")
        piece += p(
            "路线中的首次取用　"
            + stepref(at[k], True)
            + "　"
            + a("engineering.html#step-" + at[k], "工程衔接"),
            "hint",
        )
        if types:
            piece += p("对象线索　" + "、".join(code(x) for x in types[:3]), "meta")
        if ks:
            piece += p("机制　" + caplist(ks), "hint")
        if rs:
            piece += p("相邻或边界　" + caplist(rs), "hint")
        parts += f'<div class="piece" data-role="{e(kind)}" id="{e(k)}">' + piece + "</div>"
    fnrows = f["functions"]
    hot = [x for x in fnrows if x[4]]
    show = hot or fnrows[:3]
    if show:
        lead = " → ".join(linkline(x[1], x[2], x[0]) for x in show[:9])
        items.append(
            (
                "函数顺序",
                span(lead, "compact")
                + (" 等" if len(show) > 9 else "")
                + ("。先按选段看，再按需要展开整条函数表。" if hot else "。完整顺序可在下方查阅。"),
            )
        )
    elif f["prot"]:
        items.append(
            (
                "调用接口",
                "从 " + code(f["prot"][0]) + " 的声明查参数与错误返回。实现归属见调用它的文件。",
            )
        )
    elif f["macro"]:
        items.append(("使用条件", "从编译选项和宏的默认值开始，确认调用方实际启用的路径。"))
    dephtml = ""
    for j in localnums + back:
        target = allrows[j]
        typ, sym, strow, use, count = f["deps"][j]
        note = "前置" if j < n else "合读回看"
        if not target["selected"]:
            note += " · 筛选时隐藏"
        if count > 1:
            note += f" · {count} 处关系取一例"
        hook = (
            target["prot"]
            or target["symbols"]
            or target["macro"]
            or [v[0] for v in target["functions"]]
        )
        hit = sym if typ != "包含" else sym + (" · 先认 " + hook[0] if hook else "")
        dephtml += p(
            jump(j)
            + "　"
            + span(e(note))
            + "<br>"
            + e(typ)
            + "　"
            + code(hit)
            + "　"
            + a(ref(g, target["path"], strow), "前项 L" + str(strow))
            + " → "
            + linkline(use, use, "本项 L" + str(use))
            + "<br>"
            + e(target["why"]),
            "dep",
        )
    detail = (
        details(
            "依赖与最小接口 · " + str(len(f["deps"])) + " 个文件",
            p(
                "每个前项展示一条可回看的关系。点击编号可显示隐藏文件，再用筛选栏返回。业务对照说明阅读关联。",
                "hint",
            )
            + dephtml,
        )
        if dephtml
        else ""
    )
    if fnrows:
        functions = ""
        for nm, x, y, num, take, cycle in fnrows:
            tip = (
                f" · L{x}–{y} · {num} 行"
                + (" · 选读 " + str(take) if take else "")
                + (" · 合读 " + str(cycle) if cycle else "")
            )
            functions += (
                "<li"
                + (' class="hot"' if take else "")
                + "><code>"
                + linkline(x, y, nm)
                + "</code>"
                + e(tip)
                + "</li>"
            )
        detail += details(
            "函数定义与内部阅读顺序 · " + str(len(fnrows)) + " 个",
            p(
                "序号按本文件内可识别的调用与函数引用排列。浅底标出命中区段的函数，数字按物理行交集计算。组内相互依赖时先看签名再回读。",
                "hint",
            )
            + '<ol class="func">'
            + functions
            + "</ol>",
        )
    if f.get("tests"):
        detail += details(
            "仅在 DS4_SERVER_TEST 下的五段对照",
            p(
                "这里的数字只计 D08 中的相交净行。最后一个函数只取开头，完整测试另查上游。未将它们计入生产路径或视为已运行。",
                "hint",
            )
            + dl([(str(h) + " 行", linkline(u, v, nm)) for nm, u, v, h in f["tests"]]),
        )
    sy = []
    for text, values in [("命名类型与标签", f["symbols"]), ("声明", f["prot"]), ("宏", f["macro"])]:
        if values:
            sy.append((text, "、".join(code(k) for k in values)))
    sy.append(
        (
            "其他信息",
            str(f["structs"])
            + " 个结构体定义，"
            + str(f["branches"])
            + " 段条件代码未启用。"
            + (" 部分符号由外部头或构建系统提供。" if not fnrows else ""),
        )
    )
    detail += details("类型、接口与配置", dl(sy))
    if f["signals"]:
        lines = []
        for nm, args, ret, wr, life, cb in f["signals"]:
            sig = "　".join(
                k + " " + ", ".join(v)
                for k, v in [
                    ("入参", args),
                    ("返回词", ret),
                    ("写字段", wr),
                    ("资源调用", life),
                    ("分派", cb),
                ]
                if v
            )
            if sig:
                lines.append((nm, code(sig)))
        if lines:
            detail += details(
                "输入输出、状态与资源线索",
                p(
                    "以下是相关函数中的部分符号，可能位于选段之外。返回词只列可直接辨认的值。检查调用前后状态，再追踪取得、转交和释放。",
                    "hint",
                )
                + dl(lines),
            )
    ids = list(dict.fromkeys(ids))
    related = [k for k in dict.fromkeys(related) if k not in ids]
    if relevant and (ids or related):
        group = ids or related
        info = dl(
            [
                (k + " · " + caps[k]["depth"], e(caps[k]["title"]) + "。" + e(caps[k]["verify"]))
                for k in group
            ]
        )
        detail += details(
            "独立实现与验收 · " + str(len(group)) + " 项",
            p("这些是能力目标。下列片段只能作证据的一部分，迁移对照更需另验。", "hint") + info,
        )
    sign = (
        "针对本文件的阅读问题，画出输入、结果与失败后的持有者。"
        if fnrows
        else "从使用端写出该接口最少的输入、状态约束和释放责任。"
    )
    if not relevant:
        sign += "能指出调用点及一条错误路径即可跳过，未验证的约定保持未知。"
    else:
        sign += "把预期写在运行之前。更换输入后，使用独立记录核对。"
    if f.get("note"):
        sign = "独立检查　" + e(f["note"][1])
    info = "<h3>" + e(f["why"]) + "</h3>" + dl(items) + parts + p(sign, "note") + detail
    info += p(
        a("#catalog", "回到目录")
        + "　"
        + a("#verify", "项目验收")
        + "　"
        + a("route.html#repo-" + g["key"], "对应学习任务"),
        "back",
    )
    find = " ".join(
        [
            path,
            n,
            f["role"],
            f["section"],
            f["why"],
            f["mode"],
            *ids,
            *related,
            *[caps[z]["title"] for z in ids + related],
            *[x[0] for x in f["loc"]],
            *[x[0] for x in fnrows],
            *[x[0] for x in f.get("tests", [])],
            *f["symbols"],
            *f["prot"],
        ]
    )
    return (
        f'<details class="file" id="f{n}" data-chosen="{int(sel)}" data-cost="{main},{opt},{test},{bridge}" data-find="{e(find)}"><summary>'
        + f'<span class="index">{n}</span><span><code>{e(path)}</code><span class="sub">{e(f["role"])}　·　{str(L) + " 行" if f["kind"] == "核心" else "上游测试"}'
        + ("　·　合读 " + str(f["group"]) if f["group"] else "")
        + "</span></span>"
        + '<span class="reading">'
        + ("选定 · " if sel else "U · " if f["mode"] == "待核" else "未选 · ")
        + e(f["mode"])
        + (f" · {main + opt + test + bridge} 行" if relevant else "")
        + '</span></summary><div class="file-body">'
        + info
        + "</div></details>"
    )


def readpage(g):
    d = g["summary"]
    N = g["amount"]
    st = g["stat"]
    rows = {f["id"]: f for f in g["files"]}
    subtitle = "第一篇　/　" + g["group"] + "　·　从底向上源码阅读指南"
    title = "<b>" + e(g["name"]) + "</b>　" + e(g["title"])
    numbers = grid(
        [
            ("业务核心净行", st[12]),
            ("8.2 选定文件", N["选定文件"]),
            ("主读与衔接净行", N["首次路径主读与接线"]),
            ("含按需与测试净行", N["计划净行含对照与接线"]),
        ]
    )
    hero = head(
        title,
        subtitle,
        d["导语"],
        xread.hero(g["key"], grid)
        + '<div class="links">'
        + (a("#first-read", "先读五处 · 100 行 ↓", "primary") if g["key"] == "03" else "")
        + a("#expanded", "不去重8.2版本 ↓", "" if g["key"] == "03" else "primary")
        + a("#source-reader", "三种范围与筛选")
        + a("#catalog", "查原目录")
        + a("#first", "原业务链")
        + a("#verify", "怎样验收")
        + a(ref(g), "固定版本 ↗")
        + "</div>",
    )
    slot = [
        ("focus", "从问题进入"), ("source-reader", "三种范围与筛选"),
        ("side-by-side", "同题对读"), ("scope-diff", "新旧用量"),
        ("first", "原业务链"),
        ("catalog", "原目录 · " + str(N["全表"]) + " 份"),
        ("verify", "独立验收"),
        ("scope", "统计边界与版本"),
    ]
    i=g["key"]
    pair=i in dual.books
    if pair:
        hero=dual.gate(i,head)
        slot=[("features","功能清单"),("source-reader","四种范围与筛选"),("ledger","文件与百分比")]+[p for p in slot if p[0]!="source-reader"]
        slot.insert(0, ("first-read","首读 · 100 行") if i=="03" else ("first-ds4","首读 · 113 行"))
    side = (
        navlinks(slot)
        + '<div class="guide-nav"><div class="aside-title">8.2 选段 · 原编号</div>'
        + "".join(a("#f" + f["id"], f["id"] + "　" + f["role"]) for f in g["files"] if f["selected"])
        + '<div class="aside-title">相关内容</div>'
        + a("route.html#repo-" + g["key"], "路线中的位置")
        + a("engineering.html", "工程中的位置")
        + a("index.html#guides", "其他八份指南")
        + "</div>"
    )
    flags = "　·　".join([g["purpose"], g["mode"], "建议优先级 " + str(g["priority"])])
    intro = (
        p(e(flags), "stamp")
        + p(e(d["链"]), "diagram")
        + p(e(d["底层"]))
        + p("先确认　" + e(g["prior"]).rstrip("。") + "。", "hint")
    )
    xx = d["线索"].split()
    intro += p("按底层依赖读，请用下方目录。以下按业务问题跳转。", "hint")
    intro += (
        '<div class="strip">'
        + "".join(
            loclink(g, k).replace(
                ">" + next(f["id"] for f in g["files"] if any(z[0] == k for z in f["loc"])) + " ",
                ">" + k + " ",
            )
            for k in xx
        )
        + "</div>"
    )
    intro += details(
        "把问题、对象和结果连起来",
        dl(
            [
                ("关键取舍", e(d["难点"])),
                ("所有权与状态", e(d["所有权"])),
                ("已有观察", e(d["例子"])),
                ("可以跳过", e(d["跳过"])),
            ]
        ),
    )
    if g["cycles"]:
        intro += details(
            "互相依赖时怎样回看",
            dl(
                [
                    (
                        "合读 " + str(k + 1),
                        e(t)
                        + "<br>"
                        + "　".join(
                            a("#f" + f["id"], f["id"] + " " + f["role"])
                            for f in g["files"]
                            if f["group"] == k + 1
                        ),
                    )
                    for k, t in enumerate(g["cycles"])
                ]
            ),
        )
    extras = [f for f in g["files"] if f["lines"][4] or any(u[3] == "接线" for u in f["loc"])]
    if extras:
        intro += details(
            "8.3 补齐的调用衔接 · " + str(N["补读接线"]) + " 净行",
            p("原选段外补看以下入口、对象和收尾，单独记账。点链接可打开原文件。", "hint")
            + dl(
                [
                    (
                        f["id"] + " " + f["role"],
                        "<br>".join(
                            a("#" + x[0], str(x[1]) + "–" + str(x[2]) + "　" + x[4])
                            for x in f["loc"]
                            if x[3] == "接线"
                        ),
                    )
                    for f in extras
                ]
            ),
        )
    first = section("first", "先看一条业务链", intro)
    controls = p(
        "默认展示全部核心文件和指定的测试对照。选定与未选沿用 8.2 的文件范围。8.3 补看的接口保留在全表。筛选不改编号、次序和前置。展开一行看定位与验收，行数仅计函数定义。",
        "hint",
    )
    controls += (
        '<div class="filterbar"><div class="tools" role="group" aria-label="显示范围"><button id="all" type="button" aria-pressed="true">全部文件</button><button id="chosen" type="button" aria-pressed="false">只看 8.2 选定文件</button><input type="search" id="query" autocomplete="off" placeholder="编号、路径、函数或能力" aria-label="搜索文件、函数或能力"></div><div class="count" id="count" aria-live="polite">共 '
        + str(len(rows))
        + ' 项</div><button hidden type="button" id="resume">返回原筛选和阅读位置</button></div>'
    )
    controls += (
        '<p hidden class="helpline" id="empty"><button id="clear" type="button">清除条件</button></p>'
    )
    controls += "<noscript>已列出全部文件，启用本地 JavaScript 后可以筛选。</noscript>"
    controls += "".join(details_for(g, f, rows) for f in g["files"])
    catalog = section(
        "catalog",
        "原目录与原编号",
        controls
        + '<div class="tools"><button type="button" id="fold">收起已展开的文件</button>'
        + a("#catalog", "回到筛选栏")
        + "</div>",
    )
    verify = section(
        "verify",
        "合上源码后，怎样判断自己会了",
        p(e(d["独立"]))
        + p(
            "分别保留预期、独立真值、过程记录和未解释的差异。把回放与真实服务分开，再换题并延迟复验。",
            "note",
        )
        + p(
            a("engineering.html", "查看综合工程与验收")
            + "　"
            + a("route.html#repo-" + g["key"], "回到学习路线"),
            "links",
        ),
    )
    source = g["profile"]
    omitted = "外部头文件只到接口，未把平台编译、运行与个人掌握记为已证。" + (
        " 全仓跨配置存在语法恢复区，静态数是已识别量，完整性 U。涉及 " + g["uncertain"] + "。"
        if g["uncertain"]
        else ""
    )
    core = (
        "业务文件 "
        + str(st[9])
        + " 份 .c、"
        + str(st[10])
        + " 份 .h，共 "
        + str(st[11])
        + " 个函数、"
        + str(st[12])
        + " 净行，其中头文件实现 "
        + str(st[13])
        + " 行。"
    )
    data = dl(
        [
            ("上游与提交", a(ref(g), g["repo"]) + "<br>" + code(g["sha"])),
            (
                "静态配置",
                e(source[0])
                + "。"
                + a(ref(g, source[1]), source[1])
                + " 行 "
                + e(source[2])
                + "。"
                + (" 参数 " + code(source[3]) if source[3] else " 采用本项缺省配置。"),
            ),
            (
                "全仓分类",
                f"{st[0]} 份 .c 与 .h。按自有产品文件归类 {st[3]} 份，{st[4]} 个已识别函数、{st[5]} 净行。仓内测试 {st[6]} 份，{st[7]} 个函数、{st[8]} 净行。另有 {st[1]} 份外部和 {st[2]} 份生成数据。",
            ),
            (
                "第一篇范围",
                core
                + e(g["scope"])
                + (
                    " ds4.c 仅取模型输入交接的五个函数。DS4_SERVER_TEST 与正常服务分开。"
                    if g["key"] == "34"
                    else ""
                ),
            ),
            ("接口与依赖", e(g["boundary"])),
            (
                "上游许可",
                a(ref(g, "LICENSE"), "许可原件 ↗")
                + "　"
                + e(g["license"])
                + " 复用或分发前自行核实当前适用条件。",
            ),
            (
                "接口负担",
                f"结构体 {st[14]}，类型别名 {st[15]}，声明 {st[16]}，宏定义 {st[17]}。标签、结构体与类型别名可能指向同一对象。",
            ),
            (
                "去重明细",
                f"主读 {N['主读']}，按需 {N['按需对照']}，测试 {N['上游测试']}，补读衔接 {N['补读接线']}。头文件实现归原文件，多次包含与区段交叠只算一次。",
            ),
            ("限制", e(omitted)),
        ]
    )
    scope = section(
        "scope",
        "原范围、配置与许可",
        data
        + p(
            "净行限函数定义，包含签名和括号，剔除纯注释、空行及预处理指令。只看接口时可以是 0 行。首读建议未抵扣个人经验。",
            "hint",
        )
        + p(a("index.html#method", "查看九仓统一口径"), "links"),
    )
    ix = keys.index(g["slug"])
    pager = (
        a(keys[ix - 1] + ".html", "← 上一份指南") if ix else a("index.html#guides", "← 指南目录")
    ) + (
        a(keys[ix + 1] + ".html", "下一份指南 →")
        if ix < len(keys) - 1
        else a("engineering.html", "综合工程 →")
    )
    begin=xread.first(i)
    if pair:
        if i=='34':
            begin=dual.ds4_first(xread.chapters[i])
        begin+=dual.features(i,xread.chapters[i],caps)+xread.reader(i)+dual.breakdown(dual.books[i],table)
        begin+='<details class="x-legacy"><summary>历史选段与 8.3A 原问题</summary>'+xread.focus(i)+'</details>'
        pager=a("index.html#both","← 两仓总览")+ (a("ds4.html","下一项 · ds4 →") if i=="03" else a("gaps.html","技术缺口 →"))
        side=navlinks(slot)+a(g["slug"]+"-original.html","原测试与应用 →")+a("gaps.html","技术缺口 →")+'<div class="aside-title">按功能回查</div>'+navlinks([("feature-"+d["id"],d["id"]+"　"+d["title"])for d in dual.books[i]["groups"]])
    else:
        begin+=xread.focus(i)+xread.reader(i)
    return page(
        g["name"] + " · 从底向上源码阅读指南",
        hero,
        (side, begin
         + xread.contrast_for(g["key"]) + xread.difference(g["key"], table)
         + '<details class="x-legacy"><summary>原 8.3 指南 · 按旧编号查业务链与全部区段</summary>'
         + numbers + first + catalog + "</details>" + verify + scope),
        active=g["slug"] if pair else "guide",
        pager=pager,
    )


# More renderers below share only the public catalogue.
route = load("route")
steps = {s["id"]: s for s in route}
sources = load("references")
xread = Expansion(guides, caps, sources)
locs = {x[0]: (g, f, x) for g in guides.values() for f in g["files"] for x in f["loc"]}
at = {x: t["id"] for t in route for x in t["spans"]}


def stepurl(ident):
    return "route.html#step-" + ident


def stepref(ident, full=False, onroute=False):
    return a(
        ("#step-" + ident if onroute else stepurl(ident)),
        ident + (" " + steps[ident]["title"] if full else ""),
    )


def seg(key, mode="short"):
    g, f, x = locs[key]
    s = g["name"] + " " + f["id"] + " · " + key
    if mode == "full":
        s += "　" + f["role"] + "　L" + str(x[1]) + "–" + str(x[2])
    if mode == "tiny":
        s = key
    return a(guide(g["key"]) + "#" + key, s)


def field(j, show=False):
    direct, excerpt, derived = [j[z] for z in ["direct", "excerpt", "derived"]]
    parts = []

    def by_experience(counts):
        return f"1–3 年 {counts[0]} 岗、3–5 年 {counts[1]} 岗"

    if sum(direct):
        parts.append("字段主题涉及 " + by_experience(direct))
        if show:
            parts.append("、".join(j["nature"]))
    if sum(excerpt):
        parts.append("摘录涉及 " + by_experience(excerpt))
    if sum(derived):
        parts.append("工程推导涉及 " + by_experience(derived))
    return (
        "。".join(map(e, parts)) + "。"
        if parts
        else "在留存样本中未找到对应岗位字段，按技术依据及任务风险保留。"
    )


def phase_sections():
    groups = defaultdict(list)
    for st in route:
        groups[st["group"]].append(st)
    return list(groups.items())


def phases_summary():
    return [
        "先确认任务能否判断，再连接一个固定提议源。先给预期，再看真实模型会做什么。",
        "保留同一项查询，只把模型与宿主之间的接口换成工具。逐步加入重试、人工批准和上下文预算。",
        "允许动作改变外部状态。从这一步开始，恢复后是否真的执行过，要到接收方核实。",
        "从一份可撤销的资料开始。先查清可见范围和真实出处，再比较召回、重排和回答。",
        "把进程内的工具换到独立对端。协议互通、服务排队与业务成功分别取证。",
        "把工单落到设备。逐步引入板卡、独立测量与交付环境，这些条件缺失时可以保留接口和模拟结果。",
        "按目标岗位单独启用。每项只引入不同于主干的新问题。",
        "等任务真的需要这些输入或业务规则时再取用，不把行业差异累加到共同起点。",
        "第一篇先交付接口。第二篇实现推理引擎后，再以相同任务复核效果和资源。",
        "企业语言和交付经历另行积累。只补目标岗位确实要求的差距。",
    ]


def readcost(t):
    m, b, o, x = t["net"]
    tot = m + b + o + x
    if not tot:
        return "本步没有新增指定净行。仍需独立设计、调试和留证。"
    lead = (
        "本步新分配 "
        + str(tot)
        + " 行，含 "
        + "、".join(
            k + " " + str(n) for k, n in zip(("主读", "衔接", "按需", "测试"), [m, b, o, x]) if n
        )
        + "。"
    )
    return (
        lead + "涉及 " + str(t["files"]) + " 份文件，按全选口径首次遇到 " + str(t["added"]) + " 份。"
    )


def showstep(t):
    ident = t["id"]
    first = (t["spans"] or t["reuse"])[0]
    previous = (
        " · ".join(stepref(r, False, True) for r in t["requires"]) or "从一项有明确结果的任务起步。"
    )
    extras = (
        details(
            "各区段的作用和新增量",
            dl(
                [
                    (
                        k + " · " + locs[k][2][3].replace("接线", "衔接"),
                        seg(k, "full")
                        + "<br>"
                        + e(locs[k][2][4])
                        + "　"
                        + span("计入 " + str(locs[k][2][6]) + " 行", "flag"),
                    )
                    for k in t["spans"]
                ]
            ),
        )
        if t["spans"]
        else ""
    )
    joininfo = ""
    if ident == "01":
        joininfo = p(
            "先认 "
            + a("hax.html#f001", "hax 001 的消息和工具结果")
            + "。只核对象、编号和生命周期，随后回到本步指定的会话入口。",
            "note",
        )
    if t.get("brief"):
        joininfo += details(
            "先查接口，后读实现 · " + str(len(t["brief"])) + " 处",
            p("这里按选段中的实际引用和业务对照找前项。先弄清下列契约，完整实现留在对应任务。", "hint")
            + dl(
                [
                    (
                        herek + " → " + later,
                        seg(later, "full") + "　" + stepref(to, False, True) + "<br>" + e(note),
                    )
                    for herek, later, to, note in t["brief"]
                ]
            ),
        )
    value = joininfo + dl(
        [
            ("前置任务", previous),
            ("能力顺序", caplist(t["caps"])),
            ("K02 阅读量", e(readcost(t))),
            ("回看即可", " · ".join(seg(x) for x in t["reuse"])),
            ("K04 条件", e(t["kit"])),
            ("独立交付", e(t["deliver"])),
            ("通过条件", e(t["check"])),
            ("岗位线索", field(t["jobs"], True) + " " + a("#evidence", "看统计口径")),
        ]
    )
    if ident in ["05", "10", "15", "16", "18", "21", "22"]:
        focus = {
            "05": "先把只读处理器与一次结果回填连起来。再追入口和轮限，参数检查单独做对照。",
            "10": "先看一对请求与回调，再扩到乱序和多分支。",
            "15": "先完成一份文档到向量的交接，独立读完 vdb 的内存路径后再读保存与重开。",
            "16": "先按名次复算同一组候选，再换打分器。外部模型与上游测试按需补看。",
            "18": "客户端和服务端各自过关后才做互通。另一侧同仓实现只作核对。",
            "21": "先追完一笔正常请求，再加重试、降级和并发。",
            "22": "先沿驱动替身走到独立读回，随后换板卡和测量方法。",
        }[ident]
        value += p(focus, "note")
    if xread.links(t["caps"]):
        value += p("扩充对读　" + xread.links(t["caps"]), "note")
    go = a("engineering.html#step-" + ident, "对应的工程职责") + "　" + a("#phases", "阶段总览")
    if ident.isdigit() and int(ident) < 24:
        go += "　" + stepref(str(int(ident) + 1).zfill(2), True, True)
    return (
        '<details class="targets task" id="step-'
        + ident
        + '"'
        + (" open" if ident == "01" else "")
        + "><summary>"
        + tag(ident)
        + e(t["title"])
        + "</summary>"
        + p(e(t["aim"]))
        + p(("从这段开始　" if t["spans"] else "从这里回看　") + seg(first, "full"), "meta")
        + value
        + extras
        + p(go, "back")
        + "</details>"
    )


def branch_cost():
    trunk = [sum(r["net"][i] for r in route if r["id"].isdigit()) for i in range(4)]
    choice = "".join(
        '<label><input type="checkbox" data-extra="'
        + ",".join(map(str, r["net"]))
        + '" value="'
        + r["id"]
        + '"> '
        + tag(r["id"])
        + e(r["title"])
        + "</label>"
        for r in route
        if not r["id"].isdigit()
    )
    return (
        p(
            "本试算保留原 8.3 范围。另见" + a("index.html#expansion", "8.3A 各仓可对读的代码量") + "。两种范围有重叠，请勿直接相加。勾选想核算的分支。主干固定计入，按需和上游测试另列。即使无需新增指定行，专业标注、系统环境和排错成本仍可能很高。"
        )
        + '<div class="cost-pick"><details><summary>选择要合并的分支</summary><div class="choices">'
        + choice
        + "</div></details>"
        + '<div class="tools"><button id="chooseNone" type="button">只计主干</button><button id="chooseAll" type="button">计入所有分支</button></div>'
        + '<output aria-live="polite" id="sumCost" data-initial="'
        + ",".join(map(str, trunk))
        + '">主干含衔接 '
        + str(sum(trunk[:2]))
        + " 行，连同对照 "
        + str(sum(trunk))
        + " 行。</output></div>"
        + p(
            "计算只发生在当前页面，不保存选择，不推断已掌握。上面的数字不含自主编写、库接口回查、条件编译配置和环境搭建。",
            "hint",
        )
    )


def route_page():
    groups = phase_sections()
    intro = head(
        "从一次查询到可靠交付",
        "第一篇　/　学习路线",
        "收到告警，先查设备，再决定要不要建单。如果回执丢了，还能判断工单是否已经创建吗？沿着同一笔请求，逐步加入工具、记忆、检索、协议和设备。",
        grid([("主干任务", 24), ("主干能力", 72), ("分支任务", 15), ("主干主读与衔接净行", 5445)])
        + '<div class="links">'
        + a("#step-01", "打开第一个任务 ↓")
        + a("contrast.html#future", "8.3A 对读与阅读成本")
        + a("#cost", "估算新增阅读量")
        + a("#byrepo", "从项目反查")
        + a("engineering.html", "查看综合工程")
        + "</div>",
    )
    side = navlinks(
        [("phases", "整体顺序")]
        + [("lane-" + str(j), g) for j, (g, rs) in enumerate(groups, 1)]
        + [("cost", "新增成本试算"), ("byrepo", "项目与步骤"), ("evidence", "岗位与证据")]
    )
    counts = [(i + 1, g, z) for i, (g, z) in enumerate(groups)]
    top = dl(
        [
            (
                g,
                a("#lane-" + str(j), z[0]["id"] + (" – " + z[-1]["id"] if len(z) > 1 else ""))
                + "　"
                + phases_summary()[j - 1],
            )
            for j, g, z in counts[:6]
        ]
    )
    out = section(
        "phases",
        "只在需要时引入下一项复杂度",
        p(
            "路线按业务任务推进。每步先拿到一份可检查的结果，再扩环境和故障范围。展开任务会看到首读位置、独立产出和通过条件。"
        )
        + top
        + p(
            "其余 15 项分支承接 40 项能力。其中岗位深化和场景专项按职责启用，跨篇接口要预留，就业配套另列。岗位优先级、仓内依赖编号与这条跨仓路线各有用途。",
            "note",
        )
        + p(
            "这里的“行”只数函数净行。五项 P5 是独立验收目标，任何主干步骤都不自动授予掌握等级。",
            "hint",
        ),
    )
    for j, g, z in counts:
        m, b, o, x = [sum(t["net"][n] for t in z) for n in range(4)]
        note = (
            f"主读与衔接 {m + b:,} 行　·　按需 {o:,}　·　测试 {x:,}"
            if m + b + o + x
            else "沿用已有入口，增量在新的实现与验收条件。"
        )
        out += section(
            "lane-" + str(j),
            g,
            p(phases_summary()[j - 1]) + p(note, "meta") + "".join(map(showstep, z)),
        )
    ks = [
        (
            "K01 先修",
            "先自测能力页的最小前置。按结果标明已证、需要回顾、需补充、独立前置任务或阻断。嵌入式调试经验可以用来检验迁移。",
        ),
        (
            "K02 源码",
            "净行、文件和函数位置逐段反查。每处实现计一次，声明、宏和库契约仍需阅读。分支提前时补回尚未接触的必要接口。",
        ),
        (
            "K03 新概念",
            "看每步第一段新引入的对象和状态。先做单请求，再加乱序和重启，避免同时调试模型与分布式系统。",
        ),
        (
            "K04 运行条件",
            "区分主机固定响应、实际模型、独立对端、存储与板卡。条件不具备时分段验，不填整链通过。",
        ),
        (
            "K05 设计与调试",
            "用独立交付与通过条件核复现、修改、实现、定位、回归和迁移。记录拿到提示的时点、强度与撤去提示后的结果。",
        ),
        (
            "K06 个人时间",
            "有效阅读、实现、排错和延迟复测分别计时。运行等待、下载和辅助准备另列。没有记录就保持 U。",
        ),
    ]
    out += section(
        "cost",
        "区分首次投入、个人差额与前序后的增量",
        branch_cost()
        + dl(ks)
        + p(
            "首次从零核清先修和接口。个人差额只扣有证据且同等深度的能力。按顺序开展时，已分配的同一物理行只回看，真正没读过的必要内容补回。这里没有用行数或岗位频次换算分数和工时。",
            "note",
        ),
    )

    def named(k, g):
        xx = [s for s in route if k in s["repos"]]
        return (
            '<div id="repo-'
            + k
            + '"><dt>'
            + a(guide(k), g["name"])
            + "</dt><dd>"
            + " · ".join(stepref(s["id"], False, True) for s in xx)
            + "<br>"
            + e(g["summary"]["链"])
            + "</dd></div>"
        )

    out += section(
        "byrepo",
        "同一个项目，在哪些任务里出现",
        p("这里同时列首次取用和回看。读一个明确的问题，回到主线，再按需要重返同一仓。")
        + "<dl>"
        + "".join(named(k, g) for k, g in guides.items())
        + "</dl>",
    )
    out += section(
        "evidence",
        "如何理解岗位与技术依据",
        p(
            "2026 年 12 月 28 日的京沪社招留存中，两个年限段各 36 岗。本页岗位数字依次为 1–3 年 / 3–5 年，同一任务与字段类别内按岗位去重。主题、摘录和工程推导可能重叠。任职、职责、举例和加分分别保留，不能相加当成独立需求。"
        )
        + p(
            "岗位提供方向与交付情境，课程提供知识范围，原始论文、规范与实现限定技术判断。本页仅展示聚合线索。已见关联不代表雇主要求整条验收，也不代表仍在招聘。"
        )
        + p(
            a("abilities.html", "按能力查课程、判据、原始来源与证据边界")
            + "　"
            + a("../record.html", "打开本地记录工具"),
            "links",
        ),
    )
    return page(
        "阶梯学习路线",
        intro,
        (side, out),
        "route",
        a("index.html", "← 第一篇") + a("engineering.html", "综合工程 →"),
    )


def build_capability(k, c):
    def txt(key):
        return e(c[key]) if c[key] else ""

    s = c["step"]
    basis = (
        " · ".join(a("../checks/" + z + ".html", z) for z in c["checks"])
        or "保留原始依据与独立验收，不强配旧判据。"
    )
    refs = "<br>".join(a(sources[v][1], sources[v][0] + " ↗") for v in c["sources"])
    ls = [
        ("先确认", txt("min")),
        (
            "直接前置",
            "、".join(a("#" + u, u + " " + caps[u]["title"]) for u in c["deps"]) or "无图内前置。",
        ),
        ("结构与原理", txt("principle")),
        ("岗位线索", field(c["field"], True)),
        (
            "课程索引",
            ("核心 " + txt("course") if c["course"] else "")
            + ("　配套 " + txt("resources") if c["resources"] else "")
            or "按工程先修或交付责任保留。",
        ),
        ("子问题", basis),
        ("原始依据", refs),
        ("企业主题", e(xread.topic(k))),
        ("8.3A 阅读入口", xread.by_cap(k)),
        ("同题对读", xread.links([k])),
        ("8.2 教材边界", txt("status") + "。" + txt("basis")),
        ("目标机制", " · ".join(seg(x) for x in c["direct"])),
        ("仅作对照", " · ".join(seg(x) for x in c["indirect"])),
        ("工程观察", txt("proof") + "。" + txt("limit")),
        ("独立补足", txt("build")),
        ("新增投入", txt("effort")),
        ("验收材料", txt("target")),
        ("如何过关", txt("verify")),
    ]
    terms = " ".join(
        [
            k,
            c["title"],
            c["status"],
            c["level"],
            c["group"],
            c["depth"],
            c["principle"],
            c["course"],
            c["resources"],
            *c["checks"],
            *c["direct"],
            *c["indirect"],
            *[sources[v][0] for v in c["sources"]],
        ]
    )
    return (
        '<details class="targets ability" id="'
        + k
        + '" data-text="'
        + e(terms)
        + '" data-level="'
        + e(c["level"])
        + '" data-status="'
        + e(c["status"])
        + '" data-depth="'
        + c["depth"]
        + '"><summary>'
        + tag(k)
        + txt("title")
        + span("　" + txt("depth") + " · " + txt("status"), "flag")
        + "</summary>"
        + p(
            txt("level")
            + "　·　"
            + stepref(s, True)
            + "　·　"
            + a("engineering.html#mod-" + byability[k], modules[byability[k]]["title"])
            + "　"
            + a("engineering.html#step-" + s, "工程验收"),
            "meta",
        )
        + dl(ls)
        + p(a("#find", "返回检索") + "　·　独立整链、个人掌握和延迟迁移均待验证。", "hint")
        + "</details>"
    )


def ability_page():
    header = head(
        "一项能力，如何独立验收",
        "第一篇　/　技术能力索引",
        "从问题查先修与工程边界。下方统计保留 8.2 原判。扩充后在语音转写、语音反馈和多模态输入三项找到静态局部实现，工程仍待证。",
        grid([("局部支持", 61), ("原理可迁移", 32), ("已证限定缺口", 4), ("证据不足", 15)])
        + '<div class="links">'
        + a("#find", "按主题筛选 ↓")
        + a("#bounds", "读懂证据范围")
        + a("contrast.html#missing", "8.3A 新线索和缺口")
        + a("engineering.html#p5", "五项独立设计")
        + "</div>",
    )
    gr = defaultdict(list)
    for k, c in caps.items():
        gr[c["group"]].append((k, c))
    side = navlinks(
        [("find", "筛选能力")]
        + [("area-" + x[0][0][0], g) for g, x in gr.items()]
        + [("bounds", "证据与限制")]
    )
    filters = '<div class="tools"><input type="search" autocomplete="off" id="words" aria-label="检索技术、原理、判据、项目区段" placeholder="例如 幂等、RAG、P5、HA07、H04"><button type="button" id="resetTerms">清除</button></div><div class="tools" id="filters">'
    for b, v in [
        ("all", "全部"),
        ("P5", "五项 P5"),
        ("交付主干", "交付主干"),
        ("已证限定缺口", "四项缺口"),
        ("证据不足 U", "待证 U"),
    ]:
        filters += (
            '<button type="button" aria-pressed="'
            + ("true" if b == "all" else "false")
            + '" data-filter="'
            + b
            + '">'
            + v
            + "</button>"
        )
    filters += '</div><p id="matches" class="meta" aria-live="polite">共 112 项</p>'
    out = section(
        "find",
        "查找一项能力",
        p(
            "展开查看独立任务与判定条件。每对岗位数字按 1–3 年 / 3–5 年排列，区分原字段、摘录和工程推导。",
            "hint",
        )
        + filters,
    )
    for name, rows in gr.items():
        letter = rows[0][0][0]
        out += section("area-" + letter, name, "".join(build_capability(k, c) for k, c in rows))
    out += section(
        "bounds",
        "教材、工程与掌握分开判断",
        p(
            "第一篇 112 项能力含 72 项交付主干、16 项岗位深化、18 项场景专项、3 项跨篇接口和 3 项就业配套。图内共 251 条直接先修。深度指独立验收目标，P1 解释、P2 调试复现、P3 修改验证、P4 独立实现、P5 独立设计。"
        )
        + p(
            "回看九仓的指定代码，61 项有局部机制，32 项只能迁移原理，4 项在约定条件下有明确缺口，其余 15 项证据不足。四类都不能从源码直接推算个人掌握。未取同题实测的项目不会按失败计。"
        )
        + p(
            "8.2 留存的判据只支持相应子问题。尚硅谷课程和项目共整理 185 个 AI 核心项、19 个配套项，本篇只标实际映射的编号。岗位标签来自历史定向样本。原始出处按留存版本列出，外部站点可能变动。"
        )
        + p(
            a("route.html#evidence", "岗位统计说明") + "　" + a("index.html#method", "源码计量口径"),
            "links",
        ),
    )
    return page(
        "技术能力与证据",
        header,
        (side, out),
        "matrix",
        a("route.html", "← 学习路线") + a("engineering.html", "综合工程 →"),
    )


def volume_pages():
    pages = {"part-1/" + guide(k): readpage(g) for k, g in guides.items()}
    pages["part-1/route.html"] = route_page()
    pages["part-1/abilities.html"] = ability_page()
    return pages


eng = load("engineering")
modules = {r["id"]: r for r in eng["modules"]}
byability = {k: r["id"] for r in eng["modules"] for k in r["keys"]}


def block(uid, title, body, prefix="", opened=False, extra=""):
    return (
        '<details class="targets '
        + e(extra)
        + '" id="'
        + e(uid)
        + '"'
        + (" open" if opened else "")
        + "><summary>"
        + (tag(prefix) if prefix else "")
        + e(title)
        + "</summary>"
        + body
        + "</details>"
    )


def jumplist(prefix, ids, label=""):
    return " · ".join(a("#" + prefix + "-" + i, label + i) for i in ids)


def modref(k):
    return a("#mod-" + k, modules[k]["title"])


def localrefs(ks):
    return "　".join(a(sources[k][1], sources[k][0] + " ↗") for k in ks)


def overview():
    flow = [
        ("接收与建模", ["contract", "context", "model"]),
        ("判断与执行", ["runtime", "policy", "tools", "workflow"]),
        ("留痕与核账", ["journal", "ledger", "eval"]),
        ("拓展证据", ["memory", "rag", "mcp-client", "mcp-server"]),
        ("连接外部", ["service", "observe", "device", "delivery"]),
    ]
    text = p(
        "主机上先用一个纯 C 宿主、受控提议源和只读工具。引入真实写操作前，另设可独立查询的接收端。让独立裁定器从接收方取证，避免宿主同时充当执行者与唯一证人。"
    )
    text += (
        '<div class="process">'
        + "".join(
            "<div><b>" + n + "</b><span>" + "　".join(modref(k) for k in group) + "</span></div>"
            for n, group in flow
        )
        + "</div>"
    )
    text += p(
        "模块按责任划分，可先在同一进程内实现。需要证明跨进程恢复时再拆开故障边界。把外部库限制在公开 C 接口，替换底层库不应改变业务断言。模型生成和向量生成先通过适配器接入。",
        "hint",
    )
    text += p(
        "任务 → 固定或真实提议 → 宿主裁定 → 绑定批准 → 持久待发 → 外部执行 → 查证结果 → 回填 → 独立复核",
        "diagram",
    )
    return section("architecture", "同一个宿主，逐步换掉替身", text)


def state_section():
    guide = [
        (
            "业务身份",
            "租户、主体、意图键和规范化动作绑定在一起。更换请求号或建立新连接不产生新意图。动作真正改变时，重新确认并分配新身份。",
        ),
        (
            "调用身份",
            "同一任务允许多轮，每轮允许多个工具。保存会话号、回合号、调用号、尝试号、连接代次。重试可以有新尝试号，同时沿用原业务键。",
        ),
        (
            "授予范围",
            "审批绑定对象、动作、参数、策略版本及截止条件。执行前再核一次。若授权已消费且结果未明，先走只读查询。",
        ),
        (
            "结果证据",
            "接收方提供结果标识、提交次数和版本。设备另有带时间与精度的独立读数。保留证据来源，不能把工具的自述复制成另一份真值。",
        ),
    ]
    life = [
        ("已提出 → 等待或拒绝", "宿主核动作、权限和预算。拒绝与澄清都不外发。", "意图与决策版本"),
        ("已批准 → 待发送", "同一事务登记业务意图、待发项和版本。失败时回滚。", "待发记录"),
        ("待发送 → 在途", "取得执行权，重核授权。提交后释放本地事务，再发起外部调用。", "尝试与代次"),
        ("在途 → 已核实或未知", "核接收方原始结果。超时、断连或无效回包进入未知。", "外部结果引用"),
        (
            "未知 → 核账或转人工",
            "只查询权威方。确认未受理并能排除旧请求迟到生效时，才可依约重新投递。",
            "查询与核对依据",
        ),
        (
            "已核实 → 已回填",
            "按调用号回填，单独登记模型实际收到的内容。回填失败只重做这一步。",
            "事实和答复分列",
        ),
        (
            "结束 → 复核",
            "对照允许动作、终态和禁止后果。若要补偿，再走一笔独立授权流程。",
            "裁定及残余责任",
        ),
    ]
    states = [
        (
            "committed",
            "查到已经提交",
            "复用原结果，只补记本地状态和回填。核对相同意图只有一次有效提交。",
        ),
        ("pending", "仍在处理中", "在查询预算内等待，保留在途身份和接管信息。过期后附证转人工。"),
        (
            "absent",
            "确认未受理",
            "先核查询的一致性和旧尝试状态。排除在途提交，且授权、业务键保护与预算均有效时，才能重新派发。",
        ),
        (
            "uncertain",
            "暂时查不到",
            "保持未知。停止自动写入，继续只读核对或转交人工。最终回答要明确尚未确认。",
        ),
        (
            "conflict",
            "同键不同动作",
            "隔离冲突，禁止跨对象复用旧结果。重新确认意图，保留原来的提交证据。",
        ),
    ]
    demo = '<div class="cost-pick" id="decision"><h3>工单没有回执，下一步呢？</h3>' + p(
        "选择接收方给出的证据。这里演示设计规则，页面不会发出真实请求。", "hint"
    )
    demo += (
        '<div class="tools">'
        + "".join(
            '<button type="button" data-outcome="'
            + s
            + '" aria-controls="rule-'
            + s
            + '" aria-pressed="'
            + ("true" if s == "uncertain" else "false")
            + '">'
            + name
            + "</button>"
            for s, name, rule in states
        )
        + '</div><div aria-live="polite">'
        + "".join(
            '<p id="rule-' + s + '" class="decision-text"><strong>' + n + "</strong>　" + txt + "</p>"
            for s, n, txt in states
        )
        + "</div></div>"
    )
    return section(
        "lifeline",
        "什么时候可以再次发送",
        dl(guide)
        + demo
        + details("展开一次业务的持久边界", table(["状态变化", "责任与失败动作", "留下什么"], life))
        + p(
            "发送前后的本地快照可能完全相同。只有接收侧能把业务效果、去重登记和可重取结果放在同一个原子范围内，才按承诺的保护窗口验幂等。无此能力的设备，靠独立读回、受限操作或人工确认收敛。",
            "note",
        )
        + p(localrefs(["W07", "W08"]), "hint"),
    )


def module_section():
    text = p(
        "下面给出建议的职责和接口名，方便随后独立实现。它们不代表已经存在的仓库函数。每个模块只主责一组能力，跨模块验收沿同一业务键查证。"
    )
    text += details(
        "先约定 C 对象和失败语义",
        dl(
            [
                (
                    "借用和拥有",
                    "字节视图显式带长度。同步调用可借用，入队前复制或书面指定转交时点。失败返回时原持有者仍负责清理。异步输出只能有一个释放方。",
                ),
                (
                    "状态推进",
                    "每个任务由单一写者推进，外部回调只能投递事件。回调携带调用号与代次。对已取消或已结任务，只允许受控清理和核账。",
                ),
                (
                    "时限与预算",
                    "进程内用单调时钟。跨重启保存剩余预算、持久期限与依据，重启时重新判断有效期。时间不可信时保守暂停。",
                ),
                (
                    "结果与错误",
                    "分开技术完成、业务确认与证据充分性。区分参数错误、无权、暂时失败、取消、效果未知和证据不足。每层保留原始原因与可否安全重试。",
                ),
                (
                    "最小替换面",
                    "传入时钟、模型、存储、工具及观察端接口。模型和工具不得直接修改评测预期。先让每个边界能独立替换，再引入并行。",
                ),
            ]
        ),
    )
    for idx, v in enumerate(modules.values(), 1):
        rows = [
            ("示意接口", code(v["api"])),
            ("交接", e(v["io"])),
            ("谁负责释放", e(v["mem"])),
            ("失败时", e(v["err"])),
            ("主责能力", caplist(v["keys"])),
            ("落地任务", jumplist("step", v["tasks"])),
        ]
        text += block("mod-" + v["id"], v["title"], p(e(v["lens"])) + dl(rows), f"{idx:02d}")
    return section("modules", "18 处需要说清责任的接口", text)


def p5_section():
    text = p(
        "下列五项都要在未给出参考实现的条件下独立完成设计和排错。保留每次帮助、换题结果和延迟复验。这里给出验收制度，个人掌握均为 U。"
    )
    for r in eng["goals"]:
        k = r["id"]
        d = caps[k]
        text += block(
            "goal-" + k,
            d["title"],
            p(e(r["topic"]) + "？")
            + dl(
                [
                    ("独立责任", e(r["task"])),
                    ("对照实现", xread.links([k])),
                    ("独立真值", e(r["truth"])),
                    ("最低条件", e(r["require"])),
                    ("迁移要求", e(r["transfer"])),
                    ("联合情形", jumplist("case", r["cases"], "验")),
                    (
                        "对应位置",
                        caplist([k]) + "　·　" + stepref(d["step"], True) + "　·　" + e(r["course"]),
                    ),
                ]
            ),
            k,
            k == "S-03",
        )
    text += p(
        "主干中的四项明确缺口需要独立补足。另有两项缺乏足够教材证据，仍需实际的数据管理和交付记录。",
        "note",
    )
    holes = ["G-02", "S-03", "S-04", "R-08", "E-01", "J-02"]
    text += dl(
        [
            (
                k + " · " + ("缺口" if j < 4 else "U"),
                caplist([k]) + "<br>" + e(caps[k]["build"]) + "　" + modref(byability[k]),
            )
            for j, k in enumerate(holes)
        ]
    )
    return section("p5", "五项 P5 怎么判，六处关键短板怎么补", text)


def protocol():
    ls = eng["versions"]
    text = p(
        "先把客户端和服务端分别与独立实现对读，再让自研两端互通。以下按两个留存版本设计复验。上游源码提交、客户端期望、实际采用的协议版本分别记。"
    )
    text += p(
        "既往 janas 与 openvelaAgent 的联合路径只证实回退到 2025-11-25。新版自研互通和跨实现结果仍待验证。",
        "note",
    )
    for v in ("2025-11-25", "2026-07-28"):
        rows = [x for x in ls if x["version"] == v]
        st, http = rows[0], rows[3]
        keys = ["W01", "W03"] if v == "2025-11-25" else ["W29", "W27", "W28", "W30"]
        text += (
            "<h3>"
            + v
            + "</h3>"
            + p(e(st["neg"]))
            + dl([(z["pipe"], e(z["rule"]) + " " + e(z["cancel"])) for z in (st, http)])
        )
        text += p(
            localrefs(keys)
            + (
                "　"
                + a(
                    "https://modelcontextprotocol.io/specification/2025-11-25/basic/transports",
                    "原版传输约定 ↗",
                )
                if v == "2025-11-25"
                else ""
            ),
            "hint",
        )
        text += details(
            "六个方向与通道组合",
            table(
                ["标记", "通道", "对端", "状态"],
                [(tag("协" + z["id"]), e(z["pipe"]), e(z["pair"]), "U") for z in rows],
            ),
        )
    text += p(
        "每格独立核消息身份、能力、分页、错误终止、授权、取消和迟到。新版 HTTP JSON 响应与 SSE 流分别处理，取消语义依版本、传输和请求类型判断。即使客户端已取消，也须查外部是否真的提交。",
        "hint",
    )
    return section("protocol", "MCP 双端分别验，版本分开判", text)


def checks_section():
    t = p(
        "执行前把预期、范围和观察方式交给独立判定方。先证主机可控路径，再替换真实依赖。任何一条都可以独立停在 U。"
    )
    t += table(
        ["证据", "能判什么", "尚需另证"],
        [
            ("固定提议与可控时钟", "宿主、协议、重试和状态转移", "真实模型选择与随机性"),
            ("真实模型和同题标签", "提议适用性、语义、稳定性", "真实业务效果和额外硬件"),
            ("独立接收端与新进程", "实际提交、重复、恢复、对账", "物理动作及真实组织交付"),
            ("设备与外部测量", "测量窗口内是否生效", "未经测试的硬件与情境"),
            ("个人独立交付", "设计、实现、变更与排错", "换题、撤去提示和延迟复验"),
        ],
    )
    t += details(
        "一次复验需要保存什么",
        dl(
            [
                (
                    "执行前",
                    "任务族和来源、授权边界、样本分组、标注争议、可接受多解和禁做事项。固定需求、输入、配置、版本与回退条件。",
                ),
                (
                    "执行中",
                    "记模型提议、审批和宿主决定，保留接收端流水、原始响应引用、回填版本、外部观测和时序。敏感数据受控保存，公开输出只留脱敏摘要。",
                ),
                (
                    "执行后",
                    "按计划、实际执行、可判、通过、失败和未判分别登记。P 表示限定断言通过，F 表示有相反证据，U 表示证据不足。跳过不作通过，分母为零时比例未定义。",
                ),
                (
                    "指标",
                    "任务成功按可判任务计算，并列出全部计划和未判。工具名、参数与执行结果逐调用核，事实支持逐断言核。时延给观察窗口和分位数，调用量、费用、失败和重试分别汇总。",
                ),
                (
                    "修复与迁移",
                    "先保留原失败，再用相同条件验证修正和既有通过项。换输入、存储、模型或设备时一次改一个变量，记录首次差异。个人复测由独立保管人另给题目。",
                ),
            ]
        ),
    )
    t += p("下面公开验收方向。独立样本、具体输入与预期结果由验收时另行保管。", "hint")
    for v in eng["joint"]:
        t += block(
            "case-" + v["id"],
            v["title"],
            p(e(v["accept"]))
            + p(e(v["limit"]), "note")
            + p(caplist(v["keys"]), "meta")
            + p(jumplist("goal", v["p5"]), "links"),
            "验" + v["id"],
        )
    return section("accept", "18 种联合情形与独立判定", t)


def part_section():
    t = p(
        "先找第一处偏离真值的环节。把这一处输出替换为独立参考，再复验下游。上游出错和下游也会出错可以同时成立。"
    )
    t += p("资料 → 授权与切片 → 召回 → 重排 → 证据集齐 → 装配 → 生成 → 逐事实引用与拒答", "diagram")
    t += p(
        "在提交模型前，为每个问题列必需组，每组可以有多个等价来源。必须每组至少有一份当前可见、有效且支持对应事实的原文。生成后再核查引用是否真的支持断言，单列误拒与漏拒。",
        "note",
    )
    for v in eng["parts"]:
        t += block(
            "part-" + v["id"],
            v["group"] + "　" + v["title"],
            p(e(v["truth"])) + p(e(v["scope"]), "hint") + p(caplist(v["keys"]), "meta"),
            "分" + v["id"],
        )
    return section("segments", "16 个分段检查点", t)


def cross_section():
    t = p(
        "第一篇使用模型和向量契约交付应用。第二篇独立实现简化推理引擎，目标 P4。替换引擎时保留任务合同、接收侧证据和判定条件，再分开检查数值、业务效果与性能。"
    )
    for r in eng["cross"]:
        t += block(
            "cross-" + r["id"],
            r["title"],
            dl(
                [
                    ("共同契约", e(r["contract"])),
                    ("现在保留", e(r["application"])),
                    ("后续回接", e(r["engine"])),
                    ("同题复验", e(r["recheck"])),
                    ("对应能力", caplist(r["keys"])),
                ]
            ),
            "接" + r["id"],
        )
    return section("cross", "给第二篇预留七类接口", t)


def theme_section():
    t = p("用原有的 27 个问题复查有无遗漏。展开可见本篇承担的责任以及相关能力。相邻概念只供查找。")
    for r in eng["subjects"]:
        t += block(
            "subject-" + r["id"],
            r["title"],
            p(e(r["scope"])) + p(caplist(r["keys"]) or "全部留在第二篇。", "meta"),
            "核" + r["id"],
        )
    return section("subjects", "回看完整体系的职责边界", t)


def phase_map():
    mapping = {r["id"]: r for r in eng["milestones"]}
    t = p(
        "同一工程逐步增加能力。沿原路线回看支撑区段。联合情形跨越多步时，等相关条件齐备再做整链验证。这里只约定交付与验收。"
    )
    for category, rs in phase_sections():
        t += "<h3>" + e(category) + "</h3>"
        for r in rs:
            k = r["id"]
            m = mapping[k]
            data = dl(
                [
                    ("新增职责", " · ".join(modref(v) for v in m["modules"])),
                    ("交付", e(r["deliver"])),
                    ("判定", e(r["check"])),
                    ("设计核点", jumplist("goal", m["p5"])),
                    ("联合检查", jumplist("case", m["joint"], "验")),
                    ("分段归因", jumplist("part", m["parts"], "分")),
                    ("跨篇接口", jumplist("cross", m["cross"], "接")),
                    ("能力与依据", caplist(r["caps"])),
                    ("8.3A 同题对读", xread.links(r["caps"])),
                ]
            )
            t += block(
                "step-" + k,
                r["title"],
                data + p(stepref(k, True) + "　" + seg((r["spans"] or r["reuse"])[0], "full"), "back"),
                k,
            )
    return section("roadmap", "按学习任务查工程增量", t)


def engineering_page():
    start = head(
        "一笔任务，从提议到独立查证",
        "第一篇　/　纯 C 综合工程设计",
        "设备报告异常，助手查到处置规程，经批准后发出工单。网络断开了。用户想知道有没有建单，系统要用什么事实回答？",
        grid([("职责模块", 18), ("独立设计目标", 5), ("联合情形", 18), ("分段检查", 16)])
        + '<div class="links">'
        + a("#decision", "试一次对账判断 ↓")
        + a("contrast.html#missing", "源码边界与独立补法")
        + a("#p5", "看五项验收")
        + a("#roadmap", "从路线查工程")
        + a("#cross", "第二篇接口")
        + "</div>",
    )
    labels = [
        ("architecture", "系统全貌"),
        ("lifeline", "业务状态与对账"),
        ("modules", "纯 C 模块"),
        ("p5", "五项独立设计"),
        ("protocol", "MCP 互通"),
        ("accept", "联合验收"),
        ("segments", "分段归因"),
        ("roadmap", "各步工程增量"),
        ("cross", "引擎回接"),
        ("subjects", "27 个主题"),
    ]
    out = (
        overview()
        + state_section()
        + module_section()
        + p5_section()
        + protocol()
        + checks_section()
        + part_section()
        + phase_map()
        + cross_section()
        + theme_section()
    )
    return page(
        "纯 C 综合工程设计与验收",
        start,
        (navlinks(labels), out),
        "design",
        a("route.html", "← 学习路线") + a("abilities.html", "能力索引 →"),
    )


def pages():
    result = volume_pages()
    result.update(original.pages(page,head,navlinks,table))
    result["part-1/index.html"] = landing()
    result["part-1/gaps.html"] = dual.gap_page(head,page,navlinks,table,caps,eng,sources)
    result["part-1/contrast.html"] = xread.comparison(page, head, navlinks, grid, caplist)
    result["part-1/engineering.html"] = engineering_page()
    return result


def landing():
    text = head(
        "从 <b>hax</b> 到 <b>ds4</b>",
        "第一篇　/　Agent Harness 与 AI 应用工程",
        "模型看见了结果，工具就一定执行过吗？反过来，动作已经发生，模型却没有收到结果，该怎么查？沿着两个纯 C 项目的真实调用链，分清提议、执行、回填和业务事实。",
        '<div class="links">'
        + a("hax.html#first-read","首读 hax · 100 行 →","primary")
        + a("ds4.html#first-ds4","首读 ds4 · 113 行")
        + a("original.html","原仓实测 · 跟到断点")
        + a("gaps.html","技术缺口")
        + a("#measure","代码量与占比")
        + a("#guides","九仓档案") + "</div>",
    )
    order=list(guides.values())
    side=(navlinks([("both","两仓阅读入口"),("compare-paths","同题对读"),("measure","代码量与占比"),("extension","后续扩展")])
          +a("original.html","原仓测试与应用 →")
          +a("gaps.html","查 112 项能力 →")
          +'<div class="aside-title">旧版查阅</div>'
          +navlinks([("first-project","原首读比较"),("expansion","8.3A · 扩充"),("guides","九仓资料"),("start","原任务入口"),("compare","原范围对照"),("method","版本与计量"),("verify","独立验收")]))
    options = [
        (
            "查任务、先修和首读位置",
            "route.html",
            "24 项主干任务。按目标岗位选择额外分支，看看要增加多少阅读量。",
        ),
        (
            "按能力找依据",
            "abilities.html",
            "查 112 项能力的知识依赖、岗位线索、论文与规范、技术范围和独立验收。",
        ),
        (
            "读工程与验收设计",
            "engineering.html",
            "跟踪同一笔任务，辨认哪些事需要接收流水、真实模型和设备反馈才能证明。",
        ),
        (
            "找第一条调用链",
            "hax.html#first",
            "从 hax 看模型怎样提出工具请求，宿主怎样放行、拒绝、回填和停止。",
        ),
    ]
    intro = (
        '<div class="mini-grid">'
        + "".join("<div><h3>" + a(url, n) + "</h3>" + p(d) + "</div>" for n, url, d in options)
        + "</div>"
    )
    intro += p(
        "先应用后算法。第一篇以独立设计和交付纯 C Agent Harness 为目标。先用受控提议或外部模型与向量接口，第二篇再实现自己的简化推理引擎并接回。",
        "note",
    )
    out = dual.main_intro(table)
    out += '<details class="x-legacy dc-legacy"><summary>查阅原首读比较、8.3A 与原九仓路线</summary>'
    out += xread.entry() + xread.landing(table, grid) + section("start", "按你手上的问题进入", intro) + '</details>'
    t = p(
        "每份指南从一个业务问题进入。下方数字与选段沿用原 8.3 口径。查全目录可从 001 依次看文件依赖。只想先看行动决策时，可直接打开 hax 首读。"
    )
    t += p(
        "优先级反映技术与目标工作的关系。仓内读法看文件编号，跨仓学习顺序请看路线。一次只取需要的实现。",
        "hint",
    )
    chapters = {
        "1.1": "谁决定能不能做",
        "1.2": "根据什么回答，怎样调用外部工具",
        "1.3": "怎样对外服务，怎样确认设备生效",
    }
    for k, n in chapters.items():
        t += "<h3>" + tag(k) + e(n) + '</h3><ol class="index-list books">'
        for g in order:
            if g["group"] != k:
                continue
            i = g["key"]
            path = guide(i)
            amt = g["amount"]
            t += (
                '<li id="book-'
                + i
                + '"><div class="line-head">'
                + a(path, g["name"])
                + span(e(g["mode"]) + "　·　优先级 " + str(g["priority"]), "flag")
                + "</div>"
            )
            t += p(e(g["title"]) + ("。" if i == "09" else "？"), "question")
            t += p(e(g["summary"]["链"]), "compact")
            t += p(
                str(amt["全表"])
                + " 份文件　·　8.2 选定 "
                + str(amt["选定文件"])
                + " 份　·　主读与衔接 "
                + format(amt["首次路径主读与接线"], ",")
                + " 净行",
                "meta",
            )
            t += (
                '<div class="strip">'
                + a(path, "打开指南 →")
                + a(path + "#catalog", "文件目录")
                + a("route.html#repo-" + i, "对应任务")
                + f'<a href="{path}" download="{path}">保存离线页 ↓</a>'
                + "</div></li>"
            )
        t += "</ol>"
    t += p(
        "保存单页后，正文、文件筛选、页内定位和展开功能可离线使用。要从一份指南离线跳到其他章节，请保持整个 docs 目录结构。上游链接和资料原文需要联网。",
        "hint",
    )
    out += section("guides", "九仓资料与离线下载", p("当前只深读 hax 与 ds4。原有九份指南仍可按需打开，其他七仓不列为并行任务。")+a("original.html#method","保存两仓实测页与源码指南 ↓")+t)
    rows = []
    for g in order:
        s = g["stat"]
        n = g["amount"]
        rows.append(
            [
                a(guide(g["key"]) + "#scope", g["name"]),
                str(s[9]) + " / " + str(s[10]),
                s[11],
                f"{s[12]:,}",
                n["主读"],
                n["补读接线"],
                n["按需对照"],
                n["上游测试"],
            ]
        )
    rows.append(["九仓合计", "238 / 201", "4,382", "97,413", "4,964", "579", "1,115", "248"])
    summary = grid(
        [("核心文件", 439), ("8.2 选定文件", 63), ("主干主读与衔接", 5445), ("含所有分支和对照", 6906)]
    )
    summary += p(
        "按业务范围共 439 份生产文件。目录另列 hax 和 Graft 各一份测试文件，共 441 行。ds4 的指定测试与生产代码同文件、分配置计。",
        "hint",
    )
    summary += table(["项目", ".c / .h", "函数", "核心净行", "主读", "衔接", "按需", "测试"], rows)
    summary += p(
        "8.2 选定 63 份文件中的 105 个区段，8.3 为三条完整限定链补看 33 段，另涉及 5 份文件。主读与衔接合计 5,543 行，其中 98 行为按岗启用的定时投递。只取主干的主读与衔接是 5,445 行。全取再加按需和测试对照为 6,906 行。"
    )
    summary += p(a("route.html#cost", "勾选分支，试算阅读量 →"), "links")
    out += section("compare", "原 8.3 阅读量与学习路径", summary)
    method = dl(
        [
            (
                "项目边界",
                "九仓按第一篇业务责任取范围。hax、vdb 与 esp-openclaw-node 阅读完整的限定调用链，设备链只保留已证的模拟边界。其余六仓按问题局部读。ESP-Claw 只作工业设计参照。",
            ),
            (
                "固定版本",
                "每仓沿用 8.2 核过的完整提交，链接直达原文件和行段。版本、平台、入口、宏条件与许可见各指南文末。上游发生变化时重新核对位置。",
            ),
            (
                "代码量",
                "用 Clang 在选定配置下标出条件分支，结合 C 语法树和独立行计数。按物理文件与行号合并，保留头文件实现、函数签名和括号。剔除空行、纯注释、预处理指令、第三方与无关生成内容。类型、声明和宏的阅读负担另列。",
            ),
            (
                "依赖顺序",
                "先看类型、真实调用和数据流，再核回调、状态、生命周期和业务交接。循环关系合读，回看接口和实现。文件号只在本项目内有效。单文件继续按内部符号依赖拆开。",
            ),
            (
                "取读规则",
                "精读看本题的机制。衔接查指定调用链的入口、对象交接和收尾。按需看差异，测试对照查上游意图。暂未选中仍能查依赖。每个区段在学习路线中只首次分配一次。",
            ),
            (
                "未决范围",
                "全仓多配置定义在 janas、ds4 各有两份文件存在语法恢复区。所列自有总量为已识别值。外部 SDK、条件宏和动态绑定还需目标环境验证。文件数和行数都不直接表示质量或耗时。",
            ),
        ]
    )
    out += section("method", "原目录与版本口径", method)
    right = p(
        "顺着源码解释一遍，只是第一步。合上源码独立设计，在同一笔业务上核实宿主动作、幂等执行、对账、断点恢复与真实终态。换一个未见过的任务，记录独立排错和延迟复测结果。"
    )
    right += p(
        "这里提供学习路线、源码指南和工程验收设计。参考实现、历史局部观察和个人达成情况分开记录。缺少独立证据的结果保留 U。",
        "note",
    )
    right += p(
        a("engineering.html#p5", "看五项 P5 目标")
        + "　"
        + a("abilities.html#find", "查能力缺口")
        + "　"
        + a("../record.html", "写一份本地记录")
        + "　"
        + a("../tasks.html", "旧版练习索引"),
        "links",
    )
    return page(
        "第一篇 · Agent Harness 与 AI 应用工程",
        text,
        (side, out + section("verify", "读完以后，怎样确认会了", right)),
        "home",
        a("../index.html", "← 学习手册") + a("hax.html", "先读 hax →"),
    )


if __name__ == "__main__":
    out.mkdir(parents=True, exist_ok=True)
    for path, text in pages().items():
        (base / "docs" / path).write_text(text, "utf-8", newline="\n")
