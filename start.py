#!/usr/bin/env python3
"""
Startup script for the Requirements Elicitation API
"""
import os
import sys
from dotenv import load_dotenv

def check_environment():
    """Check if the environment is properly configured"""
    load_dotenv()
    
    openai_key = os.getenv('OPENAI_API_KEY')
    if not openai_key or openai_key == 'your_openai_api_key_here':
        print("⚠️  Warning: OPENAI_API_KEY not set in .env file")
        print("   Please add your OpenAI API key to the .env file")
        print("   The application may not work properly without it.")
        return False
    return True

def main():
    print("🚀 Requirements Elicitation API - Starting Up")
    print("=" * 50)
    
    # Check environment
    env_ok = check_environment()
    if not env_ok:
        response = input("Continue anyway? (y/n): ")
        if response.lower() != 'y':
            print("❌ Startup cancelled. Please configure your .env file first.")
            sys.exit(1)
    
    print("✅ Environment check complete")
    print("🌐 Starting FastAPI server...")
    print("📋 API Documentation: http://127.0.0.1:8000/docs")
    print("📚 ReDoc Documentation: http://127.0.0.1:8000/redoc")
    print("🧪 To run tests: python test_api.py")
    print()
    
    # Import and run the main app
    from main import app
    import uvicorn
    
    port = int(os.getenv("APP_PORT", 8000))
    host = os.getenv("APP_HOST", "127.0.0.1")
    debug = os.getenv("DEBUG", "True").lower() == "true"
    
    uvicorn.run(
        app,
        host=host,
        port=port,
        reload=debug,
        log_level="info"
    )

if __name__ == "__main__":
    main()