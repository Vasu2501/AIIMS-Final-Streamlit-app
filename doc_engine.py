import os
from dotenv import load_dotenv
from llama_index.core import Settings, SimpleDirectoryReader, VectorStoreIndex
from llama_index.core.embeddings import MockEmbedding
from llama_index.llms.groq import Groq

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
            return Groq(model=model_name, api_key=GROQ_API_KEY)
        except Exception as exc:  # pragma: no cover - fallback logic only
            last_error = exc
    raise RuntimeError(f"No compatible Groq model was available for document querying. Last error: {last_error}")


llama_llm = _build_llm()
Settings.embed_model = MockEmbedding(embed_dim=1536)

documents = SimpleDirectoryReader('data').load_data()
index = VectorStoreIndex.from_documents(documents)
query_engine = index.as_query_engine(llm=llama_llm, similarity_top_k=3)


def query_documents(query: str) -> str:
    try:
        response = query_engine.query(query)
        return str(response)
    except Exception:
        return (
            "I’m currently unable to retrieve the wellness guidance because the connected AI service is "
            "temporarily unavailable. Please try again in a moment."
        )

