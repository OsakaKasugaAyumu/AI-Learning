# 022 · `ds4_prompt_prefix.c`

[目录][index] · [源码指南][guide] · [原文件][source] · [在线编辑][edit]

**起始日期** —　·　**最近修改** [提交记录][history]　·　[查看自动日期][review]

> **面试追问**　前缀文件里有错误的角色标记时，如何定位错误，并防止残缺的提示进入会话？

<!-- 公开笔记。直接在下方写，没想好的小节可留空。起始日期可把上面的破折号改为 YYYY-MM-DD，留空时复习页按首次修改计算。 -->

## 30 秒回答

<!-- 先用自己的话讲清结论和原因。 -->

## 源码依据

<!-- 记一个函数或类型、关键行号和你的判断。 -->

## 验证与反例

<!-- 改一个输入会怎样？分清读到的逻辑、实际跑过的结果和还没验证的猜想。 -->

## 下次复习

<!-- 留一个还答不清的问题，或记录下次从哪里接着读。 -->

---

**定位**　[`ds4_prompt_prefix_parse`][p1] · [`ds4_prompt_prefix_load`][p2] · [`ds4_prompt_prefix_free`][p3]

[面试复习][review] · [查看历史][history]

[index]: https://github.com/OsakaKasugaAyumu/AI-Learning/blob/main/notes/ds4/README.md
[guide]: https://osakakasugaayumu.github.io/AI-Learning/part-1-final/source.html#F022
[source]: https://github.com/antirez/ds4/blob/18495dccf94a1f15c5e3442437dcfc01f1649859/ds4_prompt_prefix.c
[edit]: https://github.com/OsakaKasugaAyumu/AI-Learning/edit/main/notes/ds4/ds4_prompt_prefix.c.md
[history]: https://github.com/OsakaKasugaAyumu/AI-Learning/commits/main/notes/ds4/ds4_prompt_prefix.c.md
[review]: https://osakakasugaayumu.github.io/AI-Learning/ds4-notes/#F022
[p1]: https://github.com/antirez/ds4/blob/18495dccf94a1f15c5e3442437dcfc01f1649859/ds4_prompt_prefix.c#L55-L183
[p2]: https://github.com/antirez/ds4/blob/18495dccf94a1f15c5e3442437dcfc01f1649859/ds4_prompt_prefix.c#L185-L249
[p3]: https://github.com/antirez/ds4/blob/18495dccf94a1f15c5e3442437dcfc01f1649859/ds4_prompt_prefix.c#L47-L53
