FROM python:3.10-slim

WORKDIR /app

# Install system dependencies (uncomment if your ML model requires C-libraries like libgomp)
# RUN apt-get update && apt-get install -y build-essential && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Expose the port Render/Railway expects (8000 is standard for FastAPI)
EXPOSE 8000

# Run the application
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
