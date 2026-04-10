#!/usr/bin/env python3
"""
Environment test script for LangGraph Studio
"""
import os
from dotenv import load_dotenv

def test_environment():
    """Test environment variable loading"""
    print("🔍 Testing Environment Variables")
    print("=" * 40)
    
    # Load .env file
    load_dotenv()
    
    # Check OpenAI API Key
    openai_key = os.getenv("OPENAI_API_KEY")
    if openai_key:
        print(f"✅ OPENAI_API_KEY found: {openai_key[:15]}...")
    else:
        print("❌ OPENAI_API_KEY not found")
    
    # Check LangChain API Key
    langchain_key = os.getenv("LANGCHAIN_API_KEY")
    if langchain_key:
        print(f"✅ LANGCHAIN_API_KEY found: {langchain_key[:15]}...")
    else:
        print("ℹ️  LANGCHAIN_API_KEY not set (optional)")
    
    # Check other variables
    print(f"\n📋 Other Environment Variables:")
    print(f"   APP_HOST: {os.getenv('APP_HOST', 'not set')}")
    print(f"   APP_PORT: {os.getenv('APP_PORT', 'not set')}")
    print(f"   DEBUG: {os.getenv('DEBUG', 'not set')}")
    print(f"   LANGCHAIN_TRACING_V2: {os.getenv('LANGCHAIN_TRACING_V2', 'not set')}")
    
    # Test LLM initialization
    print(f"\n🤖 Testing LLM Initialization:")
    try:
        from studio_workflow import initialize_llm
        llm = initialize_llm()
        if llm:
            print("✅ LLM initialized successfully!")
        else:
            print("❌ LLM initialization failed")
    except Exception as e:
        print(f"❌ Error testing LLM: {e}")

if __name__ == "__main__":
    test_environment()