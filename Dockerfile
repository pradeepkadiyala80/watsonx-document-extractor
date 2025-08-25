# Use official Python image for ARM64 (Apple Silicon)
FROM --platform=linux/arm64 python:3.12-slim

# Set working directory
WORKDIR /app

# Copy project files
COPY . .

# Install system dependencies
RUN apt-get update && apt-get install -y \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Upgrade pip and install dependencies from pyproject.toml
RUN pip install --upgrade pip setuptools wheel && \
    pip install .

# Expose port for SSE
EXPOSE 8181

# Default command
CMD ["python", "server.py", "--transport", "sse", "--host", "0.0.0.0", "--port", "8181"]
