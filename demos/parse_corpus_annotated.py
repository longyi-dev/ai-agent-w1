# -*- coding: utf-8 -*-
"""
parse_corpus_annotated.py · D16 详细注释版（12-22）
对应知识卡：03-RAG/解析分块与Embedding

这个文件干什么：和任务表里 parse_corpus.py 逻辑一样（①②已建 + ③④⑤要你敲），
               但每一行为什么这么写都讲透——包括以前讲过的旧概念回顾。
怎么用：对照你自己的 demos/parse_corpus.py 读这份；读完照任务表敲③④⑤。
跑起来：python demos/parse_corpus_annotated.py（这份是完整的，能直接跑看效果）

════════════════════════════════════════════════════════
【本文件用到的旧概念速查——你以前学过，忘了就查这里】
1. 变量 = 盒子：src = ... 就是把右边的结果装进叫 src 的盒子（12-12 诊断第1题你答对过）
2. 函数 def = 造一台机器；return = 吐出成品；括号 () = 启动键（12-12 你答对"三次"）
3. 列表 [] = 一排东西；字典 {} = 登记表，冒号配对、逗号分隔（12-14/16 你讲透过）
4. 点号 . = "的"：path.name = path 的 name；data["sections"] = 字典按名字取那格
5. for x in y: = 依次把 y 里每个东西放进 x 跑一遍（12-14 level2 你敲过）
6. if / elif / else = 分岔路口（12-15 level3 你答对过）
7. f-string：f"...{变量}..." = 把变量的值填进字符串（12-15 预习你答对过）
8. += ：right += 1 = right = right + 1（12-13 你答对"5题对3=3"）
9. with open(...) as f = 打开文件并在用完后自动关上（新概念，下面详讲）
10. 缩进 = 归属：缩进 4 格 = 属于 for/函数；不缩进 = 在外层（你撞过 IndentationError）
════════════════════════════════════════════════════════
"""

from pathlib import Path   # 从 pathlib 工具箱拿 Path——专门管"文件路径"的工具
import json                # json 工具箱——把字典写成 .json 文件（保中文）
import re                  # 正则工具箱（本脚本暂时没用到，留着备用）

# ══════════ ① 路径定义（我已经写在你自己的脚本里了）══════════
# __file__ = 这个脚本自己的位置：/Users/.../demos/parse_corpus.py
# Path(__file__) 把它变成"路径对象"（能 .parent / .name 的那种）
# .parent = 上一级 → demos/；.parent.parent = 再上一级 → 项目根目录 ai-agent-w1/
# / "corpus" = 在后面接上子目录名（路径拼接，不是数学加法）
src = Path(__file__).parent.parent / "corpus"          # 语料目录：读
out = Path(__file__).parent.parent / "corpus_parsed"   # 输出目录：写
out.mkdir(exist_ok=True)
# ↑ 圆括号启动 mkdir（建文件夹）；exist_ok=True = "如果已经存在就别报错"
#   你没自己建 corpus_parsed/ 也没关系——这行自动建

# ══════════ ② 单篇解析函数（我也已经写在你脚本里了）══════════
def parse_md(path):
    # def 定义一台机器叫 parse_md，原料是 path（一个文件路径）——定义时不会跑，
    # 只有下面 parse_md(md_path) 时才真的执行（你 12-12 学的"启动键"）
    """读一篇 md，返回 {"source": 文件名, "sections": [{"heading":..., "text":...}, ...]}"""
    # 三引号里是说明书（docstring）——W1 老规矩，每个函数都写清"吃啥吐啥"

    lines = path.read_text(encoding="utf-8").split("\n")
    # 从左到右拆：
    # path.read_text(encoding="utf-8") = 按 UTF-8 编码读整个文件 → 得到一大串文字
    # .split("\n") = 按换行符切开 → 得到"一行一行"的列表
    # 结果 lines 是列表：["第1行", "第2行", ...]（12-14 你练过 list）

    sections = []           # 空列表——等下把切好的"段"一个个装进去
    current_heading = ""    # 空字符串——记住"当前属于哪个标题"
    buffer = []             # 空列表——临时攒着当前这一段的正文行

    for line in lines:      # 依次把 lines 里每一行放进变量 line，跑一遍循环体
        if line.startswith("#"):
            # startswith("#") = "这行是不是以 # 开头？"——md 的标题行就是 # / ## / ###
            # 注意：用 startswith 而不是 == "#"，因为 ## 也算标题（易错点）

            if buffer:      # buffer 里有东西 = 上一段已经攒完了，先收进 sections
                text = "\n".join(buffer).strip()
                # "\n".join(buffer) = 把 buffer 里的行用换行符拼回一大段文字
                # （join 是 split 的逆操作：split 切开，join 拼回）
                # .strip() = 去掉两头多余空白
                if text:    # 非空才收（空的跳过，避免存进空段）
                    sections.append({"heading": current_heading, "text": text})
                    # .append 往列表队尾加一个东西（12-14 你练过 fruits.append）
                    # 加进去的是一个字典：{"heading": 标题, "text": 正文}
                    # 字典用冒号配对（12-16 你讲透过"冒号配对、逗号分隔"）
                buffer = []  # 清空 buffer，准备攒下一段

            current_heading = line.lstrip("#").strip()
            # lstrip("#") = 去掉左边的 # 号（### 标题 → "标题"）
            # .strip() 再去掉两头空格

        elif line.strip() == "":
            # 空行 = 段落边界（strip 后是空的，说明这行只有空格/换行）
            if buffer:
                text = "\n".join(buffer).strip()
                if text:
                    sections.append({"heading": current_heading, "text": text})
                buffer = []

        else:
            buffer.append(line)   # 既不是标题也不是空行 → 是正文，攒进 buffer

    if buffer:                    # 循环结束后，buffer 里可能还剩最后一段——收尾
        text = "\n".join(buffer).strip()
        if text:
            sections.append({"heading": current_heading, "text": text})

    return {"source": path.name, "sections": sections}
    # return 吐出成品（12-12 你学的）：一个字典，两格：
    #   "source"   → path.name（文件名，比如"减肥第2集_口播稿.md"）——溯源用
    #   "sections" → 刚才攒的所有段（列表，每项是一个 {"heading","text"} 字典）

