FROM python:3.11-slim

# Install tesseract system binary
RUN apt-get update && apt-get install -y \
    tesseract-ocr \
    tesseract-ocr-eng \
    libglib2.0-0 \
    libsm6 \
    libxext6 \
    libxrender-dev \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8501
EXPOSE 5001

CMD streamlit run app_final.py \
    --server.port=$PORT \
    --server.address=0.0.0.0 \
    --server.headless=true
