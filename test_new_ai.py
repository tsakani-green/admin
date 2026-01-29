import requests
import subprocess
import time

# Wait a moment for server to be fully ready
time.sleep(2)

# Test backend status
try:
    response = requests.get("http://localhost:8002/api/gemini/status")
    status = response.json()
    print("Backend Status:", status)
    
    # Test real AI chat
    chat_response = requests.post("http://localhost:8002/api/gemini/chat", params={
        "question": "What is ESG?",
        "context": "esg_analysis"
    })
    chat = chat_response.json()
    print("AI Response:", chat)
    
    # Check if we're using real AI
    if not status.get('mock_mode', True):
        print("\n✅ SUCCESS: Real Gemini AI is working!")
        print(f"Model: {chat.get('model', 'unknown')}")
        print(f"Response preview: {chat.get('answer', '')[:100]}...")
    else:
        print("\n❌ Still using mock mode")
        
except Exception as e:
    print(f"Error: {e}")
