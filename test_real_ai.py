import requests

# Test backend status
response = requests.get("http://localhost:8002/api/gemini/status")
print("Backend Status:", response.json())

# Test real AI chat
chat_response = requests.post("http://localhost:8002/api/gemini/chat", params={
    "question": "What is ESG?",
    "context": "esg_analysis"
})
print("AI Response:", chat_response.json())
