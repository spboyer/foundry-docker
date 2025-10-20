#!/bin/bash

echo "Testing Foundry Local Model Server..."

# Wait for server to start
sleep 10

# Test health endpoint
echo "Testing health endpoint..."
curl -X GET http://localhost:8000/health

echo -e "\n\nTesting chat completion..."
curl -X POST http://localhost:8000/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Hello, how are you?",
    "max_tokens": 100,
    "temperature": 0.7
  }'

echo -e "\n\nTesting text generation..."
curl -X POST http://localhost:8000/generate \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Explain artificial intelligence in simple terms.",
    "max_tokens": 150,
    "temperature": 0.8
  }'

echo -e "\n\nTest completed!"