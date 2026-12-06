import json
import sys
import uuid
from datetime import datetime
from pathlib import Path
import streamlit as st

ROOT_DIR = Path(__file__).resolve().parent.parent
BACKEND_DIR = ROOT_DIR / "backend"
SAVED_CHATS_FILE = ROOT_DIR / "saved_chats.json"

for p in (str(ROOT_DIR), str(BACKEND_DIR)):
    if p not in sys.path:
        sys.path.insert(0, p)

from chatbot import get_chatbot_response
from agent import ask_coffee_ai, get_dataset_status, validate_query

st.set_page_config(
    page_title="DeLand Coffee Guide",
    page_icon="☕",
    layout="centered",
)

WELCOME_MESSAGE = (
    "👋 Welcome! Let's find your perfect coffee. Are you craving something sweet, "
    "looking for a study spot, or trying something new?"
)

SAMPLE_PROMPTS = [
    "Where can I get an iced mocha?",
    "Recommend a drink under $6",
    "Where is a good place to study?",
    "Compare local coffee shops",
]


def _extract_reply_text(raw_result) -> str:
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


def load_saved_chats() -> dict:
    if not SAVED_CHATS_FILE.exists():
        return {}
    try:
        data = json.loads(SAVED_CHATS_FILE.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def persist_saved_chats(chats: dict) -> None:
    try:
        SAVED_CHATS_FILE.write_text(
            json.dumps(chats, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )
    except Exception:
        pass


def create_new_chat() -> str:
    chat_id = str(uuid.uuid4())[:8]
    st.session_state.active_chat_id = chat_id
    st.session_state.messages = [{"role": "assistant", "content": WELCOME_MESSAGE}]
    return chat_id


def save_current_chat() -> None:
    messages = st.session_state.get("messages", [])
    user_msgs = [m["content"] for m in messages if m.get("role") == "user" and m.get("content")]
    if not user_msgs:
        return

    first_prompt = user_msgs[0].strip()
    title = first_prompt[:34] + ("..." if len(first_prompt) > 34 else "")
    chat_id = st.session_state.active_chat_id

    st.session_state.saved_chats[chat_id] = {
        "id": chat_id,
        "title": title,
        "updated_at": datetime.now().strftime("%b %d, %I:%M %p"),
        "messages": messages,
    }
    persist_saved_chats(st.session_state.saved_chats)


if "saved_chats" not in st.session_state:
    st.session_state.saved_chats = load_saved_chats()

if "active_chat_id" not in st.session_state or "messages" not in st.session_state:
    create_new_chat()

with st.sidebar:
    st.header("💬 Your conversations")
    if st.button("➕ New Chat", use_container_width=True, type="primary"):
        create_new_chat()
        st.rerun()

    st.divider()

    saved_list = list(reversed(list(st.session_state.saved_chats.values())))
    if not saved_list:
        st.caption("No saved chats yet. Ask a coffee question to start saving threads automatically!")
    else:
        for chat in saved_list:
            cid = chat["id"]
            is_active = cid == st.session_state.active_chat_id
            col_open, col_del = st.columns([5, 1])

            label = f"🟢 {chat['title']}" if is_active else chat["title"]
            if col_open.button(
                label,
                key=f"load_chat_{cid}",
                help=f"Last updated: {chat.get('updated_at', '')}",
                use_container_width=True,
            ):
                st.session_state.active_chat_id = cid
                st.session_state.messages = list(chat["messages"])
                st.rerun()

            if col_del.button("🗑️", key=f"del_chat_{cid}", help="Delete this chat"):
                st.session_state.saved_chats.pop(cid, None)
                persist_saved_chats(st.session_state.saved_chats)
                if is_active:
                    create_new_chat()
                st.rerun()

with st.sidebar:
    st.divider()
    st.subheader("Explore DeLand")

    dataset_status = get_dataset_status()

    dataset_files = list(
        (BACKEND_DIR / "JSON").glob("*.json")
    )

    total_bytes = sum(
        f.stat().st_size for f in dataset_files
    )

    col1, col2 = st.columns(2)

    col1.metric("Datasets", dataset_status["count"])
    col2.metric("Data", f"{total_bytes / 1000:.0f} KB")

    shop_names = {
        "starbucks": "Starbucks",
        "dunkin": "Dunkin'",
        "boston_coffee": "Boston Coffeehouse",
        "triology": "Trilogy Kitchen"
    }

    with st.expander("Featured coffee shops"):
        for key in dataset_status["loaded_shops"]:
            st.write("✓ " + shop_names.get(key, key))

    with st.expander("About this project"):
        st.write(
            "An AI-powered coffee recommendation system "
            "using structured JSON datasets, ranked retrieval "
            "and OpenAI."
        )
        st.caption("Big Data Project | Stetson University")
        st.caption("Developed by Luke Alley")

    st.markdown(
        "[View GitHub Repository]"
        "(https://github.com/HatterAwesome/BigData)"
    )

st.title("☕ DeLand Coffee Guide")
st.caption("Discover your next favorite drink, cafe, or study spot.")

status = get_dataset_status()
if status["count"] == 0:
    st.error("No valid shop JSON files were found in `backend/JSON/`.")
elif status["errors"]:
    st.warning(f"Loaded {status['count']} shops, but some files had errors: {list(status['errors'].keys())}")
else:
    st.success(f"Explore {status['count']} local coffee shops.")

_, top_col2 = st.columns([4, 1])
with top_col2:
    if st.button("Start fresh", use_container_width=True):
        create_new_chat()
        st.rerun()

st.markdown("**Need some inspiration?**")
q_cols = st.columns(len(SAMPLE_PROMPTS))
queued_prompt = None
for idx, prompt_text in enumerate(SAMPLE_PROMPTS):
    if q_cols[idx].button(prompt_text, key=f"quick_{idx}", use_container_width=True):
        queued_prompt = prompt_text

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

typed_prompt = st.chat_input(
    "What are you craving today?",
    max_chars=500
)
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
            with st.spinner("Finding your perfect coffee..."):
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
            save_current_chat()
