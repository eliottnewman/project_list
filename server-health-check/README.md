# Server Health Check & Monitoring

## 1. Project Overview

This project is a Linux server health monitoring and log analysis system.

It combines Python scripts and Docker-based monitoring tools to collect system information, analyze access logs, and monitor server metrics.

## 2. Features

### Python Health Check
- Monitor CPU usage.
- Monitor memory usage.
- Monitor disk usage.
- Check Docker container status.
- Generate JSON health reports.
- Generate Markdown health reports.

### Log Analysis
- Parse Nginx access logs.
- Count HTTP status codes.
- Identify top IP addresses.
- Count 4xx and 5xx errors.

### Docker Monitoring
- Prometheus for metrics collection.
- Grafana for monitoring dashboards.
- Node Exporter for Linux system metrics.

## 3. Project Structure

```text
server-health-check/
├── monitoring/
├── reports/
├── scripts/
├── .venv/
├── README.md
└── requirements.txt
```

## 4. Requirements

- Debian 12 or another Linux distribution.
- Python 3.
- Docker.
- Docker Compose.
- Prometheus.
- Grafana.
- Node Exporter.

## 5. Installation

Clone the repository:

```bash
git clone https://github.com/eliottnewman/project_list.git
cd project_list/server-health-check
```

Create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install Python dependencies:

```bash
pip install -r requirements.txt
```

## 6. Start Monitoring Services

Start Prometheus, Grafana, and Node Exporter:

```bash
cd monitoring
docker-compose up -d
```

Check running containers:

```bash
docker ps
```

## 7. Run Health Check

Go to the scripts directory:

```bash
cd ../scripts
python server_health_check.py
```

The script collects system information, checks Docker containers, analyzes access logs, and generates reports.

## 8. Reports

Generated reports are stored in the `reports/` directory.

- `health_report.json`: Structured health check results.
- `health_report.md`: Human-readable health report.

## 9. Python Dependencies

See `requirements.txt` for the required Python packages.
