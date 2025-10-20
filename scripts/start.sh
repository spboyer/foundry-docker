#!/bin/bash

echo "Starting Foundry Local Model Server..."

# Set environment variables
export PYTHONPATH=/app/src:$PYTHONPATH

# Load environment variables
if [ -f /app/config/.env ]; then
    export $(cat /app/config/.env | grep -v '^#' | xargs)
fi

# Check GPU availability
echo "Checking hardware..."
python3 -c "
import torch
print(f'CUDA available: {torch.cuda.is_available()}')
if torch.cuda.is_available():
    print(f'GPU count: {torch.cuda.device_count()}')
    print(f'GPU name: {torch.cuda.get_device_name(0)}')
print(f'CPU cores: {torch.get_num_threads()}')
"

# Pre-download model if not cached
echo "Checking model cache..."
python3 -c "
from transformers import AutoTokenizer
import os
model_name = os.getenv('MODEL_NAME', 'microsoft/DialoGPT-medium')
print(f'Pre-loading tokenizer for {model_name}...')
tokenizer = AutoTokenizer.from_pretrained(model_name, cache_dir='/app/huggingface/transformers')
print('Tokenizer loaded successfully!')
"

# Start the server
echo "Starting FastAPI server..."
cd /app/src
python3 main.py