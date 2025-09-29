#!/bin/bash

# RAG System Startup Script

echo "🚀 Starting RAG System..."
echo ""

# Check if .env exists
if [ ! -f .env ]; then
    echo "⚠️  .env file not found. Creating from .env.example..."
    cp .env.example .env
    echo "✅ Created .env file. Please edit it with your configuration."
    echo ""
fi

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "❌ Docker is not running. Please start Docker first."
    exit 1
fi

echo "✅ Docker is running"
echo ""

# Build and start services
echo "📦 Building and starting services..."
docker-compose up --build -d

echo ""
echo "⏳ Waiting for services to be ready..."
sleep 10

# Check service health
echo ""
echo "🔍 Checking service health..."

# Check PostgreSQL
if docker-compose ps postgres | grep -q "Up"; then
    echo "✅ PostgreSQL is running"
else
    echo "❌ PostgreSQL failed to start"
fi

# Check API
if docker-compose ps api | grep -q "Up"; then
    echo "✅ FastAPI is running"
else
    echo "❌ FastAPI failed to start"
fi

# Check Streamlit
if docker-compose ps streamlit | grep -q "Up"; then
    echo "✅ Streamlit is running"
else
    echo "❌ Streamlit failed to start"
fi

echo ""
echo "🎉 RAG System is ready!"
echo ""
echo "Access the services at:"
echo "  📊 Streamlit UI:  http://localhost:8501"
echo "  🔌 FastAPI Docs:  http://localhost:8000/docs"
echo "  🗄️  PostgreSQL:    localhost:5432"
echo ""
echo "To view logs:"
echo "  docker-compose logs -f"
echo ""
echo "To stop the system:"
echo "  docker-compose down"
echo ""