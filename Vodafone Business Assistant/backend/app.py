
import json
import re
import time
import requests
from pathlib import Path
from flask import Flask, request, jsonify
from flask_cors import CORS

app = Flask(__name__)

CORS(app, resources={
    r"/*": {"origins": "http://localhost:5173"}
})

BASE_DIR = Path(__file__).resolve().parent.parent
KNOWLEDGE_PATH = BASE_DIR / "KnowledgeBase.json"

with open(KNOWLEDGE_PATH, "r", encoding="utf-8") as file:
    knowledge = json.load(file)

sections = knowledge.get("sections", [])

if not isinstance(sections, list) or not sections:
    raise ValueError(
        "KnowledgeBase.json must contain a non-empty 'sections' list."
    )

print(f"Knowledge base loaded: {len(sections)} sections.")


def find_relevant_sections(user_message):

    words = re.findall(r"\b[a-z0-9]+\b", user_message.lower())

    stopwords = {
        "where", "what", "when", "how", "can", "could",
        "do", "does", "the", "a", "an", "i", "me", "my",
        "is", "are", "to", "in", "on", "for", "of",
        "and", "or", "please", "help", "with", "find",
        "this", "that", "it", "about", "tell", "explain",
        "purpose", "difference", "between"
    }

    keywords = set(words) - stopwords

    scored_sections = []
    message_lower = user_message.lower()

    for section in sections:

        name = section.get("screen", "")
        name_lower = name.lower()

        actions = section.get("actions", [])

        action_content = " ".join(
            f"{action.get('name', '')} {action.get('description', '')}"
            for action in actions
            if isinstance(action, dict)
        )

        fields = section.get("fields", [])

        content = " ".join([
            section.get("purpose", ""),
            section.get("navigation", ""),
            " ".join(fields),
            action_content
        ]).lower()

        score = 0

        if name_lower in message_lower:
            score += 10

        for word in keywords:

            if word in name_lower:
                score += 3

            elif word in content:
                score += 1

        if score > 0:
            scored_sections.append((score, section))

    scored_sections.sort(
        key=lambda item: item[0],
        reverse=True
    )

    return [
        item[1]
        for item in scored_sections[:2]
    ]


def is_navigation_question(message):

    words = set(re.findall(r"\b[a-z]+\b", message.lower()))

    navigation_words = {
        "where", "find", "located", "location",
        "access", "navigate", "reach"
    }

    return bool(words & navigation_words)


@app.route("/health", methods=["GET"])
def health():

    return jsonify({
        "status": "Backend is running"
    })


