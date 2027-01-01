# AI Learning · 纯 C 学 AI

**[第一篇最终版 · 用 ds4 读懂 Agent →](https://osakakasugaayumu.github.io/AI-Learning/part-1-final/)**

在 [antirez/ds4](https://github.com/antirez/ds4/tree/18495dccf94a1f15c5e3442437dcfc01f1649859) 的 C 源码中追踪一次工具调用。模型提出请求，宿主决定是否执行，再把结果交给模型。

## 先读 144 行

模型发来了四个工具调用，响应流却少了最后的 `[DONE]`。程序还会写文件吗？

1. [读四个函数](https://osakakasugaayumu.github.io/AI-Learning/part-1-final/source.html#first)，先看 `api_validate` 的拒绝条件，再回到 `api_turn` 找出工具执行的时机。
2. [对照原仓用例](https://osakakasugaayumu.github.io/AI-Learning/part-1-final/lab.html#api)，比较 `tools` 和 `missing_done`，看哪次创建了文件，哪次在执行前就停了。

这组测试由 Python 在本机模拟模型响应，工具由 C 程序 `ds4-agent` 执行。无需模型权重或 API 密钥。

## 按需查阅

| 入口 | 可以查什么 |
| --- | --- |
| [源码指南](https://osakakasugaayumu.github.io/AI-Learning/part-1-final/source.html) | 按依赖读 33 份文件，可按函数名、知识点或星级筛选 |
| [业务地图](https://osakakasugaayumu.github.io/AI-Learning/part-1-final/map.html) | 从工具调用、上下文、并发等 60 个主题定位函数 |
| [原仓验证](https://osakakasugaayumu.github.io/AI-Learning/part-1-final/lab.html) | 查构建命令、测试结果、断点和调用栈 |
| [能力与缺口](https://osakakasugaayumu.github.io/AI-Learning/part-1-final/skills.html) | 核对 112 项能力中哪些已有实证、哪些仍待验证 |
| [独立验收](https://osakakasugaayumu.github.io/AI-Learning/part-1-final/verify.html) | 用重复投递、回执丢失和重启恢复检验自己的实现 |

<details>
<summary>练习、笔记与往期版本</summary>

- [学习手册](https://osakakasugaayumu.github.io/AI-Learning/) · [任务卡](https://osakakasugaayumu.github.io/AI-Learning/tasks.html) · [学习笔记](https://osakakasugaayumu.github.io/AI-Learning/notes.html) · [写本地记录](https://osakakasugaayumu.github.io/AI-Learning/record.html)
- [hax 与 ds4 对读](https://osakakasugaayumu.github.io/AI-Learning/part-1/) · [九仓源码指南](https://osakakasugaayumu.github.io/AI-Learning/part-1/#guides) · [旧版完整索引](https://github.com/OsakaKasugaAyumu/AI-Learning/blob/d8316a3eadc4443dd0eb46e98bb9173678f6f285/README.md)

</details>

<details>
<summary>离线阅读与本地构建</summary>

下载仓库后，打开 `docs/part-1-final/index.html`。保留[同目录的六个 HTML 文件](docs/part-1-final/)即可离线查阅和筛选。访问 GitHub 上的源码需要联网。

如需重新生成并检查站点，在仓库根目录用 Python 3.10 或更高版本运行 `python tools/check.py`。这条命令只用标准库，不会运行 ds4。

</details>
