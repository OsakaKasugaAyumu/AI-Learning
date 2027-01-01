# 002 · `ds4.h`

[目录][index] · [源码指南][guide] · [原文件][source] · [在线编辑][edit]

**起始日期** —　·　**最近修改** [提交记录][history]　·　[查看自动日期][review]

> **面试追问**　一次会话被取消后，谁持有句柄？取消、执行失败和正常结束要怎样区分？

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

**定位**　[`ds4_session_create`][p1] · [`ds4_session_set_cancel`][p2] · [`ds4_session_free`][p3]

[面试复习][review] · [查看历史][history]

[index]: https://github.com/OsakaKasugaAyumu/AI-Learning/blob/main/notes/ds4/README.md
[guide]: https://osakakasugaayumu.github.io/AI-Learning/part-1-final/source.html#F002
[source]: https://github.com/antirez/ds4/blob/18495dccf94a1f15c5e3442437dcfc01f1649859/ds4.h
[edit]: https://github.com/OsakaKasugaAyumu/AI-Learning/edit/main/notes/ds4/ds4.h.md
[history]: https://github.com/OsakaKasugaAyumu/AI-Learning/commits/main/notes/ds4/ds4.h.md
[review]: https://osakakasugaayumu.github.io/AI-Learning/ds4-notes/#F002
[p1]: https://github.com/antirez/ds4/blob/18495dccf94a1f15c5e3442437dcfc01f1649859/ds4.h#L432
[p2]: https://github.com/antirez/ds4/blob/18495dccf94a1f15c5e3442437dcfc01f1649859/ds4.h#L449
[p3]: https://github.com/antirez/ds4/blob/18495dccf94a1f15c5e3442437dcfc01f1649859/ds4.h#L433
