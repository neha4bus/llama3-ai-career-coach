#!/usr/bin/env python3
"""
Test script to verify LLaMA3 connection
"""
import os
import requests
from dotenv import load_dotenv

load_dotenv()

LLAMA_API_URL = os.getenv("LLAMA_API_URL", "http://localhost:11434/api/generate")
LLAMA_MODEL = os.getenv("LLAMA_MODEL", "llama3")

def test_llama3_connection():
    """Test if LLaMA3 is accessible"""
    print(f"Testing LLaMA3 connection to: {LLAMA_API_URL}")
    print(f"Using model: {LLAMA_MODEL}")
    
    test_data = {
        "model": LLAMA_MODEL,
        "prompt": "Hello! Please respond with 'LLaMA3 is working correctly!'",
        "stream": False,
        "options": {
            "temperature": 0.3
        }
    }
    
    try:
        response = requests.post(LLAMA_API_URL, json=test_data, timeout=30)
        
        if response.status_code == 200:
            result = response.json()
            print("✅ SUCCESS! LLaMA3 is working!")
            print(f"Response: {result.get('response', 'No response field')}")
            return True
        else:
            print(f"❌ ERROR: HTTP {response.status_code}")
            print(f"Response: {response.text}")
            return False
            
    except requests.exceptions.ConnectionError:
        print("❌ CONNECTION ERROR: Cannot reach LLaMA3 API")
        print("💡 Try: ollama serve")
        return False
    except requests.exceptions.Timeout:
        print("❌ TIMEOUT: LLaMA3 is taking too long to respond")
        return False
    except Exception as e:
        print(f"❌ UNEXPECTED ERROR: {e}")
        return False

if __name__ == "__main__":
    print("🦙 LLaMA3 Connection Test")
    print("=" * 40)
    
    if test_llama3_connection():
        print("\n🎉 You're ready to run the Career Coach app!")
        print("Run: python app1.py")
    else:
        print("\n🔧 Setup required. Please check setup_llama3.md")