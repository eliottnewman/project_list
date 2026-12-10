import requests

url = "https://api.github.com"

try:
    # 发送 GET 请求
    response = requests.get(url, timeout=10)

    # 获取 HTTP 状态码
    print("Status:", response.status_code)

    # 检查 HTTP 错误
    response.raise_for_status()

    # 将 JSON 转换为 Python 字典
    data = response.json()

    # 提取指定字段
    print("Current User URL:", data["current_user_url"])
    print("Repository URL:", data["repository_url"])
    print("User URL:", data["user_url"])

    # 获取响应时间
    print("Response Time:", response.elapsed.total_seconds())

except requests.exceptions.RequestException as error:
    print("Request failed:", error)

except ValueError as error:
    print("JSON parsing failed:", error)

