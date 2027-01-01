# ds4 源码笔记

**[写第一篇 · ds4_agent_api.h](https://github.com/OsakaKasugaAyumu/AI-Learning/edit/main/notes/ds4/ds4_agent_api.h.md)**　·　[检索与面试复习](https://osakakasugaayumu.github.io/AI-Learning/ds4-notes/)　·　[源码指南](https://osakakasugaayumu.github.io/AI-Learning/part-1-final/source.html)

按正在读的文件点 **写笔记**，登录 GitHub 后直接在小标题下面写，点 **Commit changes…** 保存到 `main`。首次只写一句也可以。

> **公开可见**　笔记和提交历史都会公开。账号、密钥、公司资料和私人求职记录请留在[本地记录](https://osakakasugaayumu.github.io/AI-Learning/record.html)。

[复习页](https://osakakasugaayumu.github.io/AI-Learning/ds4-notes/)按文件名、函数或问题检索。先尝试回答，再展开自己的记录。日期按北京时间显示，跳过空模板的首次建档。实际开读更早时，可在笔记的「起始日期」填 `YYYY-MM-DD`。

笔记沿用[第一篇固定源码](https://github.com/antirez/ds4/tree/18495dccf94a1f15c5e3442437dcfc01f1649859)的相对路径，只在末尾加 `.md`。编号和源码指南一致。

## Agent 与工具

- 025　[`ds4_agent_api.h`](ds4_agent_api.h.md) · [写笔记](https://github.com/OsakaKasugaAyumu/AI-Learning/edit/main/notes/ds4/ds4_agent_api.h.md)　远程模型与工具回合
- 005　[`ds4_web.h`](ds4_web.h.md) · [写笔记](https://github.com/OsakaKasugaAyumu/AI-Learning/edit/main/notes/ds4/ds4_web.h.md)　浏览器工具交给谁决定
- 017　[`ds4_web.c`](ds4_web.c.md) · [写笔记](https://github.com/OsakaKasugaAyumu/AI-Learning/edit/main/notes/ds4/ds4_web.c.md)　页面访问与用户决定
- 024　[`ds4_agent.c`](ds4_agent.c.md) · [写笔记](https://github.com/OsakaKasugaAyumu/AI-Learning/edit/main/notes/ds4/ds4_agent.c.md)　宿主的行动循环
- 027　[`ds4_cli.c`](ds4_cli.c.md) · [写笔记](https://github.com/OsakaKasugaAyumu/AI-Learning/edit/main/notes/ds4/ds4_cli.c.md)　命令行会话

## 会话与上下文

- 002　[`ds4.h`](ds4.h.md) · [写笔记](https://github.com/OsakaKasugaAyumu/AI-Learning/edit/main/notes/ds4/ds4.h.md)　应用看到的引擎接口
- 007　[`ds4_kvstore.h`](ds4_kvstore.h.md) · [写笔记](https://github.com/OsakaKasugaAyumu/AI-Learning/edit/main/notes/ds4/ds4_kvstore.h.md)　缓存条目与交接契约
- 020　[`ds4.c`](ds4.c.md) · [写笔记](https://github.com/OsakaKasugaAyumu/AI-Learning/edit/main/notes/ds4/ds4.c.md)　模型调用边界
- 021　[`ds4_prompt_prefix.h`](ds4_prompt_prefix.h.md) · [写笔记](https://github.com/OsakaKasugaAyumu/AI-Learning/edit/main/notes/ds4/ds4_prompt_prefix.h.md)　系统提示的结构
- 022　[`ds4_prompt_prefix.c`](ds4_prompt_prefix.c.md) · [写笔记](https://github.com/OsakaKasugaAyumu/AI-Learning/edit/main/notes/ds4/ds4_prompt_prefix.c.md)　读入并拼接前缀
- 023　[`ds4_kvstore.c`](ds4_kvstore.c.md) · [写笔记](https://github.com/OsakaKasugaAyumu/AI-Learning/edit/main/notes/ds4/ds4_kvstore.c.md)　磁盘快照与复用

## 服务与并发

- 010　[`ds4_distributed.h`](ds4_distributed.h.md) · [写笔记](https://github.com/OsakaKasugaAyumu/AI-Learning/edit/main/notes/ds4/ds4_distributed.h.md)　部署角色与就绪状态
- 011　[`ds4_tp.h`](ds4_tp.h.md) · [写笔记](https://github.com/OsakaKasugaAyumu/AI-Learning/edit/main/notes/ds4/ds4_tp.h.md)　并行后端的交接面
- 018　[`ds4_distributed.c`](ds4_distributed.c.md) · [写笔记](https://github.com/OsakaKasugaAyumu/AI-Learning/edit/main/notes/ds4/ds4_distributed.c.md)　部署参数与路由就绪
- 019　[`ds4_tp.c`](ds4_tp.c.md) · [写笔记](https://github.com/OsakaKasugaAyumu/AI-Learning/edit/main/notes/ds4/ds4_tp.c.md)　启动前的部署选择
- 026　[`ds4_server.c`](ds4_server.c.md) · [写笔记](https://github.com/OsakaKasugaAyumu/AI-Learning/edit/main/notes/ds4/ds4_server.c.md)　模型服务与多客户端

## 输入与协议

- 003　[`ds4_json.h`](ds4_json.h.md) · [写笔记](https://github.com/OsakaKasugaAyumu/AI-Learning/edit/main/notes/ds4/ds4_json.h.md)　把输入字节还原为值
- 004　[`ds4_tool_text.h`](ds4_tool_text.h.md) · [写笔记](https://github.com/OsakaKasugaAyumu/AI-Learning/edit/main/notes/ds4/ds4_tool_text.h.md)　工具正文与控制标记
- 006　[`ds4_image.h`](ds4_image.h.md) · [写笔记](https://github.com/OsakaKasugaAyumu/AI-Learning/edit/main/notes/ds4/ds4_image.h.md)　图像所有权接口
- 016　[`ds4_image.c`](ds4_image.c.md) · [写笔记](https://github.com/OsakaKasugaAyumu/AI-Learning/edit/main/notes/ds4/ds4_image.c.md)　从文件到输入图像

## 资源与配置

- 001　[`ds4_ssd.h`](ds4_ssd.h.md) · [写笔记](https://github.com/OsakaKasugaAyumu/AI-Learning/edit/main/notes/ds4/ds4_ssd.h.md)　缓存预算的入参约定
- 008　[`ds4_gpu_mgpu.h`](ds4_gpu_mgpu.h.md) · [写笔记](https://github.com/OsakaKasugaAyumu/AI-Learning/edit/main/notes/ds4/ds4_gpu_mgpu.h.md)　设备配置的数值边界
- 009　[`ds4_gpu_args.h`](ds4_gpu_args.h.md) · [写笔记](https://github.com/OsakaKasugaAyumu/AI-Learning/edit/main/notes/ds4/ds4_gpu_args.h.md)　设备参数接口
- 012　[`ds4_linux_memory.h`](ds4_linux_memory.h.md) · [写笔记](https://github.com/OsakaKasugaAyumu/AI-Learning/edit/main/notes/ds4/ds4_linux_memory.h.md)　系统内存读数
- 013　[`ds4_gpu.h`](ds4_gpu.h.md) · [写笔记](https://github.com/OsakaKasugaAyumu/AI-Learning/edit/main/notes/ds4/ds4_gpu.h.md)　后端读取接口
- 014　[`ds4_ssd.c`](ds4_ssd.c.md) · [写笔记](https://github.com/OsakaKasugaAyumu/AI-Learning/edit/main/notes/ds4/ds4_ssd.c.md)　把预算转换为运行参数
- 015　[`ds4_gpu_args.c`](ds4_gpu_args.c.md) · [写笔记](https://github.com/OsakaKasugaAyumu/AI-Learning/edit/main/notes/ds4/ds4_gpu_args.c.md)　从参数到设备约束

## 评测与性能

- 028　[`ds4_eval_cases.h`](ds4_eval_cases.h.md) · [写笔记](https://github.com/OsakaKasugaAyumu/AI-Learning/edit/main/notes/ds4/ds4_eval_cases.h.md)　题目、答案和来源
- 029　[`ds4_eval_cases.c`](ds4_eval_cases.c.md) · [写笔记](https://github.com/OsakaKasugaAyumu/AI-Learning/edit/main/notes/ds4/ds4_eval_cases.c.md)　原仓题库数据入口
- 030　[`ds4_eval.c`](ds4_eval.c.md) · [写笔记](https://github.com/OsakaKasugaAyumu/AI-Learning/edit/main/notes/ds4/ds4_eval.c.md)　原始输出与重新判定
- 031　[`ds4_bench.c`](ds4_bench.c.md) · [写笔记](https://github.com/OsakaKasugaAyumu/AI-Learning/edit/main/notes/ds4/ds4_bench.c.md)　统一输入下看性能
- 032　[`score_official.c`](gguf-tools/quality-testing/score_official.c.md) · [写笔记](https://github.com/OsakaKasugaAyumu/AI-Learning/edit/main/notes/ds4/gguf-tools/quality-testing/score_official.c.md)　同一目标位置的参照
- 033　[`session_concurrency_bench.c`](speed-bench/session_concurrency_bench.c.md) · [写笔记](https://github.com/OsakaKasugaAyumu/AI-Learning/edit/main/notes/ds4/speed-bench/session_concurrency_bench.c.md)　并发下比较变化
