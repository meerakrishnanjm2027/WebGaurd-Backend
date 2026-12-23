FROM python:3.10-slim

WORKDIR /app

# 1. Add build tools AND python headers (fixes source-build failures)
RUN apt-get update && apt-get install -y --no-install-recommends \
      build-essential gcc python3-dev \
    && rm -rf /var/lib/apt/lists/*

# 2. Upgrade pip + build backend BEFORE installing anything (fixes metadata-generation-failed)
RUN pip install --no-cache-dir --upgrade pip setuptools wheel

# 3. Copy requirements first (Docker layer cache)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 4. Copy the app
COPY . .

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
