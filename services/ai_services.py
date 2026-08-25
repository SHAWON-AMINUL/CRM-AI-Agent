import os
import requests
from dotenv import load_dotenv
#
load_dotenv()

HF_TOKEN = os.getenv("OPENAI_API_KEY")

API_URL = "https://router.huggingface.co/v1/chat/completions"

headers = {
    "Authorization": f"Bearer {HF_TOKEN}",
    "Content-Type": "application/json"
}

# --- Conversation Memory ---
# In-memory chat history stored as a list of message dicts.
# The system prompt always sits at index 0.
# MAX_HISTORY caps total entries (system + user/assistant messages).
MAX_HISTORY = 20

conversation_history = [
    {"role": "system", "content": "You are a helpful AI assistant."}
]


def get_ai_response(message):
    """Send a message with full conversation history so the model remembers context."""

    # Step 1: Append the new user message to history
    conversation_history.append({"role": "user", "content": message})

    payload = {
        "model": "Qwen/Qwen2.5-72B-Instruct",
        # Step 2: Send the FULL history (system + all past messages)
        "messages": conversation_history
    }

    try:
        response = requests.post(
            API_URL,
            headers=headers,
            json=payload
        )

        data = response.json()
        ai_reply = data["choices"][0]["message"]["content"]

        # Step 3: Append the assistant's reply so it's included in future requests
        conversation_history.append({"role": "assistant", "content": ai_reply})

        # Step 4: Trim history — keep system prompt (index 0) + latest 19 messages
        if len(conversation_history) > MAX_HISTORY:
            conversation_history[:] = [
                conversation_history[0]
            ] + conversation_history[-(MAX_HISTORY - 1):]

        return ai_reply

    except Exception:
        # If the API call fails, remove the user message we just added
        # so a failed call doesn't corrupt the history
        conversation_history.pop()
        raise