import os
import sys

# Set environment variables before any imports
os.environ['GEMINI_API_KEY'] = 'AIzaSyByMyDAHmrg8AIMMzMUxuRXgBALQxDt1us'
os.environ['GEMINI_MODEL_ESG'] = 'gemini-2.5-flash'

# Now start the server
if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8002, reload=True)
