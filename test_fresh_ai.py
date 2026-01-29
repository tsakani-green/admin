import requests
import importlib
import sys

# Force reload of modules to get fresh instance
if 'app.services.gemini_esg' in sys.modules:
    importlib.reload(sys.modules['app.services.gemini_esg'])
if 'app.api.gemini_ai' in sys.modules:
    importlib.reload(sys.modules['app.api.gemini_ai'])

# Test backend status
response = requests.get("http://localhost:8002/api/gemini/status")
print("Backend Status:", response.json())

# Test real AI chat
chat_response = requests.post("http://localhost:8002/api/gemini/chat", params={
    "question": "What is ESG?",
    "context": "esg_analysis"
})
print("AI Response:", chat_response.json())
