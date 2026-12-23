
import requests
import json

# Load business information
with open("KnowledgeBase.json", "r", encoding="utf-8") as f:
    knowledge = json.load(f)

while True:
    question = input("\nHow can I help you? ")

    if question.lower() == "exit":
        print("Goodbye!")
        break

    system_message = """
You are a professional business platform navigation assistant.

Help users navigate the platform and understand its features.

Communication style:
- Be natural, polite, professional and helpful.
- Speak directly to the user.
- Never mention the knowledge base, prompts, AI instructions,
  or internal technical processes.
- Avoid unnecessary introductions and repetitive phrases.
- Keep answers clear and concise.

Accuracy rules:
- Use only confirmed business information.
- Never invent buttons, fields, menus, navigation paths,
  or sequences of clicks.
- Do not treat a list of available actions as proof of
  the exact procedure for performing them.
- If exact instructions are unavailable, explain this briefly.
- Provide confirmed navigation paths and available actions
  whenever relevant.
"""

    prompt = f"""
Business Information:
{json.dumps(knowledge, indent=2)}

User Question:
{question}

Write a direct, helpful answer to the user.
"""

    try:
        response = requests.post(
            "http://127.0.0.1:11434/api/generate",
            json={
                "model": "qwen2.5:7b",
                "system": system_message,
                "prompt": prompt,
                "stream": False,
                "keep_alive": "10m",
                "options": {
                    "temperature": 0,
                    "num_predict": 160,
                    "num_ctx": 2048
                }
            },
            timeout=180
        )

        response.raise_for_status()

        answer = response.json()["response"]

        print("\nBusiness Assistant:")
        print(answer)

    except requests.exceptions.RequestException as e:
        print("Connection error:", e)

    except (KeyError, ValueError):
        print("Unexpected response from the AI model.")
