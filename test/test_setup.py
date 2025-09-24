#!/usr/bin/env python3
"""
test_setup.py - Quick test of your configuration
Run: python test_setup.py
"""
import os
from dotenv import load_dotenv

def test_llm_setup():
    """Test LLM configuration"""
    provider = os.getenv("LLM_PROVIDER", "none").lower()
    print(f"🤖 LLM Provider: {provider}")
    
    if provider == "google":
        key = os.getenv("GOOGLE_API_KEY", "")
        if key.startswith("AIza"):
            print("✅ Google API key looks valid")
            try:
                import google.generativeai as genai
                genai.configure(api_key=key)
                model = genai.GenerativeModel("gemini-1.5-flash")
                response = model.generate_content("Say 'API test successful' in exactly those words")
                if "API test successful" in response.text:
                    print("✅ Google API working!")
                else:
                    print("⚠️  Google API connected but response unexpected")
            except Exception as e:
                print(f"❌ Google API error: {e}")
        else:
            print("❌ Google API key missing or invalid format")
    
    elif provider == "openai":
        key = os.getenv("OPENAI_API_KEY", "")
        if key.startswith("sk-"):
            print("✅ OpenAI API key format looks valid")
        else:
            print("❌ OpenAI API key missing or invalid format")
    
    else:
        print("⚠️  No LLM provider configured - will use rule-based summaries")

def test_email_setup():
    """Test email configuration"""
    send_email = os.getenv("SEND_EMAIL", "false").lower() == "true"
    
    if not send_email:
        print("📧 Email disabled (SEND_EMAIL=false)")
        return
    
    sender = os.getenv("SENDER_EMAIL", "")
    password = os.getenv("SENDER_PASSWORD", "")
    recipients = os.getenv("RECIPIENT_EMAILS", "")
    
    if sender and password and recipients:
        print("✅ Email configuration present")
        if "@gmail.com" in sender and len(password) == 16:
            print("✅ Gmail app password format looks correct")
        elif "@gmail.com" in sender:
            print("⚠️  Gmail detected but password doesn't look like app password")
    else:
        print("❌ Email configuration incomplete")

def main():
    load_dotenv()
    print("🔧 Testing HN Agent Configuration\n")
    
    test_llm_setup()
    print()
    test_email_setup()
    print()
    
    print("🚀 Ready to test! Try: python agent.py")

if __name__ == "__main__":
    main()