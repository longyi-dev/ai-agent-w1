# -*- coding: utf-8 -*-
"""
chunk_fixed.py · W3 D17（12-25）
对应知识卡：03-RAG/解析分块与Embedding

这个文件干什么：读 corpus_parsed/ 里的 json，把每段 text 按固定 500 字切成块。
为什么做：A 版分块实验——看「不看标题硬切」会把知识点切断成什么样。
跑起来：python demos/chunk_fixed.py
会看到：切出来的块数、平均块长、最长/最短块，输出 chunks_fixed/ 下的 json。
"""
import json
from pathlib import Path

# ① 路径（我给）
src = Path(__file__).parent.parent / "corpus_parsed"
out = Path(__file__).parent.parent / "chunks_fixed"
out.mkdir(exist_ok=True)

CHUNK_SIZE = 500   # 固定 500 字一块

# ② 按固定字长切一段 text（我给，你读懂）
def cut_fixed(text):
    """把一串字按 CHUNK_SIZE 切成若干块，返回块列表。"""
    chunks = []
    while len(text) > CHUNK_SIZE:
        chunks.append(text[:CHUNK_SIZE])   # 取前 500 字
        text = text[CHUNK_SIZE:]           # 剩下的继续切
    if text:
        chunks.append(text)                # 最后不足 500 字的那块
    return chunks

# ③ 遍历每篇 json，切块、带元数据（你来敲，从这往下补）
all_chunks= []
for jf in src.glob("*.json"):
    data = json.loads(jf.read_text(encoding="utf8"))
    for sec in data["sections"]:
        for piece in cut_fixed(sec["text"]):
            chunk = {
                "source": data["source"],
                "heading": sec["heading"],
                "text": piece,
                "chars": len(piece),
            }
            all_chunks.append(chunk)


# ④ 存出 json + 打印汇总（你来敲）
out_file = out / "chunks.json"
with open(out_file, "w", encoding="utf-8") as f:
    json.dump(all_chunks, f, ensure_ascii=False, indent=2)

lengths = [c["chars"] for c in all_chunks]
print(f"A版固定切: 共 {len(all_chunks)} 块， 平均 {sum(lengths)//len(lengths)} 字， 最长 {max(lengths)},最短 {min(lengths)}")    

