import requests
import json

# Force refresh the Gemini service
try:
    response = requests.post("http://localhost:8002/api/gemini/refresh")
    print("Refresh Response:", response.json())
    
    # Check status after refresh
    status_response = requests.get("http://localhost:8002/api/gemini/status")
    print("Status after refresh:", status_response.json())
    
    # Test real AI
    chat_response = requests.post("http://localhost:8002/api/gemini/chat", params={
        "question": "What is ESG?",
        "context": "esg_analysis"
    })
    print("Chat Response:", chat_response.json())
    
except Exception as e:
    print(f"Error: {e}")
    print("Make sure the backend server is restarted with the new configuration")
