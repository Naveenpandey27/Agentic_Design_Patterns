"""
Central model setup — using Groq.

Groq runs open models (Llama, Qwen, etc.) very fast and has a free tier, which makes
it great for reflection loops that call the model several times per task.

Model names on Groq change over time. If you ever get a "model decommissioned" error,
just pick a current one from https://console.groq.com/docs/models and set it below.
"""
from dotenv import load_dotenv
from langchain.chat_models import init_chat_model

load_dotenv()  # reads GROQ_API_KEY from your .env

# A fast, capable default. Swap for any current Groq model if this one is retired.
MODEL = "groq:llama-3.3-70b-versatile"
# Prefer another provider?  (pip install langchain-openai / langchain-anthropic)
#   MODEL = "openai:gpt-4o-mini"
#   MODEL = "anthropic:claude-haiku-4-5"


def get_llm(model: str = MODEL, temperature: float = 0.7):
    """Return a chat model instance."""
    return init_chat_model(model, temperature=temperature)
