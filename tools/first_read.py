"""A bounded first reading. Keep the indexed 8.3A sources intact on disk."""
from html import escape
from urllib.parse import quote


def prepare(volume, edits):
    chapters = volume.chapters
    volume.start = edits["steps"]
    volume.alternatives = edits["alternatives"]
    volume.notes = edits["notes"]
    volume.observations = {c["id"]: c for c in edits["comparisons"]}
    for k, note in volume.notes.items():
        t = chapters[k[:2]]["fn"][k]
        if note["question"]:
            t["ask"] = note["question"]
        t["scopeNote"] = note["note"]
        t["related"] = note["links"]
    # Their inherited stars mark a useful entry point. Describe the
    # function's own role instead of attributing the entire group to it.
    delegates = {
        "03f0002": ("委托入口", "保持唤醒与释放"),
        "03f0383": ("拒绝路径", "合成结果"),
        "03f0390": ("呈现与分派", "准备与清理"),
        "03f0073": ("状态观察", "会话尾部分类"),
        "07f0315": ("运行支撑", "缓存分配"),
        "36f1142": ("过期判定", "任务状态更新"),
        "36f6634": ("委托入口", "保存路径检查"),
        "72f0171": ("检索入口", "参数与委托"),
    }
    for k, (note, role) in delegates.items():
        part, = chapters[k[:2]]["fn"][k]["parts"]
        part["note"], part["role"] = note, role
    chapter = chapters["07"]
    formatted, observed = chapter["fn"]["07f0003"]["parts"]
    formatted["role"] = "整理解码结果"
    observed["note"], observed["role"] = "记录回调", "更新历史与共享槽"
    chapter["labels"][observed["topic"]] = "更新历史与轮内结果，信号量通知另看 agent_loop_notify_turn_done"
    for step in volume.start:
        chapters["03"]["fn"][step["key"]]["first"] = True

    # This is a data contract, not a function call. Point to the first
    # executable decode, keeping the original dependency and direction.
    cross = chapters["12"]["fn"]["12f0150"]["call"]
    cross[cross.index(["12f0143", 630, "数据契约"])] = ["12f0143", 637, "数据契约"]
    volume.repos["36"]["via"] = (
        "先查 MCP 能力与批准，再读资料、检索和引用，最后看任务过期和继续。"
        "过期以后谁能接管、旧执行者能否写入，要另外验证。语音与请求计量可单独查。"
    )
    rules = chapters["36"]["groups"]["36-24"]
    chapters["36"]["labels"] = [
        "核对超时、继续与提交的条件，区分任务状态和真实副作用" if x == rules["why"] else x
        for x in chapters["36"]["labels"]
    ]
    rules["why"] = "核对超时、继续与提交的条件，区分任务状态和真实副作用"
    extra = {
        "case-01": ["03f0001", "03f0009"],
        "case-04": ["07f0082"],
        "case-08": ["07f0313", "07f0314"],
        "case-14": ["72f0170"],
    }
    for c in volume.cases:
        if c["id"] == "case-09":
            c["read"] = (
                "分开读会话尾部分类、中止后的配对、任务过期和模型缓存恢复。"
                "要判断下一步能否重发，还需要接收端的业务记录。"
            )
        additions = extra.get(c["id"], [])
        order = additions + c["keys"] if c["id"] == "case-01" else c["keys"] + additions
        c["keys"] = list(dict.fromkeys(order))


def fn_anchors(volume, i):
    local = [k for k in volume.notes if k[:2] == i]
    return list(dict.fromkeys(
        volume.repos[i]["focus"]
        + [v["key"] for v in volume.start + volume.alternatives if v["key"][:2] == i]
        + [k for entry in volume.cases_for[i] for k in entry["keys"] if k[:2] == i]
        + local + [h for k in local for h in volume.notes[k]["links"]]
    ))


