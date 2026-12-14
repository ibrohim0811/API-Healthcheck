FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# Agar psycopg2 yoki kompilatsiya talab qilinadigan kutubxonalar bo'lsa
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

COPY . .

# Asosiy ilovani ishga tushirish (FastAPI / Uvicorn misolida)
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]