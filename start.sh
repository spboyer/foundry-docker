#!/bin/bash

echo "🚀 Foundry Local Model Server - Quick Start Guide"
echo "================================================"
echo

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "❌ Docker is not running. Please start Docker first."
    exit 1
fi

echo "✅ Docker is running"

# Check if docker-compose is available
if ! command -v docker-compose > /dev/null 2>&1; then
    echo "❌ docker-compose is not installed. Please install it first."
    exit 1
fi

echo "✅ docker-compose is available"

# Create data directories
mkdir -p data/huggingface data/models logs
echo "✅ Created data directories"

# Make scripts executable
chmod +x scripts/*.sh
chmod +x client.py
echo "✅ Made scripts executable"

# Build and start the containers
echo
echo "🏗️  Building Docker containers..."
docker-compose build

echo
echo "🚀 Starting Foundry Local Model Server..."
docker-compose up -d

echo
echo "⏳ Waiting for the server to start (this may take a few minutes on first run)..."
echo "   The first startup will download the model (~1-2GB) which can take some time."

# Wait for server to be ready
timeout=300  # 5 minutes
elapsed=0
while [ $elapsed -lt $timeout ]; do
    if curl -s http://localhost:8000/health > /dev/null 2>&1; then
        echo
        echo "✅ Server is ready!"
        break
    fi
    echo -n "."
    sleep 5
    elapsed=$((elapsed + 5))
done

if [ $elapsed -ge $timeout ]; then
    echo
    echo "❌ Server did not start within 5 minutes. Check logs with:"
    echo "   docker-compose logs foundry-local"
    exit 1
fi

# Test the API
echo
echo "🧪 Testing the API..."
health_response=$(curl -s http://localhost:8000/health)
echo "Health check: $health_response"

echo
echo "🎉 Foundry Local Model Server is running!"
echo
echo "📋 Quick commands:"
echo "   • Test the API:           ./client.py"
echo "   • Run test examples:      ./client.py http://localhost:8000 test"
echo "   • Check logs:             docker-compose logs -f foundry-local"
echo "   • Stop server:            docker-compose down"
echo "   • API documentation:      http://localhost:8000/docs"
echo
echo "🌐 Server endpoints:"
echo "   • Health:                 http://localhost:8000/health"
echo "   • Chat completions:       http://localhost:8000/chat/completions"
echo "   • Text generation:        http://localhost:8000/generate"
echo
echo "📝 Example API call:"
echo '   curl -X POST http://localhost:8000/chat/completions \'
echo '     -H "Content-Type: application/json" \'
echo '     -d '"'"'{"message": "Hello!", "max_tokens": 100}'"'"''
echo

# Optionally start the interactive client
read -p "🤖 Start interactive chat? (y/N): " start_chat
if [[ $start_chat =~ ^[Yy]$ ]]; then
    echo
    python3 client.py
fi