def decide(volume):
    others = []
    for item in volume.alternatives:
        k = item["key"]
        i = k[:2]
        f = volume.chapters[i]["fn"][k]
        named = volume.books[i]
        href = named["slug"] + ".html#fn-" + k
        others.append(
            '<li><a href="' + href + '">' + escape(named["name"]) + '</a>　' + escape(item["title"])
            + '<div class="hint"><code>' + escape(f["n"]) + '</code> · 整个函数 ' + str(f["h"])
            + ' 净行</div><p>' + escape(item["value"]) + escape(item["cost"]) + '</p></li>'
        )
    return (
        '<section id="first-project"><div class="eyebrow">首读建议　/　先看宿主如何决定</div>'
        '<h2>从 hax 看一次工具请求</h2>'
        '<p>模型提出“查询温度”。如果宿主禁用了这个工具，为什么会话里依然有一条结果？'
        '沿着同一个调用号，读出模型提议、宿主决定和结果回填。先读 3 个 C 文件里的 5 处实现，共 100 净行。</p>'
        '<p class="links"><a class="primary" href="hax.html#first-read">打开五处源码 →</a>'
        '<a href="contrast.html#case-01">比较五种行动循环</a>'
        '<a href="abilities.html#T-09">查行动闭环的依据</a></p>'
        '<details class="x-key"><summary>为什么从这里开始？九个项目分别适合查什么？</summary>'
        '<p>以能解释一次受控行动为目标，先看关键决定是否容易找到、要同时跟多少状态、能否设计反例，以及后面可复用什么。'
        '下列行数仅描述单个入口。不同函数承担的职责不同，不能按长度评定工程质量。</p>'
        '<ol class="x-choice">' + "".join(others) + '</ol></details></section>'
    )


def first_read(volume):
    chapter = volume.chapters["03"]
    steps = []
    for step in volume.start:
        k = step["key"]
        t = chapter["fn"][k]
        file = chapter["files"][t["f"]]
        path = file["p"]
        line_range = f'L{step["a"]}–{step["b"]}'
        url = (f'https://github.com/{chapter["repo"]}/blob/{chapter["sha"]}/'
               f'{quote(path)}#L{step["a"]}-L{step["b"]}')
        steps.append(
            '<li><h3>' + escape(step["title"]) + '</h3>'
            '<a href="#study-' + k + '"><code>' + escape(t["n"]) + '</code></a>'
            '<div class="x-place">' + t["f"] + ' · ' + escape(path)
            + '　<a href="' + url + '">' + line_range + ' ↗</a>　' + str(step["lines"]) + ' 净行</div>'
            '<p>' + escape(step["focus"]) + escape(step["limit"]) + '</p></li>'
        )
    return (
        '<section id="first-read"><div class="eyebrow">首读　/　hax　·　3 个文件　·　100 净行</div>'
        '<h2>工具被禁用了，为什么仍有结果？</h2>'
        '<p>假设模型提出一次只读的温度查询。先把模型返回的条目当作已知输入，'
        '看宿主如何接收、决定和回填。静读不需要接入模型、配置密钥或连接开发板。</p>'
        '<p class="hint">点函数名看指南，点行号看固定版本的源码。按依赖自底向上读，文件号沿用扩充目录。'
        '最后一处只取活动轮中的一段。</p>'
        '<ol class="x-path">' + "".join(steps) + '</ol>'
        '<p class="note"><strong>合上源码试一试。</strong> 画出禁用工具时的一轮。'
        '指出哪一处不再调用工具、哪一处仍会写回结果，以及下一轮凭什么知道结果对应哪次请求。'
        '如果工具已经执行却丢失回执，需要向谁核实？</p>'
        '<details class="x-key"><summary>怎样补全这条链？100 行与原选段有什么关系？</summary>'
        '<p>上述 100 行含 68 行原选段、23 行衔接和 9 行扩充。五个函数完整计 215 净行。'
        '第一遍暂时把钩子、模型输入、通知和持久化当作接口，保留进一步查证的入口。</p>'
        '<p>回到 <a href="#study-03f0001">loop_run_active</a>。先补 L417–453 的取消、暂停与继续，再看 L250–377。'
        'L263 的轮数限制何时生效，L334 为什么回退轮号，是否还需要另算重试预算？</p>'
        '<p>本仓旧实验只在固定响应与禁用读取的条件下观察到没有实际打开文件并回填拒绝。'
        '相同的会话记录可能对应未发送或已经生效但回执丢失。业务提交次数须另查接收方记录。</p>'
        '<p>新号 228、230、238 对应原号 <a href="#f106">106</a>、<a href="#f107">107</a>、'
        '<a href="#f117">117</a>。原选段和完整目录均保留。</p></details>'
        '<div class="links"><a href="route.html#step-01">第一项任务</a>'
        '<a href="abilities.html#T-02">回填的依据</a><a href="abilities.html#T-07">行动和停止</a>'
        '<a href="contrast.html#case-09">中断后能否重发</a></div></section>'
    )
