import os
import sys

# Set environment variables before any imports
os.environ['GEMINI_API_KEY'] = 'AIzaSyByMyDAHmrg8AIMMzMUxuRXgBALQxDt1us'
os.environ['GEMINI_MODEL_ESG'] = 'gemini-2.5-flash'

# Now test the service
from app.services.gemini_esg import get_gemini_esg_service

print("Environment variables:")
print(f"GEMINI_API_KEY: {os.getenv('GEMINI_API_KEY')}")
print(f"GEMINI_MODEL_ESG: {os.getenv('GEMINI_MODEL_ESG')}")

service = get_gemini_esg_service()
print(f"\nService status:")
print(f"Mock mode: {service.mock_mode}")
print(f"Model: {service.model_name}")

# Test a real call
import asyncio

async def test_chat():
    result = await service.chat("What is ESG?")
    print(f"\nChat test:")
    print(f"Response: {result['answer'][:100]}...")
    print(f"Model: {result['model']}")

asyncio.run(test_chat())
