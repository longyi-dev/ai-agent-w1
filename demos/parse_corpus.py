# -*- coding: utf-8 -*-
"""
parse_corpus.py · W3 D16（12-22）
对应知识卡：03-RAG/解析分块与Embedding

这个文件干什么：把 corpus/ 里的 21 篇 md 解析成带元数据的结构化 JSON，
               保留标题层级、段落边界、来源文件名。
为什么做：解析质量决定 RAG 上限——后面引用和溯源全靠这里的元数据。
跑起来：python demos/parse_corpus.py
会看到：解析了 21 篇，输出 corpus_parsed/ 下的 JSON 文件 + 汇总。
"""
from pathlib import Path
import json
import re

# ① 路径定义（我给）
src = Path(__file__).parent.parent / "corpus"
out = Path(__file__).parent.parent / "corpus_parsed"
out.mkdir(exist_ok=True)

# ② 单篇解析函数（我给，你读懂）
def parse_md(path):
    """读一篇 md，返回 {"source": 文件名, "sections": [{"heading":..., "text":...}, ...]}"""
    lines = path.read_text(encoding="utf-8").split("\n")
    sections = []
    current_heading = ""
    buffer = []

    for line in lines:
        if line.startswith("#"):                    # 标题行：# 或 ## 或 ###
            if buffer:                              # 先把上一段收起来
                text = "\n".join(buffer).strip()
                if text:
                    sections.append({"heading": current_heading, "text": text})
                buffer = []
            current_heading = line.lstrip("#").strip()   # 去掉 # 取标题文字
        elif line.strip() == "":                    # 空行 = 段落边界
            if buffer:
                text = "\n".join(buffer).strip()
                if text:
                    sections.append({"heading": current_heading, "text": text})
                buffer = []
        else:
            buffer.append(line)                     # 正文累积

    if buffer:                                      # 最后一段
        text = "\n".join(buffer).strip()
        if text:
            sections.append({"heading": current_heading, "text": text})

    return {"source": path.name, "sections": sections}

# ③④⑤ 你补：遍历 corpus/ → 写出 JSON → 打印汇总
# 提示：
#   for md_path in src.glob("*.md"):          ← 遍历所有 md
#       data = parse_md(md_path)              ← 调用上面的函数
#       写出到 out / (md_path.stem + ".json") ← 注意用 ensure_ascii=False 保中文
#   最后 print 解析了几篇、总段落数
count = 0
total_sections = 0

for md_path in src.glob("*.md"):
    data = parse_md(md_path)

    target = out / (md_path.stem + ".json")

    with open(target, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    count += 1
    total_sections += len(data["sections"])

print(f"解析了 {count} 篇, 总段落数 {total_sections}")        
