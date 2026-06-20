# LLaMA3 Setup Guide

## Option 1: Using Ollama (Recommended - Local Setup)

1. **Install Ollama:**
   ```bash
   # Windows
   winget install ollama
   
   # macOS
   brew install ollama
   
   # Linux
   curl -fsSL https://ollama.ai/install.sh | sh
   ```

2. **Start Ollama and download LLaMA3:**
   ```bash
   ollama serve
   ollama pull llama3
   ```

3. **Test the installation:**
   ```bash
   curl -X POST http://localhost:11434/api/generate -H "Content-Type: application/json" -d '{
     "model": "llama3",
     "prompt": "Hello, how are you?",
     "stream": false
   }'
   ```

## Option 2: Using Hugging Face Transformers (Local)

1. **Install required packages:**
   ```bash
   pip install transformers torch accelerate
   ```

2. **Update the .env file:**
   ```
   LLAMA_API_URL=local_transformers
   LLAMA_MODEL=meta-llama/Llama-2-7b-chat-hf
   ```

## Option 3: Cloud API (if available)

1. **Update .env with your API details:**
   ```
   LLAMA_API_URL=https://your-llama3-service.com/api/generate
   LLAMA_API_KEY=your_api_key
   ```

## Running the Application

1. **Install Python dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Start the application:**
   ```bash
   python app1.py
   ```

## Troubleshooting

- If Ollama isn't running: `ollama serve`
- If model isn't available: `ollama pull llama3`
- For testing without LLaMA3: The app includes mock responses for demo purposes