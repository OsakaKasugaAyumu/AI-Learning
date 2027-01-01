"""8.3A. Source locators and reading notes only. No upstream C bodies or private records."""
import json
import re
from pathlib import Path
from html import escape
import dual
from first_read import decide, fn_anchors, first_read, prepare

ROOT = Path(__file__).resolve().parents[1] / "content" / "part-1a"


def read(slug):
    return json.loads((ROOT / (slug + ".json")).read_text("utf-8"))


def e(txt):
    return escape(str(txt), quote=True)


def a(href, text):
    return '<a href="' + e(href) + '">' + e(text) + "</a>"


def fmt(n):
    return f"{n:,}"


def attributes(data):
    # A text-only template keeps each saved guide self-contained. No code evaluation.
    return escape(json.dumps(data, ensure_ascii=False, separators=(",", ":")), quote=False)


class Expansion:
    def __init__(self, books, skills, refs):
        self.data = read("index")
        self.books = books
        self.skills = skills
        self.refs = refs
        self.chapters = {i: read(b["slug"]) for i, b in books.items()}
        self.repos = self.data["repos"]
        self.cases = self.data["cases"]
        prepare(self, read("reading"))
        self.num = {i: v["counts"] for i, v in self.repos.items()}
        self.cases_for = {
            i: [c for c in self.cases if any(k[:2] == i for k in c["keys"])] for i in books
        }

    def fnlink(self, k, inline=False):
        i = k[:2]
        d = self.chapters[i]
        b = self.books[i]
        f = d["fn"][k]
        no = f["f"]
        href = ("" if inline else b["slug"] + ".html") + "#fn-" + k
        return a(href, ("" if inline else b["name"] + "　") + no + " · " + f["n"])

    def links(self, ids, prefix="contrast.html"):
        return "　".join(
            a(prefix + "#" + x["id"], x["title"]) for x in self.cases if set(x["caps"]) & set(ids)
        )

    def by_cap(self, cap):
        links = []
        for i, d in self.chapters.items():
            if cap in d["evidence"]:
                q = d["evidence"][cap]
                links.append(a(self.books[i]["slug"] + ".html#skill-" + cap,
                               self.books[i]["name"] + " · " + q[4]))
        return "　".join(links) or "保留独立补法，暂无本轮源码入口。"

    def topic(self, cap):
        return self.data["learn"][cap]["topic"] or "按工程推导、技术先修或个人目标查证"

    def hero(self, k, grid):
        m = self.num[k]
        return grid([("不去重8.2版本 · 净行", m["本次净行"]), ("扩充范围文件", m["新版"]),
                     ("原业务净行", m["旧业务"]), ("原主读与衔接", m["旧主读及衔接"])])

    def entry(self):
        return decide(self)

    def first(self, k):
        return first_read(self) if k == "03" else ""

    def comparison_notes(self, case):
        note = self.observations[case["id"]]
        return ('<p class="x-boundary"><b>读到哪里</b>　' + e(note["take"])
                + '</p><p class="hint">交叉核对　' + e(note["check"]) + '</p>')

    def focus(self, k):
        d = self.repos[k]
        return (
            '<section id="focus"><div class="eyebrow">8.3A　/　带着一个问题读</div><h2>' + e(d["title"])
            + "</h2><p>" + e(d["via"]) + '</p><div class="x-focus">'
            + "".join(self.fnlink(fn, True) for fn in d["focus"])
            + '</div><p class="note">' + e(d["bound"])
            + '</p><div class="links">' + a("#expanded", "查阅本篇所有保留实现 ↓")
            + a("#side-by-side", "按问题对读") + a("#scope-diff", "新旧用量与口径")
            + "</div></section>"
        )

    def contrast_for(self, i):
        out = '<section id="side-by-side"><h2>同题不同写法</h2><p>先说明这份实现负责哪一步，再换一种实现，比较接口、状态归属、失败处理和可验证性。</p>'
        for c in self.cases_for[i]:
            out += (
                '<details class="x-compare"><summary>' + e(c["title"]) + "</summary><p>" + e(c["read"])
                + '</p><div class="x-focus">' + "".join(self.fnlink(k, k[:2] == i) for k in c["keys"])
                + '</div>' + self.comparison_notes(c) + '<p class="note">独立验证　' + e(c["tryit"]) + "</p></details>"
            )
        return out + '<p class="links">' + a("contrast.html", "查 21 个对读问题和独立补法 →") + "</p></section>"

    def difference(self, i, table):
        m = self.num[i]
        b = self.books[i]["amount"]
        chosen = b["主读"] + b["按需对照"] + b["上游测试"]
        stats = [
            ["全部业务逻辑代码", m["旧目录"], fmt(m["旧业务"]), "原业务配置，另列指定测试"],
            ["8.2 选定代码", m["原选定"], fmt(chosen), "主读、按需和测试，不含后补衔接"],
            ["不去重8.2版本", m["新版"], fmt(m["本次净行"]), "第一篇跨条件并集，保留本仓实现"],
        ]
        if i in dual.books:
            selected=dual.books[i]
            stats.insert(0,["8.3C 深度研究版",selected["files"],fmt(selected["net"]),"本轮功能组，计入含选读实现的文件"])
        main = (
            '<section id="scope-diff"><h2>新旧范围差在哪里</h2>' + table(["查看范围", "文件", "净行", "计算对象"], stats)
            + '<p>原 8.2 主读 ' + fmt(b["主读"]) + " 行，按需 " + fmt(b["按需对照"]) + " 行，测试 "
            + fmt(b["上游测试"]) + " 行。8.3 后补衔接 " + fmt(b["补读接线"]) + " 行。常用的主读与衔接口径为 "
            + fmt(m["旧主读及衔接"]) + " 行，扩充后比它多 " + fmt(m["比主读多"]) + " 行。</p>"
            + '<p>按同一物理地址核对，8.3A 扩充与原业务共有 ' + fmt(m["旧业务相交"]) + " 行，扩充另取 "
            + fmt(m["新于旧业务"]) + " 行，原版独有 " + fmt(m["旧业务未取"]) + " 行。"
            + f'8.3A 扩充共 {m["含函数"]} 份实现文件、{m["仅查接口"]} 份接口文件。'
            + f'静态条件下可见 {fmt(m["旧配置扩至新文件"])} 行，另 {fmt(m["跨分支补读"])} 行涉及其他分支或待核条件。</p>'
        )
        if i == "13":
            main += "<p>单线程配置 294 行，并行配置 324 行。逐物理行合并互斥路径后为 325 行。单次构建不会同时走完全部分支。</p>"
        if i == "03":
            main += "<p>curl 版本判定按 7.87 的静态条件查阅，并对照 7.69、7.70。实际外部环境未核。</p>"
        if i == "34":
            main += "<p>原 330 行用于观察服务入口。现在可从宿主到服务端对读两条大分支。模型内部算子、性能内核和权重计算留给第二篇。</p>"
        main += (
            '<p class="hint">以下星级行数为 8.3A 扩充总量。要查看当前选读中各星级的净行，请在上方按星级筛选。</p><div class="x-stars">' + "".join('<span>' + str(j) + ' 星　<b>' + fmt(m[f"{j}星"]) + ' 行</b></span>' for j in range(5, 0, -1))
            + '</div><p class="hint">分星按区段计行，函数按其最高等级定位。单个项目每个有效地址计一次。只统计自有 C 函数定义，含头文件实现、签名与括号，剔除空行、纯注释、预处理指令。接口可为 0 行。静态可见不保证构建或运行成功。</p>'
            + '<p class="hint">原文件号和历史书签仍可打开。各范围沿用相同目录号。原目录独有部分保留原条件与用途，未给本篇范围外的内容补星。</p>'
            + '<div class="links">' + a("#source-reader", "返回范围筛选") + a("#catalog", "原编号与 8.2 选段")
            + a("index.html#expansion", "九仓对比") + "</div></section>"
        )
        return main

    def reader(self, i):
        d = self.chapters[i]
        b = self.books[i]
        info = self.num[i]
        allcaps = {cc for f in d["fn"].values() for p in f["parts"] for cc in p["c"]}
        for row in d["files"].values():
            for r in row.get("ranges", []):
                allcaps.update(r[6] + r[7])
        allcaps.update(d["evidence"])
        # Preserve graph prerequisites and references locally, even when the related
        # capability has no direct implementation in this repository.
        chosen = {c: {**self.skills[c], **self.data["learn"][c]} for c in self.skills if c in allcaps}
        meta = dict(caps=chosen, titles={c: v["title"] for c, v in self.skills.items()},
                    refs={s: self.refs[s] for s in sorted({s for v in chosen.values() for s in v["sources"]})},
                    courses=self.data["courses"], count=info)
        opts = "".join(f'<option value="{c}">{c}　{e(v["title"])}</option>' for c, v in chosen.items())
        opts2 = "".join('<option value="' + k + '">' + e(v["title"]) + "</option>" for k, v in d["groups"].items())
        extra=dual.deep_meta(i)
        anchors = ["expanded", "selected82", "original", *("skill-" + v for v in chosen)]
        if extra:
            meta['deep']=extra
            anchors+=['deep']+['read-'+k for k in extra['topics']]
            anchors+=['study-'+k for v in extra['topics'].values() for k in v['keys']]
            anchors+=['chosen-'+item[0] for item in dual.books[i]['byFile']]
            anchors+=['fn-'+k for k in extra['cuts'] if k not in fn_anchors(self,i)]
        anchors += ["fn-" + k for k in fn_anchors(self, i)]
        buttons = "".join(
            f'<button type="button" data-view="{j}" aria-pressed="{str(j==0 and not extra).lower()}">{s}</button>'
            for j, s in enumerate(("全部业务逻辑代码", "8.2 选定代码", "不去重8.2版本"))
        )
        if extra:
            buttons='<button type="button" data-view="3" aria-pressed="true">8.3C 深度研究版</button>'+buttons
        return (
            '<section id="source-reader"><div class="eyebrow">文件与函数　/　自底向上</div><h2>选一个阅读范围</h2>'
            '<p class="hint">各范围共用扩充目录编号。“全部业务逻辑代码”指原业务配置，和全仓 C 实现的分母不同。点文件看依赖，再点函数看源码区段、判断理由和独立验收。旧号可回查原页内容。</p>'
            '<div class="x-targets">' + "".join('<span id="' + t + '"></span>' for t in anchors) + "</div>"
            '<div id="xbar"><div role="group" aria-label="阅读范围" class="x-views">' + buttons + '</div>'
            '<div class="x-filters"><label class="x-search">函数搜索<input type="search" id="xquery" autocomplete="off" placeholder="函数名、路径或技术" aria-describedby="xsearch-help"></label>'
            '<label>星级<select id="xstar"><option value="">全部星级</option><option value="5">五星</option>'
            '<option value="4+">四星及以上</option><option value="4">四星</option><option value="3+">三星及以上</option>'
            '<option value="3">三星</option><option value="2">二星</option><option value="1">一星</option></select></label>'
            '<label>知识点<select id="xcap"><option value="">全部知识点</option>' + opts + '</select></label>'
            '<label id="xrel-wrap" hidden>原关联<select id="xrelation">'
            '<option value="both">原目标与相邻对照</option><option value="target">只看原目标</option>'
            '<option value="near">只看相邻对照</option></select></label>'
            '<label>业务职责<select id="xgroup"><option value="">全部职责</option>' + opts2 + '</select></label>' + (dual.deep_ui(i) if extra else '') + '</div>'
            '<p class="hint" id="xsearch-help">用空格组合条件。精确查函数时，在名称前加 <code>=</code>。切换范围会保留关键词、星级和知识点。</p>'
            '<div class="x-mini"><button type="button" id="xreset">清除筛选</button>'
            '<button type="button" id="xfold">收起文件</button><button id="xback" type="button" hidden>返回刚才的位置</button>'
            + a("#scope-diff", "新旧差异") + a("#catalog", "查旧号") + '</div></div>'
            '<div id="xcounts" role="status" aria-live="polite"></div>'
            '<div id="xguide"></div>'
            '<details class="x-key"><summary>怎样看星级、净行和证据</summary>'
            '<p>五星标出理解关键行为的入口，四星守住正确性、边界或恢复，三星提供必要支撑或专项实现，二星用于适配，一星辅助查阅。等级由职责、决策点及源码特征判断，和行数、项目名气、招聘频率或实测通过率无关。</p>'
            '<p>星级筛选到区段，同一函数可有不同等级。8.2 选定代码按知识点精确计原目标和相邻对照的物理行。其余范围按职责主题、原有定位或相邻辨析查相关实现。筛星后只计有星的实现，测试和纯接口另列。</p>'
            '<p>交付主干、岗位深化和专项的先修见每段末尾。岗位线索取自 2026 年 12 月 28 日京沪 72 个历史样本，不代表当前招聘。U 表示证据不足。未跑通、未获真实反馈或本人尚未复验的项目保留边界。</p>'
            '<p>同一文件中先读下层函数。编号是新目录中的固定位置，筛选时自然会跳号。追到循环，先约定双方输入、生命周期和出错责任，再回看实际回调。依赖中的调用位置是静态线索。</p></details>'
            '<div id="xlist"></div><p class="links">' + a("#source-reader", "返回阅读范围 ↑")
            + a("#side-by-side", "同题对读 ↓") + '</p><noscript>交互目录需要在浏览器启用本地脚本。下方保留原始完整目录和区段。</noscript>'
            + '<template id="xdata">' + attributes(dict(**d, **meta)) + '</template></section>'
        )
    def comparison(self, page, head, navlinks, grid, caplist):
        intro = head(
            "同一道题，九种实现里查什么",
            "第一篇　/　同题对读与工程边界",
            "对方已经创建工单，客户端却没有收到回复。再试一次会怎样？从发送键、消息去重、失败记忆和接收端流水查起。它们分别能证明什么？",
            '<div class="links">' + a("#case-08", "从幂等与对账开始 ↓")
            + a("#case-01", "按问题逐项查") + a("#missing", "四项独立补法") + a("#future", "后续采用范围") + "</div>",
        )
        side = navlinks([("use", "怎样比较")] + [(x["id"], x["id"][-2:] + " " + x["title"]) for x in self.cases]
                        + [("missing", "独立补法"), ("future", "后续采用")])
        body = (
            '<section id="use"><h2>把输入、决定和真实结果放在一起</h2>'
            '<p>入口按问题排列，点击名称会展开该项目的具体函数。先辨认每个实现的位置，再按相同任务比较资源、错误路径和恢复代价。一次可只看一段，随后用同一尝试标识追到最终结果。</p>'
            '<p class="note">从已有代码找到思路之后，需要合上源码自行实现，再由独立证据判断。这里的对照和验收均为设计建议。按题保留重复机制，不给整仓评等级。</p></section>'
        )
        for x in self.cases:
            body += (
                '<section class="x-case" id="' + x["id"] + '"><div class="eyebrow">问题　' + x["id"][-2:]
                + "</div><h2>" + e(x["title"]) + "</h2><p>" + e(x["read"]) + '</p><div class="x-focus">'
                + "".join(self.fnlink(k) for k in x["keys"]) + '</div>' + self.comparison_notes(x)
                + '<p class="note">独立验证　' + e(x["tryit"])
                + '</p><div class="hint">相关问题　' + caplist(x["caps"]) + '</div><div class="links">'
                + "　".join(a("engineering.html#step-" + s, "工程 " + s) for s in dict.fromkeys(self.skills[u]["step"] for u in x["caps"]))
                + a("#use", "回到开头") + "</div></section>"
            )
        body += """
<section id="missing"><h2>四项须自行补齐的证据</h2>
<p>在一个请求上同时核对允许的动作、实际提交、终态和对用户的回答。能读取源码后仍需独立设计和验证这四项。</p>
<dl>
<div><dt><a href="abilities.html#G-02">G-02　分层真值</a></dt><dd>分别记录模型提议、执行器决定、外部结果和最终回答。让其中一层故意与另外几层冲突，独立检查判定器能否发现。</dd></div>
<div><dt><a href="abilities.html#S-03">S-03　业务幂等</a></dt><dd>约束业务键、主体和内容，接收端原子记录结果。并发重复、丢回执、重启、同键不同参数都要查实际提交。</dd></div>
<div><dt><a href="abilities.html#S-04">S-04　未知与对账</a></dt><dd>独立读接收端流水。未知先查证，查不清就保留未知或转人工。分别记录补偿和原动作，不反复盲写。</dd></div>
<div><dt><a href="abilities.html#R-08">R-08　证据集齐</a></dt><dd>在召回前给出必要事实、替代来源和访问范围。核每组证据，条件不足时要求澄清、拒答或转交。</dd></div>
</dl>
<p>交付主干的 <a href="abilities.html#E-01">数据来源、标注与评测隔离</a> 和 <a href="abilities.html#J-02">访谈、现场交付与复盘</a> 仍缺证据。三项新增的静态线索是 <a href="#case-20">语音转写、语音反馈和多模态输入</a>。应用边界可读，真实识别效果、实机和个人掌握仍待验。</p>
<p>总计 112 项。原研究中 61 项局部支持、32 项原理可迁移、4 项限定缺口、15 项证据不足。本轮从最后 15 项中找到上述 3 项的局部源码，保留 12 项尚无对应依据。来源和观察可从<a href="abilities.html#find">能力索引</a>逐项查回。</p>
</section>
<section id="future"><h2>后续怎样采用</h2>
<p>这是后续阶段的设计依据。样章、教材制作和个人试学尚未开始。</p>
<dl>
<div><dt>8.4　样章验证</dt><dd>先用 hax 的 <a href="#case-02">分片接收</a>和<a href="#case-01">行动循环</a>验证文件顺序。分别记录原路径和新增对读的理解障碍、提示、独立修改和时间。保留首次、补缺和前序之后的新增投入。</dd></div>
<div><dt>8.5　第一篇建设</dt><dd>同一能力保留各仓不同实现，核明输入、权限、时序、状态与失败恢复。设计自己的纯 C 接口，记录选择及舍弃理由。额外阅读和重复知识的投入分开，覆盖范围不等于必读工时。</dd></div>
<div><dt>8.6　模型接口</dt><dd>把请求、停止、流式交付与用量带到第二篇。后端替换后重验<a href="#case-21">应用约定</a>。推理数值与模型内部另行验收。</dd></div>
<div><dt>8.7　联验</dt><dd>沿同一业务键核<a href="engineering.html#p5">五项独立设计</a>与<a href="engineering.html#accept">18 种情形</a>，区分回放、真实模型、异源协议端、模拟与实机。再换题、延迟复验和独立交付。</dd></div>
</dl></section>"""
        return page("同题对读与独立验收", intro, (side, body), "contrast",
                    a("index.html#guides", "← 九份指南") + a("engineering.html#p5", "五项独立设计 →"))

    def landing(self, table, grid):
        rows = []
        for i, b in self.books.items():
            d = self.num[i]
            rows.append([a(b["slug"] + ".html#expanded", b["name"]), fmt(d["旧业务"]), fmt(d["旧主读及衔接"]),
                         fmt(d["本次净行"]), fmt(d["新版"]), fmt(d["函数"])])
        rows += [["合计"] + [fmt(sum(m[k] for m in self.num.values())) for k in ("旧业务", "旧主读及衔接", "本次净行", "新版", "函数")]]
        return (
            '<section id="expansion"><div class="eyebrow">8.3A　/　三种阅读范围</div><h2>不去重8.2版本</h2>'
            '<p>现在能在每个项目里独立追踪同一种职责。选项目打开扩充范围，用星级、知识点和函数名定位到需要的区段。读到跨篇调用时，先看请求、状态、结果与出错约定。</p>'
            '<div class="links">' + a("contrast.html", "按 21 个问题对读 →") + a("ds4.html#expanded", "看 ds4 的宿主与服务")
            + a("contrast.html#missing", "查仍需独立实现的能力") + '</div>'
            + table(["项目", "原业务净行", "原主读与衔接", "扩充净行", "扩充文件", "函数"], rows)
            + '<p class="hint">每仓各计。原业务与本轮共有 96,069 行，本轮增加 122,016 行，原口径独有 1,344 行。原主读与衔接逐行保留。扩充的 218,085 行含 212,264 行静态条件可见、5,821 行其他分支或待核条件。文件中有 507 份接口只查声明、类型或宏。</p>'
            '<p>在每份指南里，“全部业务逻辑代码”保留原 441 份文件，“8.2 选定代码”保留原 63 份文件和 105 个区段，“不去重8.2版本”按第一篇业务职责重新划定。切换只改变显示范围，共用新编号，历史书签仍可查。</p>'
            '<p class="note">星级用于辨认每段在当前职责中的重要性。工程质量、实证和学习者能否独立交付需分开验证。范围扩大不代表这些代码都要按同一深度学习。</p></section>'
        )
