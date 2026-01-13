import os
import requests
from dotenv import load_dotenv
load_dotenv()

GEMINI_API_KEY = os.getenv('GEMINI_API_KEY', '')
GEMINI_MODEL = 'gemini-1.5-flash'
GEMINI_URL = 'https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent'

def test_gemini():
    if not GEMINI_API_KEY:
        print("❌ GEMINI_API_KEY not set")
        return

    url = GEMINI_URL.format(model=GEMINI_MODEL)
    headers = {'Content-Type': 'application/json'}
    params = {'key': GEMINI_API_KEY}
    data = {
        'contents': [
            {'parts': [{'text': 'Say "Hello, Gemini API is working!"'}]}
        ]
    }

    try:
        r = requests.post(url, headers=headers, params=params, json=data, timeout=30)
        if r.status_code == 200:
            resp = r.json()
            text = resp['candidates'][0]['content']['parts'][0]['text']
            print(f"✅ Gemini responded: {text}")
        else:
            print(f"❌ Gemini error: {r.status_code} - {r.text}")
    except Exception as e:
        print(f"❌ Request failed: {str(e)}")

if __name__ == '__main__':
    test_gemini()
