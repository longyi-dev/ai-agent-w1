# AI Agent W1
第 1 周练习：Python 基础 → 命令行 AI。

## 环境
Python 3.12 + venv。依赖 `openai`、`python-dotenv`（只有 `chat.py` 用到）。

## 运行
所有练习脚本都在 `demos/` 目录，先激活虚拟环境，再从项目根目录运行：

source .venv/bin/activate
pip install openai python-dotenv   # 首次运行 chat.py 前装一次

python demos/hello.py
python demos/bmi.py
python demos/ask.py
python demos/sum.py
python demos/chat.py   # 需先在 .env 配好 OPENAI_API_KEY（填 DeepSeek key）

## 预期输出
hello.py 打印两行问候；bmi.py 输出身高 1.8 / 体重 70 的 BMI ≈ 21.6；ask.py 交互式问名字年龄算明年岁数；sum.py 输入两数输出和；chat.py 输出 DeepSeek 的模型回答（需 API Key）。

每个 demo 开头都有说明（做什么/怎么跑/踩过什么坑），代码行旁有注释。详见 `demos/README.md`。