@app.route("/chat", methods=["POST"])
def chat():

    start_time = time.perf_counter()

    data = request.get_json(silent=True) or {}

    user_message = data.get("message", "").strip()

    if not user_message:
        return jsonify({
            "error": "Please enter a question."
        }), 400

    normalized_message = user_message.lower().strip()

    identity_phrases = [
        "who are you",
        "what are you",
        "what is your name",
        "what's your name",
        "whats your name",
        "what is your role",
        "what's your role",
        "what do you do",
        "introduce yourself"
    ]

    if any(
        phrase in normalized_message
        for phrase in identity_phrases
    ):

        answer = (
            "I am a Vodafone Business Platform Navigation "
            "Assistant, designed to help users understand "
            "and navigate the business platform."
        )

        print(
            f"Instant answer: "
            f"{time.perf_counter() - start_time:.3f} seconds"
        )

        return jsonify({"answer": answer})

    general_help_phrases = [
        "what can you help me with",
        "what can you do",
        "what can i do here",
        "what can i do on this platform",
        "what does this platform do",
        "what features are available",
        "what can i manage"
    ]

    if any(
        phrase in normalized_message
        for phrase in general_help_phrases
    ):

        section_list = "\n".join(
            f"- {section['screen']}: {section['purpose']}"
            for section in sections
        )

        answer = (
            "I'm here to help you understand and navigate "
            "the business platform.\n\n"
            "You can ask me about these sections:\n\n"
            f"{section_list}\n\n"
            "You can ask about their purposes, available actions, "
            "navigation, and the overall business flow."
        )

        print(
            f"Instant answer: "
            f"{time.perf_counter() - start_time:.3f} seconds"
        )

        return jsonify({"answer": answer})

    flow_phrases = [
        "business flow",
        "overall process",
        "overall workflow",
        "typical business flow"
    ]

    if any(
        phrase in normalized_message
        for phrase in flow_phrases
    ):

        flow = knowledge.get("typical_business_flow", [])

        if flow:

            answer = (
                "The typical business flow is:\n\n"
                + "\n".join(
                    f"{index}. {step}"
                    for index, step in enumerate(flow, start=1)
                )
            )

            print(
                f"Instant answer: "
                f"{time.perf_counter() - start_time:.3f} seconds"
            )

            return jsonify({"answer": answer})

    relevant_sections = find_relevant_sections(user_message)

    if (
        is_navigation_question(user_message)
        and relevant_sections
    ):

        section = relevant_sections[0]

        if section.get("navigation"):

            answer = (
                f"You can find {section['screen']} here:\n\n"
                f"{section['navigation']}"
            )

        else:

            answer = (
                f"I can help you with {section['screen']}. "
                "However, its exact navigation path isn't "
                "documented in the available platform information."
            )

        print(
            f"Instant answer: "
            f"{time.perf_counter() - start_time:.3f} seconds"
        )

        return jsonify({"answer": answer})

    scripts_question = "script" in normalized_message

    scripts_phrases = [
        "what can i do",
        "what actions",
        "available actions",
        "actions can i perform",
        "which buttons",
        "what buttons",
        "what capabilities"
    ]

    if (
        scripts_question
        and any(
            phrase in normalized_message
            for phrase in scripts_phrases
        )
    ):

        scripts_section = next(
            (
                section for section in sections
                if section["screen"].lower() == "scripts"
            ),
            None
        )

        if scripts_section:

            actions = scripts_section.get("actions", [])

            interface_action_names = {
                "add",
                "submit changes",
                "delete"
            }

            capabilities = []
            interface_actions = []

            for action in actions:

                action_name = action.get("name", "")

                if action_name.lower() in interface_action_names:
                    interface_actions.append(action_name)
                else:
                    capabilities.append(action_name)

            button_question = (
                "button" in normalized_message
                or "buttons" in normalized_message
            )

            if button_question:

                answer = (
                    "The documented interface actions in Scripts are:\n\n"
                    + "\n".join(
                        f"- {action}"
                        for action in interface_actions
                    )
                )

            else:

                answer = (
                    "In Scripts, you can:\n\n"
                    "Capabilities:\n"
                    + "\n".join(
                        f"- {item}"
                        for item in capabilities
                    )
                    + "\n\nAvailable interface actions:\n"
                    + "\n".join(
                        f"- {item}"
                        for item in interface_actions
                    )
                )

            print(
                f"Instant answer: "
                f"{time.perf_counter() - start_time:.3f} seconds"
            )

            return jsonify({"answer": answer})

    procedure_phrases = [
        "how do i",
        "how can i",
        "how to",
        "steps to",
        "step by step",
        "procedure for",
        "where do i click"
    ]

    if any(
        phrase in normalized_message
        for phrase in procedure_phrases
    ):

        section = (
            relevant_sections[0]
            if relevant_sections else None
        )

        if (
            not section
            or (
                not section.get("procedures")
                and not section.get("steps")
            )
        ):

            section_name = (
                section["screen"]
                if section else "this platform task"
            )

            answer = (
                f"The exact procedure for {section_name} "
                "isn't documented in the available platform "
                "information. I don't want to give you "
                "inaccurate instructions.\n\n"
                "I can explain its documented actions if that helps."
            )

            print(
                f"Instant answer: "
                f"{time.perf_counter() - start_time:.3f} seconds"
            )

            return jsonify({"answer": answer})

    if not relevant_sections:

        available_sections = ", ".join(
            section["screen"]
            for section in sections
        )

        answer = (
            "I can help with the business platform, but I couldn't "
            "identify the section related to your question.\n\n"
            f"Available sections: {available_sections}.\n\n"
            "Could you clarify which section you're asking about?"
        )

        print(
            f"Instant answer: "
            f"{time.perf_counter() - start_time:.3f} seconds"
        )

        return jsonify({"answer": answer})

    relevant_knowledge = {
        "sections": relevant_sections
    }

    system_message = """
You are the official Vodafone Business Platform Assistant.

PERSONALITY:
- Be professional, friendly, natural, and helpful.
- Speak clearly and directly.
- Avoid unnecessary greetings and filler.

RESPONSE RULES:
- Answer the actual question first.
- Keep answers concise and relevant.
- Use short bullet points when listing information.
- For comparisons, explain the main differences clearly.
- Use only the supplied business information.
- Never invent screens, buttons, fields, navigation paths, or procedures.
- Do not confuse capabilities with interface actions.
- If information is unavailable, say so clearly.
- Never claim to have performed an action.
- Do not repeat unnecessary information.
"""

    prompt = f"""
Business information:
{json.dumps(relevant_knowledge, ensure_ascii=False, separators=(",", ":"))}

User question:
{user_message}

Give a concise, accurate answer using only the supplied information.
"""

    try:

        ollama_start = time.perf_counter()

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
                    "num_predict": 140,
                    "num_ctx": 2048
                }
            },

            timeout=180
        )

        response.raise_for_status()

        result = response.json()

        answer = result["response"].strip()

        prompt_time = (
            result.get("prompt_eval_duration", 0) / 1e9
        )

        generation_time = (
            result.get("eval_duration", 0) / 1e9
        )

        prompt_tokens = result.get("prompt_eval_count", 0)

        generated_tokens = result.get("eval_count", 0)

        speed = (
            generated_tokens / generation_time
            if generation_time else 0
        )

        print("\n========== PERFORMANCE ==========")
        print(f"Prompt processing: {prompt_time:.2f} seconds")
        print(f"Prompt tokens: {prompt_tokens}")
        print(f"Generated tokens: {generated_tokens}")
        print(f"Generation speed: {speed:.2f} tokens/second")
        print(
            f"Total Ollama time: "
            f"{time.perf_counter() - ollama_start:.2f} seconds"
        )
        print("=================================\n")

        return jsonify({"answer": answer})

    except requests.exceptions.ConnectionError:

        return jsonify({
            "error": (
                "The AI service is unavailable. "
                "Please check that Ollama is running."
            )
        }), 503

    except requests.exceptions.Timeout:

        return jsonify({
            "error": (
                "The assistant took too long to respond. "
                "Please try again."
            )
        }), 504

    except requests.exceptions.RequestException:

        return jsonify({
            "error": (
                "Something went wrong while contacting the assistant."
            )
        }), 500

    except (KeyError, ValueError):

        return jsonify({
            "error": "The assistant returned an unexpected response."
        }), 500


if __name__ == "__main__":

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=False
    )
