
import re
from pathlib import Path
from collections import Counter

def analyze_log(log_path):
	path = Path(log_path)

	if not path.exists():
		print("文件不存在")
		return
	pattern = r'(\S+) - - \[(.*?)\] "(\S+) (\S+) [^"]+" (\d{3})'
	all_logs = []
	
	with open(path,"r")as file:
		for i in file:
			print(i,end="")
			result = re.search(pattern, i)
			if result:
				results = {
					"ip":result.group(1),
					"url":result.group(4),
					"status":result.group(5)
					}
				all_logs.append(results)
				print(results)

		statuses = []
		for log in all_logs:
			statuses.append(log["status"])

		all_count = Counter(statuses)
		print("HTTP状态码统计")
		for code,number in all_count.items():
			print(code,number)

		ips = []
		for ip in all_logs:
			ips.append(ip["ip"])

		ip_all_count = Counter(ips)

		print(all_logs)

		print("访问量最高的ip:")
		print(ip_all_count.most_common(3))
		
		log_summary = {
			"total_requests": len(all_logs),
			"status_codes": dict(all_count),
			"top_ips": ip_all_count.most_common(3)
		}
	return log_summary

if __name__ == "__main__":
	result_all = analyze_log("python-server-monitor/logs/access.log")
	print(result_all)
