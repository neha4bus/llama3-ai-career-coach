# 🦙 LLaMA3 AI Career & Admissions Coach

An AI-powered career and admissions coaching app specifically designed for immigrants and first-generation students, now powered by LLaMA3!

## 🌟 What's New in LLaMA3 Version

- **Local AI Processing**: Run completely offline with Ollama
- **Privacy First**: No data sent to external services
- **Customizable**: Use any LLaMA3 variant or API
- **Mock Mode**: Works even without LLaMA3 setup for testing

## 🚀 Quick Start

### Method 1: With LLaMA3 (Recommended)

1. **Install Ollama:**
   ```bash
   curl -fsSL https://ollama.ai/install.sh | sh
   # or on Windows: winget install ollama
   ```

2. **Setup LLaMA3:**
   ```bash
   ollama serve
   ollama pull llama3
   ```

3. **Install and run:**
   ```bash
   pip install -r requirements.txt
   python test_llama3.py  # Test connection
   python app1.py         # Start the app
   ```

### Method 2: Mock Mode (Testing Only)

```bash
pip install -r requirements.txt
python app1.py  # Will use mock responses
```

## 🎯 Features

- **Career Bridge**: Resume optimization with cultural awareness
- **Academic Dreams**: Essay coaching for admissions
- **LLaMA3 Powered**: Advanced language understanding
- **Social Impact Focus**: Designed for immigrant success

## 📊 Social Impact

This app addresses the 68% success gap between native and immigrant students by providing:
- Free 24/7 access to career guidance
- Culturally-aware coaching
- Professional resume formatting
- Essay structure and writing help

## 🔧 Configuration

Edit `.env` file:
```bash
LLAMA_API_URL=http://localhost:11434/api/generate
LLAMA_MODEL=llama3
```

## 🛡️ Privacy & Security

- **No data storage**: Conversations aren't saved
- **Local processing**: Works completely offline
- **Anonymous usage**: No personal info required
- **Open source**: Transparent and auditable

## 🤝 Contributing

1. Fork the repository
2. Make your changes
3. Test with `python test_llama3.py`
4. Submit a pull request

Built for AI for Social Good Hackathon 2026 🎯