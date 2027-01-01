# 017 · `ds4_web.c`

[目录][index] · [源码指南][guide] · [原文件][source] · [在线编辑][edit]

**起始日期** —　·　**最近修改** [提交记录][history]　·　[查看自动日期][review]

> **面试追问**　浏览器工具等到页面就绪之前，如果请求被取消或回复迟到，宿主还能接受哪个结果？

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

**定位**　[`web_open_tab`][p1] · [`web_cdp_call`][p2] · [`web_wait_navigated_ready`][p3]

[面试复习][review] · [查看历史][history]

[index]: https://github.com/OsakaKasugaAyumu/AI-Learning/blob/main/notes/ds4/README.md
[guide]: https://osakakasugaayumu.github.io/AI-Learning/part-1-final/source.html#F017
[source]: https://github.com/antirez/ds4/blob/18495dccf94a1f15c5e3442437dcfc01f1649859/ds4_web.c
[edit]: https://github.com/OsakaKasugaAyumu/AI-Learning/edit/main/notes/ds4/ds4_web.c.md
[history]: https://github.com/OsakaKasugaAyumu/AI-Learning/commits/main/notes/ds4/ds4_web.c.md
[review]: https://osakakasugaayumu.github.io/AI-Learning/ds4-notes/#F017
[p1]: https://github.com/antirez/ds4/blob/18495dccf94a1f15c5e3442437dcfc01f1649859/ds4_web.c#L1187-L1245
[p2]: https://github.com/antirez/ds4/blob/18495dccf94a1f15c5e3442437dcfc01f1649859/ds4_web.c#L627-L656
[p3]: https://github.com/antirez/ds4/blob/18495dccf94a1f15c5e3442437dcfc01f1649859/ds4_web.c#L847-L895