# ══════════ ③④⑤ 下面这段是你照任务表要敲的（这里先给你看+注释）══════════
count = 0              # 计数器：解析了几篇（从 0 开始，12-13 你答对过 += 计分）
total_sections = 0     # 计数器：总共多少段

for md_path in src.glob("*.md"):
    # src.glob("*.md") = 在 src 目录里找所有 .md 结尾的文件（* = 通配任意名字）
    # 每次循环 md_path 是一个文件路径（12-16 你答对过"for 的 t 每次是一个工具"）

    data = parse_md(md_path)     # 启动 ② 那台机器，把这一篇解析好，结果装进 data

    target = out / (md_path.stem + ".json")
    # md_path.stem = 不带扩展名的文件名（"abc.md" → "abc"）
    # 拼上 .json，存到 out 目录

    with open(target, "w", encoding="utf-8") as f:
        # with open(...) as f 是新概念：
        #   open(路径, "w", ...) = 以"写"模式打开文件（w = write）
        #   as f = 给这个打开的文件起个代号 f
        #   with 的好处：代码块跑完，文件自动关上——不用你手动 f.close()
        #   encoding="utf-8" = 按 UTF-8 写（中文不乱码）
        json.dump(data, f, ensure_ascii=False, indent=2)
        # json.dump = 把 data 这个字典写成 JSON 格式存进文件 f
        # ensure_ascii=False = 中文原样写（不然变成反斜杠u加数字这种看不懂的码）
        #   ——这就是你 12-13 存档的 DeepSeek 笔记里讲的那条！
        # indent=2 = 缩进 2 格，人看着整齐

    count += 1                       # 解析完一篇，篇数 +1（+= 你 12-13 答对过）
    total_sections += len(data["sections"])
    # data["sections"] = 从 data 字典里取 "sections" 那格（列表）
    # len(列表) = 数有几个（12-19 你答对 len("苹果")=2）
    # 加到总段数上

print(f"解析了 {count} 篇，总段落数 {total_sections}")
# ↑ 不缩进 = 在 for 外面（循环全跑完才打印一次）
# f-string 把 count / total_sections 的值填进去（12-15 预习你答对过）

"""════════════════════════════════════════════════════════
【读完自检】合上这份，讲出来：
1. Path(__file__).parent.parent 是在找哪？（提示：从 demos/ 回到项目根）
2. split("\n") 和 "\n".join(buffer) 什么关系？（一个切开，一个拼回）
3. startswith("#") 为什么不写 == "#"？（## 也算标题）
4. with open(...) as f 的 with 好在哪？（自动关文件）
5. ensure_ascii=False 干嘛的？（中文不被转成反斜杠u码）
6. 最后那行 print 为什么不缩进？（循环外，只打印一次）

【你以前撞过、这份里又出现的坑】
- 全角标点（，。（）——反复撞
- 字典用冒号 : 不用等号 =（12-19 反复错）
- 缩进归属（for 里的要缩进，循环后的不缩进）
════════════════════════════════════════════════════════"""
