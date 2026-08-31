import csv
import os
from pathlib import Path
from dotenv import load_dotenv

try:
    from llama_index.core import Settings, SimpleDirectoryReader, VectorStoreIndex
    from llama_index.core.embeddings import MockEmbedding
    from llama_index.llms.groq import Groq
except Exception:  # pragma: no cover - fallback for offline/local usage
    Settings = None
    SimpleDirectoryReader = None
    VectorStoreIndex = None
    MockEmbedding = None
    Groq = None

load_dotenv(dotenv_path=Path(__file__).resolve().parent / ".env")
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

MODEL_CANDIDATES = [
    "openai/gpt-oss-20b",
    "openai/gpt-oss-120b",
    "moonshotai/kimi-k2-instruct",
    "llama-3.3-70b-versatile",
    "llama-3.1-8b-instant",
]


def _csv_to_text(file_path: Path, limit: int = 8) -> str:
    snippets = []
    try:
        with file_path.open("r", encoding="utf-8", newline="") as csv_file:
            reader = csv.DictReader(csv_file)
            for index, row in enumerate(reader):
                if index >= limit:
                    break
                values = [f"{key}: {value}" for key, value in row.items() if value not in (None, "")]
                if values:
                    snippets.append("; ".join(values))
    except Exception:
        return ""
    return "\n".join(snippets)


def _collect_local_sources() -> list[str]:
    data_dir = Path(__file__).resolve().parent / "data"
    sources = []
    for file in sorted(data_dir.iterdir()):
        if file.suffix.lower() == ".txt":
            try:
                content = file.read_text(encoding="utf-8")
                if content.strip():
                    sources.append(content)
            except Exception:
                continue
        elif file.suffix.lower() == ".csv":
            csv_text = _csv_to_text(file)
            if csv_text.strip():
                sources.append(f"Dataset: {file.name}\n{csv_text}")
    return sources


def _local_document_answer(query: str) -> str:
    text = (query or "").lower()
    keywords = ["stress", "anxiety", "sleep", "mindfulness", "wellbeing", "breathing", "burnout", "mental health"]
    matching_chunks = []

    for source in _collect_local_sources():
        lower_source = source.lower()
        if any(keyword in lower_source for keyword in keywords) and any(keyword in text for keyword in keywords):
            matching_chunks.append(source[:500])

    if matching_chunks:
        return "\n\n".join(matching_chunks[:3])

    return (
        "For stress and anxiety, focus on small and regular habits: slow breathing, hydration, proper sleep, movement, and speaking to a trusted person when needed."
    )


def _build_llm():
    if not GROQ_API_KEY or Groq is None:
        return None

    last_error = None
    for model_name in MODEL_CANDIDATES:
        try:
            return Groq(model=model_name, api_key=GROQ_API_KEY)
        except Exception as exc:  # pragma: no cover - fallback logic only
            last_error = exc
    raise RuntimeError(f"No compatible Groq model was available for document querying. Last error: {last_error}")


llama_llm = _build_llm()
query_engine = None
if llama_llm is not None and Settings is not None and MockEmbedding is not None and SimpleDirectoryReader is not None and VectorStoreIndex is not None:
    Settings.embed_model = MockEmbedding(embed_dim=1536)
    documents = SimpleDirectoryReader('data').load_data()
    index = VectorStoreIndex.from_documents(documents)
    query_engine = index.as_query_engine(llm=llama_llm, similarity_top_k=3)


def query_documents(query: str) -> str:
    if query_engine is None:
        return _local_document_answer(query)

    try:
        response = query_engine.query(query)
        return str(response)
    except Exception:
        return (
            "I’m currently unable to retrieve the wellness guidance because the connected AI service is "
            "temporarily unavailable. Please try again in a moment."
        )

