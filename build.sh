#!/usr/bin/env bash
set -e

echo "==> Installing Tesseract OCR system package..."
apt-get update -qq && apt-get install -y tesseract-ocr tesseract-ocr-eng

echo "==> Installing Python dependencies..."
pip install -r requirements.txt

echo "==> Build complete"
