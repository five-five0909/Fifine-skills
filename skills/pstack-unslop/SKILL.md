---
name: pstack-unslop
description: "从任何文字中去除 AI 痕迹。触发词：/pstack-unslop、去 AI 味、去套话、unslop。"
disable-model-invocation: true
---

# Unslop（去套话）

编辑文字，去除 AI 写作模式。扫描下面的模式，然后改写。保留原意，贴合预期的语气。

规则编号是其他 skill 会引用的稳定标识。移除的规则会留下空号。

规则源自英文写作。英文例词保留原样，“中文”之后给出中文写作的对应表现。

3. 句尾不加不带来事实的 “-ing” 短语（“highlighting...”、“ensuring...”）。中文：“从而彰显……”、“确保了……”。
5. 不用含糊的归因（“experts believe”）。写出来源，否则删掉。中文：“专家认为”、“业内普遍认为”。
7. 不用 AI 词汇：additionally、crucial、delve、enhance、foster、landscape、pivotal、showcase、testament、underscore、vibrant。中文：此外、至关重要、深入探讨、赋能、助力、格局、彰显、见证。
8. 写“是”或“有”（is、has），不写 “serves as”、“stands as”、“boasts”、“features”。中文：“作为……的存在”、“扮演着……的角色”。
9. 不写 “not just X, but Y”。直接陈述观点。中文：“不仅是 X，更是 Y”。
10. 不要强行把想法凑成三个。
11. 一样东西一个名字，重复使用它。
12. 不写 “from X to Y”，除非 X 和 Y 真的处在同一个尺度上。中文：“从 X 到 Y”。
13. 不用长破折号、短破折号或当作破折号的连字符，也不要用括号代替。用句号或逗号。中文：“——”。
14. 冒号用在列表或例子之前，绝不在句子中间充当连接。
15. 不要给每个专有名词或缩写加粗。
16. 不用复述本行内容的粗体标签加冒号（“**Performance:** Performance improved...”）。以句号结尾并带来新细节的粗体开头可以用。
17. 英文标题用句首大写格式。
18. 不用装饰性的 emoji。
19. 英文用直引号。
20. 不用聊天机器人套话（“I hope this helps!”、“Let me know if...”）。中文：“希望对你有帮助”、“如有需要随时告诉我”。
22. 开头不用称赞或附和。直接回应。中文：“好问题”、“你说得对”。
23. 删掉填充。“In order to” 改成 “to”。删掉 “it is important to note that”。中文：“为了能够”改成“为了”，删掉“值得注意的是”。
24. 最多用一个保留语：“may”。中文：“可能”。
25. 不用空泛的结论。陈述具体的计划或事实。
26. 不用抽象的比喻性名词：substrate、wedge、vector、nexus、primitive、harness、surface、scaffolding、paradigm、ratchet、north star、flywheel。用具体的词。中文：底座、抓手、飞轮、范式、北极星、闭环。
27. 说它做什么，而不是给人什么感觉。写出机制或数字。如果一句话原封不动放进别的项目的文档也成立，就删掉它。
28. 每句一个想法。读者要重读的句子就拆开。
29. 用主动语态。写出行为者，除非未知或无关紧要。
30. 删掉副词，或换一个更有力的动词。给出数字。
31. 用平实的词：“use”，不用 “utilize” 或 “leverage”。中文：“用”，不用“利用”“借助”“依托”。
32. 只要有字面的说法，就不用比喻、格言、拟人化的代码或修辞性动词。
33. 写完整的句子，英文带上冠词和动词。箭头和缩写写成文字。
