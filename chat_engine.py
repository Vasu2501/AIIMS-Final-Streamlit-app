import os
from pathlib import Path
from dotenv import load_dotenv

try:
    from langchain_groq import ChatGroq
    from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
except Exception:  # pragma: no cover - fallback for offline/local usage
    ChatGroq = None
    HumanMessage = None
    AIMessage = None
    SystemMessage = None

load_dotenv(dotenv_path=Path(__file__).resolve().parent / ".env")
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

MODEL_CANDIDATES = [
    "openai/gpt-oss-20b",
    "openai/gpt-oss-120b",
    "moonshotai/kimi-k2-instruct",
    "llama-3.3-70b-versatile",
    "llama-3.1-8b-instant",
]

SYSTEM_PROMPT = (
    "You are a calm, compassionate, and practical mental wellness assistant for a medical environment. "
    "Respond with warm, supportive, non-judgmental guidance. Give detailed but concise steps, prioritize grounding, coping, and self-care, "
    "and suggest reaching out to a trusted person or mental health professional when needed. "
    "Do not diagnose or give medical instructions that replace professional care."
)


def _local_fallback_response(user_query: str) -> str:
    text = (user_query or "").lower()
    if any(keyword in text for keyword in ["stress", "anxious", "anxiety", "overwhelmed"]):
        return (
            "It sounds like you may be feeling stressed or anxious. Try a short breathing exercise: "
            "inhale for 4 counts, hold for 4 counts, exhale for 6 counts. Repeat 5 times. "
            "If this feeling is intense or you feel unsafe, please reach out to a trusted person or a mental health professional."
        )
    if any(keyword in text for keyword in ["sleep", "insomnia", "tired", "restless"]):
        return (
            "A calming evening routine can help. Reduce screen time for 30 minutes, dim the lights, "
            "and try a simple wind-down routine with slow breathing or gentle stretching."
        )
    if any(keyword in text for keyword in ["angry", "frustrated", "mad", "irritated"]):
        return (
            "When anger is high, pause before responding. Step away for a few minutes, take ten slow breaths, "
            "and focus on one small next step instead of the full problem."
        )
    if any(keyword in text for keyword in ["sad", "low", "depressed", "cry", "hopeless"]):
        return (
            "I’m sorry you’re feeling this way. Please try to talk to someone you trust, and if this feels overwhelming or unsafe, contact a mental health professional or a crisis helpline."
        )
    return (
        "I’m here to support you. If you’re feeling stressed, anxious, overwhelmed, or low, try taking a pause, breathing slowly, and focusing on one manageable next step."
    )


def _build_llm():
    if not GROQ_API_KEY or ChatGroq is None:
        return None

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
    if llm is None or HumanMessage is None or AIMessage is None:
        return _local_fallback_response(user_query)

    history = session_memory_map.setdefault(session_id, [])
    if not history:
        history.append(SystemMessage(content=SYSTEM_PROMPT))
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

