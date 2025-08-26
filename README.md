# MCP Server for Text Extraction using IBM watsonx.ai

## Overview

watsonx.ai provides a service called Watson Document Understanding (WDU). This service will convert business documents that are in Image, PDF or Word Document format to a content in Open text based format. Its use in AI/NLP allows you to process these unstructured documents into many Agentic AI solutions for industry business standards.

WDU uses  (Optical Character Recoginition) with Tesseract based solution on scanned documents.

WDU extracts text, tables, and entities from documents in rich formats both machine generated and scanned

WDU supports the common input files and converts them to formats suitable for Gen-AI usage such as Markdown 


## Features

- Extracts text from unstructured documents uploaded in IBM COS buckets
- Documents are secure and not exposed externally
- MCP server with configurable transport modes (stdio, sse)
- MCP tool documentation for Agentic solutions


## Requirements

- Python 3.12+
- Dependencies:
  - `mcp>=1.4.1`
  - `httpx>=0.28.1`
  - `starlette>=0.46.1`
  - `uvicorn>=0.34.0`

## Getting Started

- Create .env file

Here is an example of .env file
```bash
# WatsonX credentials
LOCATION=us-south
API_KEY=********
PROJECT_ID=01a02b34-56cd-77e8-f9g0-1ae234iou1f

# COS credentials
COS_ENDPOINT_URL=s3.us-east.cloud-object-storage.appdomain.cloud
COS_ACCESS_KEY=******
COS_SECRET_KEY=******

# Buckets and files
BUCKET_NAME_SOURCE=source-documents-bucket
BUCKET_NAME_TARGET=target-documents-bucket
TARGET_PATH=target-path-folder-name/ #should always end with `/`

# Optional: Leave empty to auto-create
CONNECTION_ASSET_ID=
```


### Installation

1. Clone this repository:
   ```bash
   git clone https://github.com/pradeepkadiyala80/watsonx-document-extractor
   cd watsonx-document-extractor
   ```

2. Create a virtual environment and install dependencies:
   ```bash
   python -m venv .venv
   source .venv/bin/activate
   pip install -e .
   ```

### Running the MCP Server

```bash
# Run with stdio transport (for CLI tools)
python server.py --transport stdio

# Run with SSE transport (for web applications)
python server.py --transport sse --host 0.0.0.0 --port 8080
```

### Docker file

```bash
# Mac with an M1/M2/M3 chip (Apple Silicon)
docker build --platform linux/arm64 -t watsonx-extract .

# For Linux build
docker build --platform linux/amd64 -t watsonx-extract .

# Run the docker container
docker run -p 8181:8181 --env-file .env watsonx-extract:latest
