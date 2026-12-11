import os
import json
import requests
from dotenv import load_dotenv
from tool import check_cpu


load_dotenv()

api_key = os.getenv("DEEPSEEK_API_KEY")

url = "https://api.deepseek.com/chat/completions"

headers = {
	"Authorization": f"Bearer {api_key}",
	"Content-Type": "application/json"
}


tools = [
	{
		"type": "function",
		"function": {
			"name": "check_cpu",
			"description":"获取服务器cpu,内存,磁盘使用率",
			"parameters": {
				"type": "object",
				"properties": {},
				"required": []
			}
		}
	}
]


user_messages = [
	{
		"role": "user",
		"content": "检查服务器状态"
	}
]

data = {
	"model": "deepseek-chat",
	"messages": user_messages,
	"tools": tools,
	"tool_choice": "auto"
}

response = requests.post(
	url,
	headers=headers,
	json=data,
	timeout=60
)

response.raise_for_status()
print(data.keys())
print(data)
print(response.status_code)
print(response.text)

result = response.json()

assistant_message = result["choices"][0]["message"]


tool_calls = assistant_message.get("tool_calls", [])

tool_messages = [
	*user_messages,
	assistant_message
]
for tool_call in tool_calls:
	function_name = tool_call["function"]["name"]

	if function_name == "check_cpu":
		tool_result = check_cpu()
		tool_messages.append({
			"role": "tool",
			"tool_call_id": tool_call["id"],
			"content": json.dumps(tool_result)
		})

		print("工具执行结果:",tool_result)
	else:
		print("工具未知",function_name)

data = {
	"model": "deepseek-chat",
	"messages": tool_messages
}

response = requests.post(
	url,
	headers=headers,
	json=data,
	timeout=60
)

response.raise_for_status()

final_result = response.json()

print("=====ai最终判断=====")
print(final_result["choices"][0]["message"]["content"])
