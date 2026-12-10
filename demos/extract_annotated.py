# -*- coding: utf-8 -*-
"""
extract_annotated.py · W2 D11 复习版（12-10）
对应知识卡：02-LLM核心/结构化输出与FunctionCalling

这个文件干什么：和 extract.py 逻辑完全一样——从养生文本抽结构化信息，
               用 pydantic 校验，不合格重试。但注释密度拉满，专门用来复习。
怎么用：对照你敲的 extract.py 读这份——每行为什么这么写都讲透了。
跑起来：python demos/extract_annotated.py（会真的调用 DeepSeek）

════════════════════════════════════════════════════════
【整篇数据流——先看这个，再看细节】
    text（你给的文本）
      ↓ ① 模型抽取
    raw（模型吐的 JSON 字符串）
      ↓ ② json.loads 解析
    data（Python 字典）
      ↓ ③ pydantic 校验
    result（合格的结构化对象）→ 打印

  失败分支：校验不通过 → except 接住 → 打印错误 → 循环下一次重试
════════════════════════════════════════════════════════
"""
# ── 导入区：每个库干嘛的 ──────────────────────────────
import json  # Python 自带：json.loads(字符串) → 字典；json.dumps(字典) → 字符串
from pydantic import BaseModel, ValidationError  # 数据校验库：BaseModel 定义格式，ValidationError 是"格式不对"的异常
from openai import OpenAI  # OpenAI 官方 SDK——DeepSeek 兼容这个接口，所以直接用它
from dotenv import load_dotenv  # 读 .env 文件里的密钥，避免把 key 写死在代码里
import os  # 操作系统接口：os.getenv("XXX") 读环境变量

# ── ① 定义"合格数据长什么样"（schema＝结构说明书）──────
# 为什么先定义这个：它是后面校验的"尺子"——没有尺子就判不了模型输出合不合格。
# 这层是"第 3 层：查文档层"——BaseModel 怎么导入、list[str] 怎么写，不用背，查得到。
class ExtractResult(BaseModel):
    title: str              # 标题，必须是字符串
    key_points: list[str]   # 要点，必须是"字符串的列表"（Python 3.9+ 写法）
    audience: str           # 适合人群，必须是字符串

# ── ② 建客户端：配置"连哪个模型、用什么 key"────────────
load_dotenv()  # 把 .env 文件里的 OPENAI_API_KEY 加载进环境变量
client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY"),       # 从环境变量读密钥（不是明文写这里！）
    base_url="https://api.deepseek.com/v1"     # 指向 DeepSeek 而不是 OpenAI（它兼容 OpenAI 接口）
)
# 易错点回顾：参数之间必须有英文逗号 —— 你昨晚少写过，报 SyntaxError。

# ── ③ 待抽取的文本：你的真实素材 ──────────────────────
# 三引号 """ 包多行文本——你敲的时候把"程度"打成"成都"（错别字，不影响运行）。
text = """冬天运动最忌大汗淋漓，汗出多了反而泄阳气、伤津液。
散步、八段锦、太极拳这类微微出汗的程度就够了。
时间选在太阳出来之后、落山之前。"""

# ── ④ 核心函数：抽取 → 解析 → 校验 → 失败重试 ──────────
# 这一整块是"第 2 层：理解层"——缩进=归属、变量怎么流、for 循环干嘛，要能讲出来。
def extract(text, max_retry=2):  # def 定义函数；末尾必须有英文冒号（你昨晚漏过）
    # for 循环：最多试 max_retry 次（默认 2 次）
    # enumerate 这里没用上，但你 D9 用过——它给你"序号 + 内容"
    for attempt in range(max_retry):   # attempt 是次数（0,1...）；你昨晚拼成 attemp 会 NameError
        # 调模型：让它把非结构化文本变成结构化 JSON
        resp = client.chat.completions.create(
            model="deepseek-chat",     # 用哪个模型
            messages=[{"role": "user", "content":   # role=消息角色（user/assistant/tool）
                # 🔥 今天最重要的坑：必须明确要求英文字段名！
                # 不写这句，模型会吐中文键（标题/要点列表/适合人群），pydantic 全部校验失败。
                "从文本抽取信息，只输出 JSON，字段名必须用英文 title/key_points/audience,不要解释。\n\n"
                f"{text}"              # f-string 把变量 text 的内容拼进 prompt（你已掌握）
            }]
        )
        raw = resp.choices[0].message.content  # 取出模型回复的文字（这里是 JSON 字符串）

        # 【观察点】跑通后可删：先看模型到底吐了什么——这就是"插 print 看变量"法
        print(f"第{attempt+1}次原始输出:", raw)  # f-string 后接变量必须有英文逗号！（昨晚的坑）

        # try/except：尝试执行，出错就接住，不让程序崩
        try:
            data = json.loads(raw)           # 字符串 → 字典（JSON 解析）
            result = ExtractResult(**data)   # pydantic 校验：**data 把字典展开成关键字参数
                                             # 合格 → 得到 ExtractResult 对象；不合格 → 抛 ValidationError
            return result, attempt + 1       # 成功！返回"结果 + 用了几次"（注意英文逗号）
        except (json.JSONDecodeError, ValidationError) as e:
            # 两种失败都接住：① JSON 格式错 ② 字段不符合 schema
            # 真实生产里会把这个错误回灌给模型让它改——这里简化成"打印后重试"
            print(f"第{attempt+1}次不合格{e}")  # 记录失败原因
    # for 循环自然结束（每次都失败）→ 返回 None
    return None, max_retry

# ── ⑤ 主流程：调用上面的函数，打印结果 ────────────────
# 为什么单独放：定义函数 ≠ 执行函数。不调用，跑起来什么都不会发生（你昨晚把它注释了）。
result, tries = extract(text)
print(f"抽取结果： {result}")
print(f"用了{tries}次")

"""════════════════════════════════════════════════════════
【复习自测】合上这份文件，能不能讲出三句话：
1. 它在干嘛？（抽取→校验→重试）
2. 为什么要先定义 ExtractResult？（它是校验的尺子/schema）
3. 为什么校验的是模型输出 data，不是你给的 text？（模型输出不可控）
讲得出 = 真懂；讲不出 = 再看一遍。

【今晚的错，复习时重点看】
- 全角标点（：，。“）——4 处
- 缺冒号/缺逗号——3 处
- attemp 拼写、行尾多余的点——3 处
════════════════════════════════════════════════════════"""
