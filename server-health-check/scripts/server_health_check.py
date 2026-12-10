import psutil
import json
import subprocess
from datetime import datetime
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]
REPORT_DIR = BASE_DIR / "reports"



from log_analyzer import analyze_log

def check_status(value):
    if value >= 90:
        return "CRITICAL"
    elif value >= 70:
        return "WARNING"
    else:
        return "OK"


def check_docker():
    result = subprocess.run(
        ["docker", "ps", "-a", "--format", "{{.Names}}\t{{.Status}}"],
        capture_output=True,
        text=True
    )

    if result.returncode != 0:
        return {
            "error": result.stderr.strip()
        }

    containers = []

    for line in result.stdout.strip().splitlines():
        name, status = line.split("\t", 1)

        containers.append({
            "name": name,
            "status": status,
            "running": status.startswith("Up")
        })

        required_containers = [
        "server-grafana",
        "server-prometheus",
        "server-node-exporter",
        "docker-day4_wordpress_1",
        "docker-day4_db_1"
    ]

    stopped_required = [
        c["name"]
        for c in containers
        if c["name"] in required_containers and not c["running"]
    ]

    docker_status = "CRITICAL" if stopped_required else "OK"

    return {
        "status": docker_status,
        "stopped_required": stopped_required,
        "containers": containers
    }

def collect_system_info():

    memory = psutil.virtual_memory()
    disk = psutil.disk_usage("/")

    log_result = analyze_log("../../python-server-monitor/logs/access.log")

    data = {
        "timestamp": datetime.now().isoformat(),
        "cpu_percent": psutil.cpu_percent(interval=1),
        "memory": {
            "total": memory.total,
            "used": memory.used,
            "available": memory.available,
            "percent": memory.percent
        },
        "disk": {
            "total": disk.total,
            "used": disk.used,
            "free": disk.free,
            "percent": disk.percent
        },
        "cpu_cores": psutil.cpu_count(),
	"logs":log_result
    }
	
    docker_info = check_docker()
	
    data["status"] = {
        "cpu": check_status(data["cpu_percent"]),
        "memory": check_status(data["memory"]["percent"]),
        "disk": check_status(data["disk"]["percent"]),
	"docker": docker_info.get("status", "UNKNOWN")
    }
    statuses = data["status"].values()

    if "CRITICAL" in statuses:
        data["overall_status"] = "CRITICAL"
    elif "UNKNOWN" in statuses:
        data["overall_status"] = "UNKNOWN"
    elif "WARNING" in statuses:
        data["overall_status"] = "WARNING"
    else:
        data["overall_status"] = "OK"

    data["docker"] = docker_info

    return data

def save_json_report(data):
    os.makedirs(parents=True, exist_ok=True)

    report_path = report_path = REPORT_DIR / "health_report.json"

    with open(report_path, "w") as f:
        json.dump(data, f, indent=4)

    print(f"JSON report saved: {report_path}")

def save_markdown_report(data):
    os.makedirs(parents=True, exist_ok=True)

    report_path = report_path = REPORT_DIR / "health_report.md"

    logs = data.get("logs",{})

    with open(report_path, "w") as f:
        f.write("# Server Health Report\n\n")

        f.write(f"**Time:** {data['timestamp']}\n\n")
        f.write(f"**Overall Status:** {data['overall_status']}\n\n")

        f.write("## System Information\n\n")
        f.write("| Metric | Value | Status |\n")
        f.write("|---|---:|---|\n")

        f.write(
            f"| CPU | {data['cpu_percent']}% | "
            f"{data['status']['cpu']} |\n"
        )
        f.write(
            f"| Memory | {data['memory']['percent']}% | "
            f"{data['status']['memory']} |\n"
        )
        f.write(
            f"| Disk | {data['disk']['percent']}% | "
            f"{data['status']['disk']} |\n"
        )

        f.write("\n## Docker Containers\n\n")
        f.write("| Container | Status | Running |\n")
        f.write("|---|---|---|\n")

        for container in data["docker"]["containers"]:
            f.write(
                f"| {container['name']} | "
                f"{container['status']} | "
                f"{container['running']} |\n"
            )

	f.write("\n## Log Analysis\n\n")
	f.write(f"**Total Requests:** {logs.get('total_requests',0)}\n\n")
	f.write("| HTTP Status | Count |\n")
	f.write("|---|---:|\n")
	status_codes = logs.get("status_codes", {})
	for code, count in status_codes.items():
		f.write(f"| {code} | {count} |\n")

	f.write("\n### Top IP Addresses\n\n")
	f.write("| IP Address | Requests |\n")
	f.write("|---|---:|\n")
	IP_Address = logs.get("top_ips",[])
	for ip,count in IP_Address:
		f.write(f"| {ip} | {count} |\n")


    print(f"Markdown report saved: {report_path}")

if __name__ == "__main__":
    result = collect_system_info()
    print(json.dumps(result, indent=4))
    save_json_report(result)
    save_markdown_report(result)
    log_result = analyze_log("../../python-server-monitor/logs/access.log")
    print(log_result)
