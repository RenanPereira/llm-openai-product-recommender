FROM python:3.10-slim

# Set working directory to project root (so `database` is importable)
WORKDIR /app

# Copy and install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy everything (including the `database/` directory)
COPY . .
