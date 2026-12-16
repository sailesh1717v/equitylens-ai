import os
from pathlib import Path
from dotenv import load_dotenv
from groq import Groq

PROJECT_ROOT = Path(__file__).resolve().parent.parent
ENV_FILE = PROJECT_ROOT / "key.env"

load_dotenv(ENV_FILE)
api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    raise RuntimeError(
        "GROQ_API_KEY not found. Check your key.env file."
    )

client = Groq(api_key=api_key)

DEFAULT_MODEL = "openai/gpt-oss-120b"

def generate_response(
    system_prompt,
    user_prompt,
    model=DEFAULT_MODEL,
    temperature=0.2,
    max_tokens=1500
):
    """
    Generate an LLM response using the Groq API.
    """

    if not system_prompt or not system_prompt.strip():
        raise ValueError("System prompt cannot be empty.")
    if not user_prompt or not user_prompt.strip():
        raise ValueError("User prompt cannot be empty.")
    if temperature < 0 or temperature > 2:
        raise ValueError("Temperature must be between 0 and 2.")
    if max_tokens <= 0:
        raise ValueError("max_tokens must be greater than zero.")

    response = client.chat.completions.create(
        model=model,
        messages=[
            {
                "role": "system",
                "content": system_prompt
            },
            {
                "role": "user",
                "content": user_prompt
            }
        ],
        temperature=temperature,
        max_tokens=max_tokens
    )
    return response.choices[0].message.content
