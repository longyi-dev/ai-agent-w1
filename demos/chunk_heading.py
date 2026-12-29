# -*- coding: utf-8 -*-
"""
chunk_heading.py · W3 D17（12-25）
对应知识卡：03-RAG/解析分块与Embedding

这个文件干什么：读 corpus_parsed/ 里的 json，一个 section 直接当一块（不硬切）。
为什么做：B 版分块实验——「按标题切」是结构化文档最推荐的策略。
跑起来：python demos/chunk_heading.py
会看到：块数、平均块长、最长/最短块，输出 chunks_heading/ 下的 json。
"""
import json
from pathlib import Path

src = Path(__file__).parent.parent / "corpus_parsed"
out = Path(__file__).parent.parent / "chunks_heading"
out.mkdir(exist_ok=True)

# B 版：一个 section 就是一块，不硬切
all_chunks = []
for jf in src.glob("*.json"):
    data = json.loads(jf.read_text(encoding="utf-8"))
    for sec in data["sections"]:
        if sec["text"].strip():   # 跳过空段
            all_chunks.append({
                "source": data["source"],
                "heading": sec["heading"],
                "text": sec["text"],
                "chars": len(sec["text"]),
            })

out_file = out / "chunks.json"
with open(out_file, "w", encoding="utf-8") as f:
    json.dump(all_chunks, f, ensure_ascii=False, indent=2)

lengths = [c["chars"] for c in all_chunks]
print(f"B版按标题切：共 {len(all_chunks)} 块，平均 {sum(lengths)//len(lengths)} 字，最长 {max(lengths)}，最短 {min(lengths)}")
