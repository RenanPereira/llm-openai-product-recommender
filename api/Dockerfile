# Use an official Python image
FROM python:3.10-slim

# Set environment variables
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Install system dependencies
RUN apt-get update && apt-get install -y \
    jq \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies
RUN pip install --upgrade pip && \
    pip install pandas openpyxl pymongo fastapi uvicorn && \
    pip install python-dotenv

# Set working directory
WORKDIR /app

# Copy the local folder "recommender" into the container
COPY recommender/ ./recommender/

# Change working directory to recommender
WORKDIR /app/recommender

# Expose port (default FastAPI port)
EXPOSE 8000

# Command to run the app
CMD ["uvicorn", "main:app", "--reload", "--host", "0.0.0.0"]

