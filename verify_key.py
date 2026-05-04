import os
from dotenv import load_dotenv
import google.generativeai as genai
from groq import Groq
from mistralai.client import Mistral

# 1. Force load the .env file
print("--- LOADING .ENV FILE ---")
loaded = load_dotenv() 
print(f"Did .env load? {loaded}")

def test_google():
    api_key = os.environ.get("GOOGLE_API_KEY")
    if not api_key:
        print("❌ GOOGLE: Key not found.")
        return
    print(f"✅ GOOGLE: Key found.")
    try:
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel('gemini-2.5-flash')
        response = model.generate_content("Say 'OK'")
        print(f"✅ GOOGLE SUCCESS: {response.text.strip()}")
    except Exception as e:
        print(f"❌ GOOGLE ERROR: {e}")

def test_groq():
    api_key = os.environ.get("GROQ_API_KEY")
    if not api_key:
        print("❌ GROQ: Key not found.")
        return
    print(f"✅ GROQ: Key found.")
    try:
        client = Groq(api_key=api_key)
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{"role": "user", "content": "Say 'OK'"}],
            max_tokens=5
        )
        print(f"✅ GROQ SUCCESS: {response.choices[0].message.content.strip()}")
    except Exception as e:
        print(f"❌ GROQ ERROR: {e}")

def test_mistral():
    api_key = os.environ.get("MISTRAL_API_KEY")
    if not api_key:
        print("❌ MISTRAL: Key not found.")
        return
    print(f"✅ MISTRAL: Key found.")
    try:
        client = Mistral(api_key=api_key)
        response = client.chat.complete(
            model="mistral-large-latest",
            messages=[{"role": "user", "content": "Say 'OK'"}],
            max_tokens=10
        )
        print(f"✅ MISTRAL SUCCESS: {response.choices[0].message.content.strip()}")
    except Exception as e:
        print(f"❌ MISTRAL ERROR: {e}")

print("\n--- TESTING CONNECTIONS ---")
test_google()
test_groq()
test_mistral()