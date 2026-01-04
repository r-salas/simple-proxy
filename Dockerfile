# Use Python 3.14.2 slim image as base
FROM python:3.14.2-slim

# Set working directory
WORKDIR /app

# Install system dependencies, including ca-certificates
RUN apt-get update && apt-get install -y \
    chromium-driver  && \
    rm -rf /var/lib/apt/lists/*

# Copy requirements file
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application files
COPY . .

# Expose port 8000 (FastAPI default)
EXPOSE 8000

# Run the application with uvicorn
CMD ["fastapi", "run", "--port", "8000"]
