import requests

url = "https://httpbin.org/post"

payload = {
	"name": "Newman",
	"project": "server-health-check",
	"language": "Python"
}

response = requests.post(
	url,
	json=payload,
	timeout=10
) 

response.raise_for_status()

data = response.json()

print("Status:",response.status_code)
print("Submitted data:",data["json"])
