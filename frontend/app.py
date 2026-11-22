import sys
from pathlib import Path
import streamlit as st

ROOT_DIR = Path(__file__).resolve().parent.parent
BACKEND_DIR = ROOT_DIR / "backend"
for p in (str(ROOT_DIR), str(BACKEND_DIR)):
    if p not in sys.path:
        sys.path.insert(0, p)

from chatbot import get_chatbot_response
from agent import ask_coffee_ai, get_dataset_status, validate_query

st.set_page_config(
    page_title="DeLand Coffee AI Recommendation Engine",
    page_icon="☕",
    layout="centered",
)

WELCOME_MESSAGE = (
    "👋 Hey! I'm your DeLand coffee assistant. What kind of vibe, drink, "
    "or seating are you looking for today?"
)

SAMPLE_PROMPTS = [
    "Where can I get a good mocha?",
    "I want hot chocolate under $6",
    "Best spot for iced coffee or studying?",
]


def _extract_reply_text(raw_result) -> str:
    """Normalizes str, dict, or tuple return values from get_chatbot_response."""
    if isinstance(raw_result, str):
        return raw_result.strip()
    if isinstance(raw_result, tuple) and raw_result:
        return _extract_reply_text(raw_result[0])
    if isinstance(raw_result, dict):
        for key in ("response", "reply", "answer", "message", "content", "output", "text"):
            val = raw_result.get(key)
            if isinstance(val, str) and val.strip():
                return val.strip()
    return ""


if "messages" not in st.session_state:
    st.session_state.messages = [{"role": "assistant", "content": WELCOME_MESSAGE}]

st.title("☕ DeLand Coffee AI Recommendation Engine")
st.caption("Your intelligent guide to finding the perfect cafe in DeLand, FL.")

status = get_dataset_status()
if status["count"] == 0:
    st.error("No valid shop JSON files were found in `backend/JSON/`.")
elif status["errors"]:
    st.warning(f"Loaded {status['count']} shops, but some files had errors: {list(status['errors'].keys())}")
else:
    st.success(f"Connected to {status['count']} DeLand coffee shop datasets.")

_, top_col2 = st.columns([4, 1])
with top_col2:
    if st.button("Clear chat", use_container_width=True):
        st.session_state.messages = [{"role": "assistant", "content": WELCOME_MESSAGE}]
        st.rerun()

st.markdown("**Quick prompts:**")
q_cols = st.columns(len(SAMPLE_PROMPTS))
queued_prompt = None
for idx, prompt_text in enumerate(SAMPLE_PROMPTS):
    if q_cols[idx].button(prompt_text, key=f"quick_{idx}", use_container_width=True):
        queued_prompt = prompt_text

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

typed_prompt = st.chat_input("Ask about drinks, prices, or DeLand cafes...")
user_prompt = queued_prompt or typed_prompt

if user_prompt is not None:
    is_valid, result_or_err = validate_query(user_prompt)
    if not is_valid:
        st.warning(result_or_err)
    else:
        clean_prompt = result_or_err
        st.session_state.messages.append({"role": "user", "content": clean_prompt})
        with st.chat_message("user"):
            st.markdown(clean_prompt)

        with st.chat_message("assistant"):
            with st.spinner("Checking DeLand coffee datasets..."):
                raw_reply = None
                try:
                    raw_reply = get_chatbot_response(clean_prompt, st.session_state.messages)
                except TypeError:
                    try:
                        raw_reply = get_chatbot_response(clean_prompt)
                    except TypeError:
                        raw_reply = get_chatbot_response(st.session_state.messages)
                except Exception:
                    raw_reply = None

                safe_reply = _extract_reply_text(raw_reply)
                if not safe_reply:
                    safe_reply = ask_coffee_ai(st.session_state.messages)

            st.markdown(safe_reply)
            st.session_state.messages.append({"role": "assistant", "content": safe_reply})
