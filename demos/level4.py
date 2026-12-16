data = {"user": {"profile": {"city": "北京"}}}
print(data["user"]["profile"]["city"])
data2 = {"user": {}}
#print(data2["user"]["profile"]["city"])
city = data2.get("user",{}).get("profile",{}).get("city","未知")
print(city)

add_tool = {
    "type": "function",
    "function": {
        "name": "add",
        "description": "两个数相加。当用户要求计算两个数之和时调用" ,
        "parameters": {
            "type": "object",
            "properties":{
                "a": {"type": "number", "description": "第一个数"},
                "b": {"type": "number", "description": "第二个数"},
            },
            "required": ["a", "b"],    
        },
    },
}
print(add_tool["function"]["name"])

get_time_tool = {"function": {"name": "get_time"}}
count_words_tool = {"function": {"name": "count_words"}}
all_tools = [get_time_tool, count_words_tool, add_tool]

for t in all_tools:
    print(t["function"]["name"])