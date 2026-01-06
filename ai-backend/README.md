# Central AI Backend

A production-ready AI backend engine powered by FastAPI and Ollama. This system acts as a central intelligence hub, routing requests to specialized local LLMs based on intent.

## Features

- **Single Endpoint**: `POST /ai/execute`
- **Intelligent Routing**: Routes to `llama3`, `codellama`, or `phi3` based on the user's request.
- **Strict JSON Output**: Ensures all responses follow a predictable schema.
- **Security**: Bearer token authentication.

## Prerequisites

- Python 3.10+
- Ollama installed and running

## Setup

### 1. Install and Configure Ollama

1. Download Ollama from [ollama.com](https://ollama.com).
2. Start the Ollama server:
   ```bash
   ollama serve
   ```
3. Pull the required models:
   ```bash
   ollama pull llama3
   ollama pull codellama
   ollama pull phi3
   ```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configuration

You can configure the application using environment variables.
- `API_KEY`: Your secret API key (default: `default-insecure-key-change-me`)
- `OLLAMA_BASE_URL`: URL of Ollama instance (default: `http://localhost:11434`)

## Running the Application

```bash
cd ai-backend
uvicorn app.main:app --reload
```
The server will start at `http://localhost:8000`.

## API Usage

### Endpoint: `POST /ai/execute`

**Headers:**
- `Authorization: Bearer <API_KEY>`
- `Content-Type: application/json`

**Body:**
```json
{
  "statement": "Write a Python function to calculate the factorial of a number."
}
```

**Example Response:**
```json
{
  "domain": "coding",
  "task": "code_generation",
  "intent_summary": "User wants a Python function for factorial calculation.",
  "confidence": 0.98,
  "action_plan": [
    "Identify the language as Python",
    "Implement recursive or iterative factorial function",
    "Return the code"
  ],
  "output": "def factorial(n):\n    if n == 0:\n        return 1\n    else:\n        return n * factorial(n-1)",
  "warnings": []
}
```

## Architecture

- **`app/main.py`**: Entry point.
- **`app/router.py`**: API route handlers.
- **`app/model_router.py`**: Logic to classify intent and select models.
- **`app/ollama_client.py`**: Client to communicate with local Ollama instance.
- **`app/schemas.py`**: Pydantic models for request/response validation.
