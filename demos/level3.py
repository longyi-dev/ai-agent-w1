age = 15 
if age >= 18:
    print("成年")
else:
    print("未成年")

students = [
    {"name": "张三", "age": 18},
    {"name": "李四", "age": 20},
    {"name": "王五", "age": 19},
]
for s in students:
    if s["age"] >= 19:
        print(s["name"])
