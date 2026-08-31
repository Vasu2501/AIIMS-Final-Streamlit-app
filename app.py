import os

import streamlit as st
from dotenv import load_dotenv

from chat_engine import get_response
from crisis import contains_crisis_keywords, SAFETY_MESSAGE

load_dotenv()

st.set_page_config(
    page_title="AIIMS Nagpur Mental Health Chatbot",
    page_icon="💬",
    layout="wide",
)

st.markdown(
    """
    <style>
    :root {
        --bg: #f6f7f9;
        --panel: #ffffff;
        --primary: #123a5c;
        --primary-soft: #f0f7ff;
        --secondary: #1f7a6b;
        --soft-green: #edf9f4;
        --text: #162b3d;
        --muted: #4e647a;
        --line: #dfe7ef;
        --shadow: rgba(20, 39, 58, 0.12);
        --chat-user: #f3f9ff;
        --chat-assistant: #ffffff;
    }
    .stApp {
        background: linear-gradient(180deg, #f5f7f9 0%, #f9fafb 100%);
        color: var(--text);
    }
    .main .block-container {
        padding-top: 1.5rem;
        padding-bottom: 2rem;
    }
    .top-header {
        background: linear-gradient(135deg, #113b5d 0%, #1f5d8f 100%);
        border-radius: 20px;
        padding: 1.5rem 1.4rem 1.2rem 1.4rem;
        box-shadow: 0 10px 22px rgba(17, 59, 93, 0.14);
        color: white;
        margin-bottom: 1rem;
    }
    .top-header h1 {
        margin: 0 0 0.3rem 0;
        font-size: 2.1rem;
        font-weight: 800;
        letter-spacing: -0.02em;
    }
    .top-header p {
        margin: 0;
        color: rgba(255,255,255,0.86);
        font-size: 0.98rem;
    }
    .stat-box {
        background: rgba(255,255,255,0.96);
        border: 1px solid var(--line);
        border-radius: 18px;
        padding: 0.9rem 0.95rem;
        box-shadow: 0 8px 18px rgba(17, 39, 58, 0.05);
        height: 100%;
        min-height: 120px;
    }
    .stat-box h3 {
        margin: 0 0 0.45rem 0;
        color: var(--muted);
        font-size: 0.78rem;
        font-weight: 800;
        letter-spacing: 0.02em;
        text-transform: uppercase;
    }
    .stat-box .value {
        font-size: 1.7rem;
        font-weight: 800;
        color: #123a5c;
        line-height: 1.2;
    }
    .message-bubble {
        border-radius: 18px;
        padding: 0.9rem 1rem;
        margin-bottom: 0.7rem;
        line-height: 1.7;
        border: 1px solid rgba(17, 59, 93, 0.08);
        box-shadow: 0 4px 12px rgba(17, 39, 58, 0.04);
        color: #1a2f46;
    }
    .user-message {
        background: linear-gradient(180deg, #f3f9ff 0%, #ebf4ff 100%);
        border-left: 4px solid #5aa7f8;
    }
    .assistant-message {
        background: linear-gradient(180deg, #ffffff 0%, #f7fbff 100%);
        border-left: 4px solid #56b9a5;
    }
    .sidebar .block-container {
        padding-top: 1rem;
    }
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #f3f8fd 0%, #eef5fb 100%);
    }
    .stButton > button {
        width: 100%;
        border-radius: 14px;
        border: 1px solid rgba(13, 59, 102, 0.08);
        background: #ffffff;
        color: var(--text);
        padding: 0.8rem 0.9rem;
        font-weight: 700;
        text-align: left;
        box-shadow: 0 4px 10px rgba(13, 59, 102, 0.04);
    }
    .stButton > button:hover {
        border-color: rgba(13, 59, 102, 0.18);
        background: #f0f8ff;
    }
    .stChatInput textarea {
        border-radius: 16px;
        border: 1px solid #c9d8eb;
        background: #ffffff;
        padding: 0.95rem 1rem;
        color: #1a2f46;
    }
    .stChatInput button {
        background: linear-gradient(135deg, #123a5c 0%, #1f7a6b 100%);
        color: white;
        border: none;
        border-radius: 14px;
        font-weight: 700;
    }
    .info-banner {
        background: linear-gradient(180deg, #f0faf7 0%, #f6fffd 100%);
        border: 1px solid #c9eadf;
        color: #1e5e4e;
        border-radius: 14px;
        padding: 0.85rem 1rem;
        margin-bottom: 1rem;
        font-weight: 700;
    }
    @media (max-width: 768px) {
        .top-header {
            padding: 1.3rem 1rem;
        }
        .top-header h1 {
            font-size: 1.7rem;
        }
        .stat-box .value {
            font-size: 1.5rem;
        }
    }
    </style>
    """,
    unsafe_allow_html=True,
)

