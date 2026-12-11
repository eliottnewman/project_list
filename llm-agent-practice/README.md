
# LLM Agent Practice

A Python-based server monitoring assistant powered by the DeepSeek API.

## Project Overview

This project explores how to integrate an LLM API with Python server monitoring tools.

## Features

### Day 15 - LLM API Integration
- Connect to DeepSeek Chat API
- Load API keys using environment variables
- Collect server information using psutil

### Day 16 - Structured Output
- Parse JSON responses
- Validate AI-generated data using Pydantic
- Handle API and validation errors

### Day 17 - Tool Calling
- Define Python tools using Function Schema
- Let the AI select available tools
- Execute Python functions based on tool calls
- Return tool results to the AI for final analysis

## Requirements

- Python 3.11+
- DeepSeek API Key

## Installation

Clone the repository:

```bash
git clone YOUR_REPOSITORY_URL
cd llm-agent-practice
```

Create a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Configure your API key:

```bash
cp .env.example .env
```

Edit `.env` and add your own DeepSeek API key.

## Run

```bash
python main.py
```

For the Tool Calling demonstration:

```bash
python main_sec.py
```

## Security

Never upload your real `.env` file or API key to GitHub.
