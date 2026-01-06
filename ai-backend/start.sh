#!/bin/bash

# Simple script to run the backend locally or for testing on VPS

# 1. Activate virtual environment
if [ -d "venv" ]; then
    source venv/bin/activate
else
    echo "Creating virtual environment..."
    python3 -m venv venv
    source venv/bin/activate
    pip install -r requirements.txt
fi

# 2. Check if Ollama is running
if ! curl -s http://localhost:11434/api/tags > /dev/null; then
    echo "WARNING: Ollama does not seem to be running at http://localhost:11434"
    echo "Please start Ollama first."
fi

# 3. Run the server
echo "Starting AI Backend on port 8000..."
export API_KEY=${API_KEY:-"default-insecure-key-change-me"}
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
