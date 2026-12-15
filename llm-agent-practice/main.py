import os
import requests
import psutil
import json
import logging
from dotenv import load_dotenv
from typing import Literal
from pydantic import BaseModel,ValidationError
from tool import check_cpu, check_memory, check_disk


load_dotenv()

logging.basicConfig(
    filename = "agent_audit.log",
    level = logging.INFO,
    format = "%(asctime)s | %(levelname)s | %(message)s"
)

api_key = os.getenv("DEEPSEEK_API_KEY")

tools = [
	{
		"type": "function",
		"function": {
			"name": "check_cpu",
			"description": "检查服务器cpu状态",
			"parameters": {
				"type":"object",
				"properties": {},
				"required": []
			}
		}
	},
	{
		"type": "function",
		"function": {
			"name": "check_memory",
			"description": "检查服务器内存使用率",
			"parameters": {
				"type": "object",
				"properties": {},
				"required": []
			}
		}
	},
	{
		"type": "function",
		"function": {
			"name": "check_disk",
			"description": "检查服务器磁盘使用率",
			"parameters": {
				"type": "object",
				"properties": {
                    "path": {
                        "type": "string",
                        "description": "需要检查的磁盘路径,只允许/或/home"
                    }
				},
				"required": ["path"]
			}
		}
	}
]

class ServerDiagnosis(BaseModel):
	status: Literal["OK","WARNING","CRITICAL"]
	cpu: float
	disk: float
	memory: float
	reason: str


url = "https://api.deepseek.com/chat/completions"

headers = {
	"Authorization": f"Bearer {api_key}",
	"Content-Type": "application/json"
}

available_tools = {
	"check_cpu": check_cpu,
	"check_memory": check_memory,
	"check_disk": check_disk
}

allowed_tools = [
	"check_cpu",
	"check_memory",
	"check_disk"
]

allowed_paths = [
	"/",
	"/home"
]

def execute_tool(tool_name, arguments):
    if tool_name not in allowed_tools:
        logging.warning(f"{tool_name} | DENIED")
        return {
            "error": "tool not allowed",
            "tool": tool_name
        }
    if tool_name == "check_disk":
        path = arguments.get("path","/")
        if not (isinstance(path,str) and path in allowed_paths):
            logging.warning(f"{path} | DENIED")
            return {
                "error": "invalid path",
                "path": path
            }
    function = available_tools[tool_name]
    logging.info(f"{tool_name} | ALLOWED")
    try:
        return function(**arguments)
    except Exception as e:
        logging.error(f"{tool_name} | ERROR | {e}")
        return {
            "error": "tool execution failed",
            "tool": tool_name
        }
        
messages = [
	{
		"role": "system",
		"content": "你是一个服务器监控助手,需要根据用户要求调用工具检查服务器"
	},{
    	"role": "user",
		"content": "检查服务器的cpu,内存和磁盘使用率,并判断是否正常"
	}
]

task_state = {
    "task": "服务器健康检查",
    "completed_tools": [],
    "results": {},
    "status": "running"
}




if not api_key:
    raise ValueError("没有找到API key，请检查.env文件")

for step in range(10):
    try:
        # 1. 请求模型
        response = requests.post(
            url,
            headers=headers,
            json={
                "model": "deepseek-chat",
                "messages": messages,
                "tools": tools,
                "tool_choice": "auto"
            },
            timeout=60
        )

        response.raise_for_status()

        result = response.json()
        message = result["choices"][0]["message"]

        # 2. 判断模型是否需要工具
        if message.get("tool_calls"):
            
            # 保存模型的工具调用请求
            messages.append(message)
            
            
            # 3. 逐个执行工具
            for tool_call in message["tool_calls"]:
                
                tool_name = tool_call["function"]["name"]

                try:
                    arguments = json.loads(
                        tool_call["function"]["arguments"]
                    )
                    tool_result = execute_tool(
                        tool_name,
                        arguments
                    )
                except json.JSONDecodeError as e:
                    logging.error(f"{tool_name} | INVALID JSON | {e}")
                    arguments = {}
                    tool_result = {
                        "error": "invalid JSON arguments",
                        "tool": tool_name
                    }

                if "error" not in tool_result:
                    if tool_name not in task_state["completed_tools"]:
                        
                        task_state["results"][tool_name] = tool_result        
 
                

                        # 4. 保存工具执行结果
                messages.append({
                    "role": "tool",
                    "tool_call_id": tool_call["id"],
                    "content": json.dumps(tool_result)
                })
                       
                 
        else:
            # 5. 模型不再需要工具，输出最终结果
            print("===== 最终诊断结果 =====")
            print(message["content"])
            break
    except requests.RequestException as e:
        print("API请求失败:", e)

        if e.response is not None:
            print("API返回:", e.response.text)

        break
else:
    print("已达最大执行次数,停止运行")
