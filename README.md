# AI Learning · 纯 C 学 AI

## [第一篇最终版 · 用 ds4 读懂 Agent →](https://osakakasugaayumu.github.io/AI-Learning/part-1-final/)

四个工具调用看起来都收齐了，流里却少了最后的结束标记。文件会被写入吗？从 **[四个函数 · 144 个有效净行](https://osakakasugaayumu.github.io/AI-Learning/part-1-final/source.html#first)** 开始，对照 [上游脚本的成功与拒绝用例](https://osakakasugaayumu.github.io/AI-Learning/part-1-final/lab.html#api)，看纯 C 宿主如何决定是否行动。

| 阅读目的 | 独立入口 |
| --- | --- |
| 按问题理解 Agent Harness 与 AI 应用工程 | [60 个业务主题与计量口径](https://osakakasugaayumu.github.io/AI-Learning/part-1-final/map.html) |
| 按依赖读文件、函数与星级区段 | [从底向上源码阅读指南](https://osakakasugaayumu.github.io/AI-Learning/part-1-final/source.html) |
| 对照原仓程序、命中行与断点 | [原仓验证](https://osakakasugaayumu.github.io/AI-Learning/part-1-final/lab.html) |
| 查哪些能力还需独立补足 | [112 项能力与缺口](https://osakakasugaayumu.github.io/AI-Learning/part-1-final/skills.html) · [五个 P5 目标与联合验收](https://osakakasugaayumu.github.io/AI-Learning/part-1-final/verify.html) |

固定 [antirez/ds4 · 18495dcc](https://github.com/antirez/ds4/tree/18495dccf94a1f15c5e3442437dcfc01f1649859)，2027 年 1 月 1 日核对。第一篇深入 Agent、工具调用与模型服务。涉及引擎时只读应用接口和控制逻辑，模型内部算法留到第二篇。33 份文件、1,601 个定义、1,729 段，共 **37,929 净行**。占当前版本 54 份自有产品 C 文件和头文件的 144,867 个函数净行的 **26.18%**。全星级可查，目录总量不代表首次投入。

原版 C 程序连接本地模型替身，12 个响应情形和 1 个交互情形通过。真实模型、实机、跨进程业务恢复和本人独立验收仍待验证。本站给出固定源码链接与学习定位，具体代码和许可由上游维护。

<details>
<summary>往期版本 · 双仓、九仓与旧版实测</summary>

## [第一篇 · 从 hax 到 ds4，读懂一次 Agent 行动 →](https://osakakasugaayumu.github.io/AI-Learning/part-1/)

**[先读 hax 的 100 行](https://osakakasugaayumu.github.io/AI-Learning/part-1/hax.html#first-read)**　·　**[再看 ds4 的 113 行](https://osakakasugaayumu.github.io/AI-Learning/part-1/ds4.html#first-ds4)**　·　**[两仓技术缺口](https://osakakasugaayumu.github.io/AI-Learning/part-1/gaps.html)**

**[8.3D · 原仓测试与应用 →](https://osakakasugaayumu.github.io/AI-Learning/part-1/original.html)**　·　[跟跑 hax](https://osakakasugaayumu.github.io/AI-Learning/part-1/hax-original.html#build)　·　[跟跑 ds4 前端](https://osakakasugaayumu.github.io/AI-Learning/part-1/ds4-original.html#build)

- **先看一个真实断点。** 沿 [H04 工具拒绝](https://osakakasugaayumu.github.io/AI-Learning/part-1/hax-original.html#case-H04) 或 [D03 观察构造失败](https://osakakasugaayumu.github.io/AI-Learning/part-1/ds4-original.html#case-D03)，从原测试查到 C 实现。32 组功能中，30 组停在目标业务函数。其余两组单列依赖和局限。
- **再跑原程序。** hax 有 [7 份交互回放](https://osakakasugaayumu.github.io/AI-Learning/part-1/hax-original.html#replay)和 [15 种 HTTP 情形](https://osakakasugaayumu.github.io/AI-Learning/part-1/hax-original.html#http)。ds4 已核 CPU 前端，正式 Agent 与模型服务仍[缺兼容权重](https://osakakasugaayumu.github.io/AI-Learning/part-1/ds4-original.html#model)。两仓未完成真实模型联调。
- **查到行号。** 在 [hax](https://osakakasugaayumu.github.io/AI-Learning/part-1/hax-original.html#lines) 或 [ds4](https://osakakasugaayumu.github.io/AI-Learning/part-1/ds4-original.html#lines) 输入函数名，查看正计数、零计数和无计数位置。联合测试中，1,028 个选读函数有 817 个至少一行命中。另查[计量边界](https://osakakasugaayumu.github.io/AI-Learning/part-1/original.html#numbers)和[18 种情形](https://osakakasugaayumu.github.io/AI-Learning/part-1/original.html#joint)。

工具被禁用，模型却收到了一条结果。工具执行完毕，模型却没有看到结果。沿着这两种情形，分别核对模型提议、宿主决定、实际动作和会话记录。

| 选读项目 | 功能 | 文件 | 函数 | 选读净行 / 自有 C 实现 | 占比 | 选读物理行 / 全语言源码及构建 | 占比 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| [hax](https://osakakasugaayumu.github.io/AI-Learning/part-1/hax.html#features) | 14 | 37 | 421 | 7,433 / 36,905 | 20.14% | 8,261 / 120,870 | 6.83% |
| [ds4](https://osakakasugaayumu.github.io/AI-Learning/part-1/ds4.html#features) | 18 | 8 | 607 | 14,492 / 143,631 | 10.09% | 15,304 / 509,801 | 3.00% |
| **合计** | **32** | **45** | **1,028** | **21,925 / 180,536** | **12.14%** | **23,565 / 630,671** | **3.74%** |

- **[hax · 运行时与工具循环](https://osakakasugaayumu.github.io/AI-Learning/part-1/hax.html#deep)**　从[拒绝与回填](https://osakakasugaayumu.github.io/AI-Learning/part-1/hax.html#feature-H04)进入会话恢复、流式接收、参数装配、重试与上下文管理。
- **[ds4 · 原生 Agent 与服务端](https://osakakasugaayumu.github.io/AI-Learning/part-1/ds4.html#deep)**　从[工具执行与记录提交](https://osakakasugaayumu.github.io/AI-Learning/part-1/ds4.html#feature-D03)进入容量检查、服务队列、并发取消、流式交付与续接。模型数值内核留给第二篇。
- **[同题对读](https://osakakasugaayumu.github.io/AI-Learning/part-1/#compare-paths)**　选中功能可查固定源码、前置、状态变化、限制和独立验收。两个项目各自的起步、深读与对照范围分别计量。首读已含在起步范围。
- **[完整统计口径](https://osakakasugaayumu.github.io/AI-Learning/part-1/#measure)**　自有 C 实现按归入自有产品文件的有效函数行计，含头文件实现和文件内的条件测试。ds4 的 7,209 行专用测试分支和另计的 416 行正向钩子均不与深读选段相交。同仓同一物理地址只计一次。全语言统计另按实际跨度计算，含注释、测试、第三方和构建文件。可查 [hax 逐文件明细](https://osakakasugaayumu.github.io/AI-Learning/part-1/hax.html#ledger)和 [ds4 逐文件明细](https://osakakasugaayumu.github.io/AI-Learning/part-1/ds4.html#ledger)。
- **[112 项能力对照](https://osakakasugaayumu.github.io/AI-Learning/part-1/gaps.html#coverage)**　区分直接机制、可借鉴内容、仍需独立补足和待核证据。保留[五项独立设计目标](https://osakakasugaayumu.github.io/AI-Learning/part-1/gaps.html#goals)与[18 种联合情形](https://osakakasugaayumu.github.io/AI-Learning/part-1/gaps.html#scenarios)。源码阅读和本人掌握分别验收。

两份指南默认打开 **8.3C 深度研究版**。可按功能组、阅读层次、星级、知识点和函数名筛选。试试在 ds4 输入 <code>=worker_run_turn</code>，核对 10 个区段、601 净行。固定版本为 [hax 8db3f4b](https://github.com/OleksandrChekhovskyi/hax/tree/8db3f4b5c649092c39d36f35943253e091872526) 和 [ds4 f2593ef](https://github.com/antirez/ds4/tree/f2593ef876c0bdbd4456b4fcf98004f261edec6b)。

<details>
<summary>以前的九仓资料、阅读范围和入口</summary>

**[8.3A · 不去重8.2版本与新旧代码量对照 →](https://osakakasugaayumu.github.io/AI-Learning/part-1/#expansion)　·　[按 21 个问题对读](https://osakakasugaayumu.github.io/AI-Learning/part-1/contrast.html)**

**[九份源码阅读指南](https://osakakasugaayumu.github.io/AI-Learning/part-1/#guides)　·　[阶梯学习路线](https://osakakasugaayumu.github.io/AI-Learning/part-1/route.html)　·　[纯 C 综合工程与验收](https://osakakasugaayumu.github.io/AI-Learning/part-1/engineering.html)　·　[112 项能力索引](https://osakakasugaayumu.github.io/AI-Learning/part-1/abilities.html)**

先从一条只读查询开始。模型提出调用，宿主判断权限，工具返回结果。如果一笔工单没有回执，怎样核实它是否真的提交？试试[五种对账判断](https://osakakasugaayumu.github.io/AI-Learning/part-1/engineering.html#decision)。

| 问题 | 从底向上读源码 |
| --- | --- |
| 一轮行动怎样结束，工具结果如何回填 | [hax](https://osakakasugaayumu.github.io/AI-Learning/part-1/hax.html) · [openvelaAgent](https://osakakasugaayumu.github.io/AI-Learning/part-1/openvela-agent.html) · [TClaw](https://osakakasugaayumu.github.io/AI-Learning/part-1/tclaw.html) |
| 知识如何更新、检索、重排与引用，MCP 怎样互通 | [vdb](https://osakakasugaayumu.github.io/AI-Learning/part-1/vdb.html) · [sqlite-memory](https://osakakasugaayumu.github.io/AI-Learning/part-1/sqlite-memory.html) · [Graft](https://osakakasugaayumu.github.io/AI-Learning/part-1/graft.html) · [janas](https://osakakasugaayumu.github.io/AI-Learning/part-1/janas.html) |
| 请求如何进出服务，设备动作如何查证 | [ds4](https://osakakasugaayumu.github.io/AI-Learning/part-1/ds4.html) · [esp-openclaw-node](https://osakakasugaayumu.github.io/AI-Learning/part-1/esp-openclaw-node.html) |

九份指南原有三种方式均可查阅。 **全部业务逻辑代码** 保留旧业务配置的 441 份文件和 97,413 净行。**8.2 选定代码** 保留原 63 份文件的 105 个区段。**不去重8.2版本** 独立保留各仓第一篇实现，1,127 份文件中 620 份含选读实现，507 份查接口。9,507 个函数分为 9,597 个区段，共 218,085 行。其中静态条件可见 212,264 行，另计其他分支或待核条件 5,821 行。

试着从 [ds4 的行动循环](https://osakakasugaayumu.github.io/AI-Learning/part-1/ds4.html#expanded) 搜索 `worker_run_turn`。打开函数能看到 10 段决策、601 净行和依赖。也可以按星级、知识点和职责筛选。输入 `=worker_run_turn` 可精确查函数。8.2 选定代码按原定位区分目标和相邻对照，扩充范围保留同题实现。星级表示区段对第一篇的技术重要性。查看[独立补法与未决边界](https://osakakasugaayumu.github.io/AI-Learning/part-1/contrast.html#missing)。

三种历史范围使用同一套扩充目录编号，原目录和旧链接可独立查阅。原主读 4,964 行及后补衔接 579 行均已保留。不同项目的相同技术分别计量，同一项目按文件和物理行查重。可在[第一篇入口](https://osakakasugaayumu.github.io/AI-Learning/part-1/)保存单份离线 HTML。外部源码需要联网。工程页提供设计与验收条件，实际结果和个人掌握另行验证。

</details>

</details>

## 学习手册与原有练习

[打开学习手册](https://osakakasugaayumu.github.io/AI-Learning/)　·　[从第一张任务卡开始](https://osakakasugaayumu.github.io/AI-Learning/tasks/01.html)　·　[写一份本地记录](https://osakakasugaayumu.github.io/AI-Learning/record.html)

用户问“现在温度多少”，桌上有两台温度计，模型建议直接查 A。程序该怎么做？

第一题只需要纸笔。先把模型的提议、程序的决定和设备实际返回的结果分开。之后用 C 实现工具循环、权限检查、错误恢复、检索和协议互通。等应用能独立核对结果，再从词元和权重开始实现小型推理引擎，最后把它接回同一项任务。

## 选一个入口

| 想做的事 | 从这里读 |
| --- | --- |
| 判断该调用、追问还是直接答 | [十种温度请求](https://osakakasugaayumu.github.io/AI-Learning/cases.html) |
| 动手练习和独立复测 | [六章共 32 张任务卡](https://osakakasugaayumu.github.io/AI-Learning/tasks.html) |
| 读一个反例，弄懂一个概念 | [学习笔记](https://osakakasugaayumu.github.io/AI-Learning/notes.html) |
| 分清应用核心、设备方向、模型底层和视听专项 | [四种学习用途](https://osakakasugaayumu.github.io/AI-Learning/road.html) |
| 对照工程任务与企业要求 | [15 类工作问题](https://osakakasugaayumu.github.io/AI-Learning/skills.html) |
| 找出可能推翻结论的反例，查论文、规范和实现 | [95 项验证方法](https://osakakasugaayumu.github.io/AI-Learning/checks.html) |
| 沿着一个具体问题选读源码 | [历史索引 · 首批 22 个技术组、71 个候选仓库](https://osakakasugaayumu.github.io/AI-Learning/repos.html) |

练习编号方便定位。先看每题列出的直接前置。可以独立练习[设计 Agent Harness](https://osakakasugaayumu.github.io/AI-Learning/tasks/18.html)和[实现简化推理引擎](https://osakakasugaayumu.github.io/AI-Learning/tasks/27.html)，最后[把引擎接回应用](https://osakakasugaayumu.github.io/AI-Learning/tasks/28.html)。

源码索引提供固定提交的静态阅读线索。编译、实际行为、许可与学习效果需要分别核实。站点没有给候选项目打分或排名。招聘内容只保留历史样本的概括与统计口径。详见[版本与来源](https://osakakasugaayumu.github.io/AI-Learning/about.html)。

## 写一份记录

在任一练习里选择“写本题记录”，练习编号会自动带入。也可以在学习记录页选择“自由笔记”。先写想解决的问题与预期，再记事实、证据、限制、帮助、个人新增投入和下一步。没有依据的栏目可以留空。

- **导出阅读版 HTML** 会把正文与样式保存在同一个文件里，离线也能读。
- **保存可编辑 JSON** 便于以后在记录页选择“继续编辑本地记录”。每份文件最多 5 MB。
- 编辑内容只在当前页面处理。站点不上传，也不自动保存草稿。离开前请确认已下载。

## 本地阅读与维护

- 第一篇最终版由 `tools/final_book.py` 读取 `content/part-1-final/` 及共用依据索引生成。六页均内嵌 Harness 样式与离线筛选。保存 `docs/part-1-final/` 可在本地按相对路径阅读，返回书架需保留上级目录。访问上游原文需联网。

直接打开 [docs/index.html](docs/index.html) 即可阅读，也可以从仓库根目录运行以下命令。生成器只用 Python 3.10 及以上版本的标准库。

```sh
python tools/build.py
python tools/check.py
```

第二条命令会重新生成页面，检查任务先修关系、源码版本与定位格式、样式文件、公开文件范围、站内路径与锚点、首页可达性。外部网址只做格式检查。

- 双项目的功能、区段边界与能力缺口见 [dual.json](content/dual.json)，分母逐文件明细与原始文件指纹见 [dual-lines.json](content/dual-lines.json)。页面由 `tools/dual.py`、`theme/dual.css` 和 `theme/dual.js` 配合原指南生成。检查器同时校对功能与文件合计、原选段、定位、各项百分比和前置关系。
- 第一篇发布用的选读数据在 `content/part-1/`。扩充索引和首读说明在 `content/part-1a/`。用 `tools/part1.py` 生成九份指南、统一入口、对读、路线、综合工程与能力索引，原版 `reader.css`、补充样式与本地交互随页内嵌。整站生成命令会更新第一篇。核对脚本检查依赖、选段、阅读量、能力和验收关系。
- `content/original.json` 保存原仓测试入口、命令、观测、源码定位与分行计数。运行 `python tools/check.py` 会重建页面并复核公开索引，不会执行上游代码。实测指南只需保存对应 HTML 文件即可离线查阅，跨页跳转需保留相对目录。
- `content/tasks.json` 保存每题的目标、前置和验收条件，`guides.json` 提供场景与自测，`practice.json` 提供概念说明、学习理由与三步练习。
- 新增公开笔记时，可以参考 [第一篇笔记](content/notes/01-model-tool.json)。在 `content/notes/` 中按同样结构新建一份 UTF-8 JSON，文件名使用数字、小写字母和连字符。填入问题、正文、反例、关联练习和验证方法，重新生成即可更新目录和相邻页。
- `content/part-1a/` 保留公开的函数索引、净行位置与对读问题，原 `content/part-1/` 独立保存。`tools/expand.py` 和 `theme/expand.js` 将筛选器与本地数据嵌入指南。
- `theme/reader.css` 沿用 [Harness 源码阅读指南](https://osakakasugaayumu.github.io/Harness/) 的[原始样式](https://osakakasugaayumu.github.io/Harness/reader.css)。`study.css` 和 `study.js` 补充目录、选项、自测、搜索和记录导出。实际字形随设备已有字体变化。
- 发布目录为 `main` 分支的 `docs/`。公开仓库中的源文件也可见。个人填写、原始招聘资料、凭据、私有代码和独立复测的未公开题目请留在仓库之外。
