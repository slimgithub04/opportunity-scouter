"""
Server runner script with configuration
"""

import uvicorn
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

if __name__ == "__main__":
    host = os.getenv("API_HOST", "0.0.0.0")
    port = int(os.getenv("API_PORT", 8000))
    workers = int(os.getenv("API_WORKERS", 1))
    log_level = os.getenv("LOG_LEVEL", "info").lower()
    
    print(f"🚀 Starting Opportunity Scout API")
    print(f"📍 Host: {host}:{port}")
    print(f"👷 Workers: {workers}")
    print(f"📝 Log Level: {log_level}")
    print(f"📚 Docs: http://{host}:{port}/docs")
    print(f"🔄 ReDoc: http://{host}:{port}/redoc")
    
    uvicorn.run(
        "main:app",
        host=host,
        port=port,
        workers=workers,
        log_level=log_level,
        reload=True  # Set to False in production
    )
