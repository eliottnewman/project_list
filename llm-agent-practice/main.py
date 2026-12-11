import os
import requests
import psutil
import json
from dotenv import load_dotenv
from typing import Literal
from pydantic import BaseModel,ValidationError


load_dotenv()

api_key = os.getenv("DEEPSEEK_API_KEY")

cpu = psutil.cpu_percent(interval=1)
disk = psutil.disk_usage("/").percent
memory = psutil.virtual_memory().percent

class ServerDiagnosis(BaseModel):
	status: Literal["OK","WARNING","CRITICAL"]
	cpu: float
	disk: float
	memory: float
	reason: str

server_info = {
	"cpu": cpu,
	"memory": memory,
	"disk": disk
}

url = "https://api.deepseek.com/chat/completions"

headers = {
	"Authorization": f"Bearer {api_key}",
	"Content-Type": "application/json"
}

data = {
	"model": "deepseek-chat",
	"messages": [
		{
			"role": "system",
			"content": """
			im a fresslancer.
			请分析服务器状态,并且只返回json.
			json必须包含以下字段:
			status,cpu,memory,disk,reason.

			status只能是OK,WARNING,CRIRICAL.
			reason必须是字符串.
			cpu,memory,disk必须是数字.
			不要返回Markdown代码块.
			"""
		},
		{
			"role": "user",
			"content": f"这是我的服务器状态: {server_info},请分析是否存在异常"
		}
	]
}

if not api_key:
	raise ValueError("没有找到API key,检查.env文件")


try:
	response = requests.post(
		url,
		headers=headers,
		json=data,
		timeout=60
	)

	response.raise_for_status()

	result = response.json()

	content = result["choices"][0]["message"]["content"]

	diagnosis_data = json.loads(content)

	diagnosis = ServerDiagnosis(**diagnosis_data)

	print("=====服务器状态=====")
	print(server_info)
	print("\n=====ai诊断结果=====")
	print("状态:", diagnosis.status)
	print("cpu:", diagnosis.cpu)
	print("memory:", diagnosis.memory)
	print("disk:", diagnosis.disk)
	print("reason:", diagnosis.reason)

except (json.JSONDecodeError, KeyErrror, IndexError)as e:
	print("模型返回内容不是合法json:", e)

except ValitationError as e:
	print("模型返回数据不合要求")
	print(e)
except requests.RequesException as e:
	print("api请求失败:", e)
