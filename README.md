# AI Learning · 纯 C 学 AI

## [第一篇 · Agent Harness 与 AI 应用工程 →](https://osakakasugaayumu.github.io/AI-Learning/part-1/)

**[第一次读源码，先看 hax 的 5 处实现 →](https://osakakasugaayumu.github.io/AI-Learning/part-1/hax.html#first-read)**

工具已禁用，为什么会话里仍然有结果？用 3 个 C 文件、100 个有效行追踪一次请求。点函数名看指南，点行号看固定版本。也可查看[九个项目分别适合查什么](https://osakakasugaayumu.github.io/AI-Learning/part-1/#first-project)。

**[8.3A · 不去重8.2版本与新旧代码量对照 →](https://osakakasugaayumu.github.io/AI-Learning/part-1/#expansion)　·　[按 21 个问题对读](https://osakakasugaayumu.github.io/AI-Learning/part-1/contrast.html)**

**[九份源码阅读指南](https://osakakasugaayumu.github.io/AI-Learning/part-1/#guides)　·　[阶梯学习路线](https://osakakasugaayumu.github.io/AI-Learning/part-1/route.html)　·　[纯 C 综合工程与验收](https://osakakasugaayumu.github.io/AI-Learning/part-1/engineering.html)　·　[112 项能力索引](https://osakakasugaayumu.github.io/AI-Learning/part-1/abilities.html)**

先从一条只读查询开始。模型提出调用，宿主判断权限，工具返回结果。如果一笔工单没有回执，怎样核实它是否真的提交？试试[五种对账判断](https://osakakasugaayumu.github.io/AI-Learning/part-1/engineering.html#decision)。

| 问题 | 从底向上读源码 |
| --- | --- |
| 一轮行动怎样结束，工具结果如何回填 | [hax](https://osakakasugaayumu.github.io/AI-Learning/part-1/hax.html) · [openvelaAgent](https://osakakasugaayumu.github.io/AI-Learning/part-1/openvela-agent.html) · [TClaw](https://osakakasugaayumu.github.io/AI-Learning/part-1/tclaw.html) |
| 知识如何更新、检索、重排与引用，MCP 怎样互通 | [vdb](https://osakakasugaayumu.github.io/AI-Learning/part-1/vdb.html) · [sqlite-memory](https://osakakasugaayumu.github.io/AI-Learning/part-1/sqlite-memory.html) · [Graft](https://osakakasugaayumu.github.io/AI-Learning/part-1/graft.html) · [janas](https://osakakasugaayumu.github.io/AI-Learning/part-1/janas.html) |
| 请求如何进出服务，设备动作如何查证 | [ds4](https://osakakasugaayumu.github.io/AI-Learning/part-1/ds4.html) · [esp-openclaw-node](https://osakakasugaayumu.github.io/AI-Learning/part-1/esp-openclaw-node.html) |

每份指南支持三种查看方式。默认的 **全部业务逻辑代码** 保留原 441 份文件和 97,413 净行。**8.2 选定代码** 保留原 63 份文件的 105 个区段。**不去重8.2版本** 独立保留各仓第一篇实现，1,127 份文件中 620 份含选读实现，507 份查接口。9,507 个函数分为 9,597 个区段，共 218,085 行。其中静态条件可见 212,264 行，另计其他分支或待核条件 5,821 行。

试着从 [ds4 的行动循环](https://osakakasugaayumu.github.io/AI-Learning/part-1/ds4.html#expanded) 搜索 `worker_run_turn`。打开函数能看到 10 段决策、601 净行和依赖。也可以按星级、知识点和职责筛选。输入 `=worker_run_turn` 可精确查函数。8.2 选定代码按原定位区分目标和相邻对照，扩充范围保留同题实现。星级表示区段对第一篇的技术重要性。查看[独立补法与未决边界](https://osakakasugaayumu.github.io/AI-Learning/part-1/contrast.html#missing)。

三种范围使用同一套新编号，原目录和旧链接可独立查阅。原主读 4,964 行及后补衔接 579 行均已保留。不同项目的相同技术分别计量，同一项目按文件和物理行查重。可在[第一篇入口](https://osakakasugaayumu.github.io/AI-Learning/part-1/)保存单份离线 HTML。外部源码需要联网。工程页提供设计与验收条件，实际结果和个人掌握另行验证。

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

直接打开 [docs/index.html](docs/index.html) 即可阅读，也可以从仓库根目录运行以下命令。生成器只用 Python 3.10 及以上版本的标准库。

```sh
python tools/build.py
python tools/check.py
```

第二条命令会重新生成页面，检查任务先修关系、源码版本与定位格式、样式文件、公开文件范围、站内路径与锚点、首页可达性。外部网址只做格式检查。

- 第一篇发布用的选读数据在 `content/part-1/`。扩充索引和首读说明在 `content/part-1a/`。用 `tools/part1.py` 生成九份指南、统一入口、对读、路线、综合工程与能力索引，原版 `reader.css`、补充样式与本地交互随页内嵌。整站生成命令会更新第一篇。核对脚本检查依赖、选段、阅读量、能力和验收关系。
- `content/tasks.json` 保存每题的目标、前置和验收条件，`guides.json` 提供场景与自测，`practice.json` 提供概念说明、学习理由与三步练习。
- 新增公开笔记时，可以参考 [第一篇笔记](content/notes/01-model-tool.json)。在 `content/notes/` 中按同样结构新建一份 UTF-8 JSON，文件名使用数字、小写字母和连字符。填入问题、正文、反例、关联练习和验证方法，重新生成即可更新目录和相邻页。
- `content/part-1a/` 保留公开的函数索引、净行位置与对读问题，原 `content/part-1/` 独立保存。`tools/expand.py` 和 `theme/expand.js` 将筛选器与本地数据嵌入指南。
- `theme/reader.css` 沿用 [Harness 源码阅读指南](https://osakakasugaayumu.github.io/Harness/) 的[原始样式](https://osakakasugaayumu.github.io/Harness/reader.css)。`study.css` 和 `study.js` 补充目录、选项、自测、搜索和记录导出。实际字形随设备已有字体变化。
- 发布目录为 `main` 分支的 `docs/`。公开仓库中的源文件也可见。个人填写、原始招聘资料、凭据、私有代码和独立复测的未公开题目请留在仓库之外。
