import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage, AIMessage

load_dotenv()
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
if not GROQ_API_KEY:
    raise ValueError("GROQ_API_KEY is not set in the environment variables. Please check your .env file.")

MODEL_CANDIDATES = [
    "openai/gpt-oss-20b",
    "openai/gpt-oss-120b",
    "qwen/qwen3.8-27b",
    "groq/compound-mini",
    "allam-2-7b",
]


def _build_llm():
    last_error = None
    for model_name in MODEL_CANDIDATES:
        try:
            return ChatGroq(
                model=model_name,
                groq_api_key=GROQ_API_KEY,
                temperature=0.7,
            )
        except Exception as exc:  # pragma: no cover - fallback behavior only
            last_error = exc
    raise RuntimeError(f"No compatible Groq model was available. Last error: {last_error}")


llm = _build_llm()
session_memory_map = {}


def get_response(session_id: str, user_query: str) -> str:
    history = session_memory_map.setdefault(session_id, [])
    history.append(HumanMessage(content=user_query))

    try:
        response = llm.invoke(history)
        answer = response.content if hasattr(response, "content") else str(response)
    except Exception:
        answer = (
            "I’m temporarily unable to generate a response because the AI model service "
            "is unavailable. Please try again in a moment."
        )

    history.append(AIMessage(content=answer))
    return answer

