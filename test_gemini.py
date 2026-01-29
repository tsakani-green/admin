import asyncio
from app.services.gemini_esg import gemini_esg_service

async def test():
    print(f"Mock mode: {gemini_esg_service.mock_mode}")
    print(f"Model: {gemini_esg_service.model_name}")
    
    result = await gemini_esg_service.chat("What is ESG?")
    print(f"Response: {result['answer'][:100]}...")
    print(f"Model: {result['model']}")

if __name__ == "__main__":
    asyncio.run(test())