if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "assistant",
            "content": "Hello! I’m your AIIMS Nagpur mental wellness assistant. How can I support you today?",
        }
    ]

st.markdown(
    """
    <div class="top-header">
        <h1>AIIMS Nagpur Mental Health Chatbot</h1>
        <p>Thoughtful guidance for stress, anxiety, sleep, burnout, and emotional wellbeing.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

cols = st.columns(4)
headings = ["Stress", "Anxiety", "Sleep", "Support"]
values = ["Calm check-ins", "Grounding tools", "Rest routines", "Warm guidance"]
for col, heading, value in zip(cols, headings, values):
    with col:
        st.markdown(
            f"""
            <div class="stat-box">
                <h3>{heading}</h3>
                <div class="value">{value}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

st.markdown(
    """
    <div class="info-banner">
        This tool is designed to provide supportive wellness guidance and practical coping steps. It is not a replacement for emergency help.
    </div>
    """,
    unsafe_allow_html=True,
)

chat_container = st.container(height=480)
with chat_container:
    for message in st.session_state.messages:
        role = message["role"]
        css_class = "user-message" if role == "user" else "assistant-message"
        with st.chat_message(role):
            st.markdown(f'<div class="message-bubble {css_class}">{message["content"]}</div>', unsafe_allow_html=True)

user_input = st.chat_input("Type your message here...", key="chat_input")

if user_input:
    st.session_state.messages.append({"role": "user", "content": user_input})
    normalized = user_input.strip()

    if contains_crisis_keywords(normalized):
        reply = SAFETY_MESSAGE
    else:
        try:
            reply = get_response(f"streamlit-{len(st.session_state.messages)}", normalized)
            if not reply or not str(reply).strip():
                reply = "I’m here to help. Please tell me a little more about what you’re feeling."
        except Exception:
            reply = "I’m temporarily unable to respond right now. Please try again in a moment."

    st.session_state.messages.append({"role": "assistant", "content": reply})
    st.rerun()

st.sidebar.title("Quick support")
st.sidebar.caption("Choose a topic to begin a guided conversation.")

suggestions = [
    "I feel stressed today.",
    "I am anxious about work.",
    "I am having trouble sleeping.",
    "I need a wellness tip.",
]
for suggestion in suggestions:
    if st.sidebar.button(suggestion, use_container_width=True):
        st.session_state.messages.append({"role": "user", "content": suggestion})
        if contains_crisis_keywords(suggestion):
            reply = SAFETY_MESSAGE
        else:
            try:
                reply = get_response(f"sidebar-{len(st.session_state.messages)}", suggestion)
            except Exception:
                reply = "I’m temporarily unable to respond right now. Please try again in a moment."
        st.session_state.messages.append({"role": "assistant", "content": reply})
        st.rerun()

st.sidebar.markdown("---")
st.sidebar.subheader("Support options")
st.sidebar.write("• Try grounding exercises")
st.sidebar.write("• Focus on one small step")
st.sidebar.write("• Reach out to a trusted person or professional")
