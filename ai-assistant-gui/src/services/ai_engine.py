import os
from pathlib import Path

import requests
from dotenv import load_dotenv

from core.memory import get_conversations


ENV_FILE = Path(__file__).resolve().parents[1] / ".env"
load_dotenv(ENV_FILE)

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"
MODEL_NAME = "llama-3.1-8b-instant"


def build_history():
    conversations = get_conversations()
    messages = []

    for convo in conversations[-10:]:
        user_text = str(convo.get("user", "")).strip()
        ai_text = str(convo.get("ai", "")).strip()

        if user_text:
            messages.append(f"User: {user_text}")
        if ai_text:
            messages.append(f"AI: {ai_text}")

    return "\n".join(messages)


def ask_ai(prompt, use_history=True, system_prompt="You are Study Assistant, a helpful AI assistant."):
    if not isinstance(prompt, str):
        prompt = str(prompt)

    if not prompt.strip():
        return "I didn't hear anything. How can I help?"

    if not GROQ_API_KEY:
        return "Groq API key not set. Add GROQ_API_KEY to .env."

    try:
        history = build_history() if use_history else ""
        messages = [{"role": "system", "content": system_prompt}]

        if history:
            for convo in history.split("\n"):
                if convo.startswith("User:"):
                    messages.append({"role": "user", "content": convo[5:]})
                elif convo.startswith("AI:"):
                    messages.append({"role": "assistant", "content": convo[3:]})

        messages.append({"role": "user", "content": prompt})

        response = requests.post(
            GROQ_URL,
            headers={
                "Authorization": f"Bearer {GROQ_API_KEY}",
                "Content-Type": "application/json",
            },
            json={
                "model": MODEL_NAME,
                "messages": messages,
                "max_tokens": 500,
            },
            timeout=30,
        )

        if response.status_code == 200:
            data = response.json()
            return data["choices"][0]["message"]["content"].strip()

        raise Exception(f"Groq error: {response.status_code} - {response.text}")
    except Exception as exc:
        print("Groq Error:", exc)
        return "AI service not available right now."


def test_api():
    if not GROQ_API_KEY:
        return "Groq API key not set. Add GROQ_API_KEY to .env."
    try:
        response = requests.post(
            GROQ_URL,
            headers={
                "Authorization": f"Bearer {GROQ_API_KEY}",
                "Content-Type": "application/json",
            },
            json={
                "model": MODEL_NAME,
                "messages": [{"role": "user", "content": "Hello, this is a test."}],
                "max_tokens": 50,
            },
            timeout=10,
        )
        if response.status_code == 200:
            data = response.json()
            return "Groq working: " + data["choices"][0]["message"]["content"].strip()
        return f"Groq error: {response.status_code} - {response.text}"
    except Exception as exc:
        return f"Groq test failed: {exc}"
