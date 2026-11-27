import json
import os
import re
from pathlib import Path
from dotenv import load_dotenv
from openai import OpenAI

ENV_PATH = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(dotenv_path=ENV_PATH, override=True)

MAX_PROMPT_CHARS = 32000
MAX_USER_INPUT_CHARS = 500

TYPO_MAP = {
    "choclate": "chocolate",
    "cholate": "chocolate",
    "mocah": "mocha",
    "espreso": "espresso",
    "capuccino": "cappuccino",
    "cappucino": "cappuccino",
    "latte": "latte",
}

STOP_WORDS = {
    "i", "want", "please", "the", "a", "an", "and", "or", "for", "to",
    "in", "of", "with", "me", "some", "get", "looking", "coffee", "shop",
    "find", "place", "good", "what", "about", "hey", "hi", "hello", "show"
}


def get_client():
    api_key = os.getenv("OPENAI_API_KEY", "").strip()
    if not api_key:
        return None
    return OpenAI(api_key=api_key)


def validate_query(user_input: str) -> tuple[bool, str]:
    """Validates raw user chat input before sending to the backend/LLM."""
    if not isinstance(user_input, str):
        return False, "Please enter a text question about DeLand coffee shops."

    cleaned = user_input.strip()
    if not cleaned:
        return False, "Please type a message or pick one of the quick prompts first."

    if len(cleaned) > MAX_USER_INPUT_CHARS:
        return (
            False,
            f"Keep your message under {MAX_USER_INPUT_CHARS} characters so we stay fast and within token limits."
        )

    return True, cleaned


def normalize_text_and_keywords(text: str) -> tuple[str, list[str]]:
    """Normalizes common typos and extracts search keywords."""
    lowered = (text or "").lower()
    for typo, fix in TYPO_MAP.items():
        lowered = re.sub(rf"\b{re.escape(typo)}\b", fix, lowered)

    words = re.findall(r"[a-zA-Z0-9]+", lowered)
    keywords = []
    for w in words:
        if len(w) >= 3 and w not in STOP_WORDS and w not in keywords:
            keywords.append(w)

    return lowered, keywords


def load_coffee_data():
    """Loads all shop JSON files from backend/JSON/."""
    data = {}
    base_dir = Path(__file__).resolve().parent.parent
    paths_to_try = [
        base_dir / "backend" / "JSON",
        base_dir / "JSON",
        Path("backend/JSON"),
        Path("../backend/JSON"),
        Path("JSON"),
    ]

    target_dir = next((p for p in paths_to_try if p.exists() and p.is_dir()), None)
    if not target_dir:
        return {}

    for filepath in sorted(target_dir.glob("*.json")):
        shop_key = filepath.stem.lower()
        try:
            with filepath.open("r", encoding="utf-8") as f:
                data[shop_key] = json.load(f)
        except Exception as e:
            data[shop_key] = {"_load_error": str(e)}

    return data


def get_dataset_status() -> dict:
    """Returns loaded shop keys and any JSON file errors for UI validation."""
    shops = load_coffee_data()
    loaded = []
    errors = {}
    for key, val in shops.items():
        if isinstance(val, dict) and "_load_error" in val:
            errors[key] = val["_load_error"]
        else:
            loaded.append(key)
    return {
        "loaded_shops": loaded,
        "count": len(loaded),
        "errors": errors,
    }


def _extract_relevant_snippets(obj, keywords, max_matches=12):
    """Finds dict/list entries mentioning any query keyword so prompts stay small."""
    matches = []

    def walk(node, path=""):
        if len(matches) >= max_matches:
            return
        if isinstance(node, dict):
            if "_load_error" in node:
                return
            text = json.dumps(node, ensure_ascii=False).lower()
            if any(kw in text for kw in keywords) and len(text) < 1800:
                matches.append({"path": path, "data": node})
                return
            for k, v in node.items():
                walk(v, f"{path}.{k}" if path else str(k))
        elif isinstance(node, list):
            for idx, item in enumerate(node):
                walk(item, f"{path}[{idx}]")

    walk(obj)
    return matches


def _build_focused_context(shops: dict, latest_user_msg: str) -> str:
    """Builds a compact, token-light context from the 4 shop JSON files."""
    clean_shops = {
        k: v for k, v in shops.items()
        if not (isinstance(v, dict) and "_load_error" in v)
    }
    full_compact = json.dumps(clean_shops, separators=(",", ":"), ensure_ascii=False)
    if len(full_compact) <= MAX_PROMPT_CHARS:
        return full_compact

    _, keywords = normalize_text_and_keywords(latest_user_msg)

    focused = {}
    for shop_name, shop_data in clean_shops.items():
        shop_info = {}
        if isinstance(shop_data, dict):
            for k, v in shop_data.items():
                if not isinstance(v, (dict, list)):
                    shop_info[k] = v
        snippets = _extract_relevant_snippets(shop_data, keywords) if keywords else []
        focused[shop_name] = {
            "info": shop_info,
            "matching_items": snippets,
        }

    result = json.dumps(focused, separators=(",", ":"), ensure_ascii=False)
    return result[:MAX_PROMPT_CHARS]


def _sanitize_history(chat_history: list) -> list[dict]:
    """Filters and validates conversation turns to prevent malformed roles/content."""
    if not isinstance(chat_history, list):
        return []
    valid = []
    for item in chat_history[-6:]:
        if not isinstance(item, dict):
            continue
        role = item.get("role")
        content = item.get("content")
        if role in ("user", "assistant") and isinstance(content, str) and content.strip():
            valid.append({"role": role, "content": content.strip()[:MAX_USER_INPUT_CHARS]})
    return valid


def ask_coffee_ai(chat_history: list) -> str:
    """Sends a focused JSON slice and validated recent history to OpenAI."""
    client = get_client()
    if client is None:
        return "Missing `OPENAI_API_KEY` in `.env`."

    shops = load_coffee_data()
    status = get_dataset_status()
    if status["count"] == 0:
        return "No valid coffee shop JSON files found in `backend/JSON/`."

    clean_history = _sanitize_history(chat_history)
    latest_user = ""
    for m in reversed(clean_history):
        if m["role"] == "user":
            latest_user = m["content"]
            break

    is_valid, validation_msg = validate_query(latest_user)
    if not is_valid:
        return validation_msg

    normalized_user, keywords = normalize_text_and_keywords(validation_msg)
    context_json = _build_focused_context(shops, normalized_user)

    system_prompt = f"""
You are a friendly AI coffee recommendation guide for DeLand, FL.
Compare and recommend options from Starbucks, Boston Coffeehouse, Trilogy Coffee, and Dunkin' using ONLY the JSON context below.
If a user asks about another city (such as Orlando) or exact prices not present in the JSON, briefly note in one sentence that the dataset only covers DeLand records and does not separate locations or list every item price—then still recommend the closest matching drinks/shops from the available JSON data.
Keep answers concise, helpful, and end with at most 1 brief follow-up question when helpful.
Normalized keywords detected: {keywords}

JSON Context:
{context_json}
""".strip()

    messages = [{"role": "system", "content": system_prompt}] + clean_history

    last_err = None
    for model_name in ("gpt-4.1-mini", "gpt-4o-mini", "gpt-6-luna"):
        try:
            response = client.chat.completions.create(
                model=model_name,
                messages=messages,
            )
            content = ""
            if response and getattr(response, "choices", None):
                msg = response.choices[0].message
                content = (getattr(msg, "content", None) or "").strip()
            if content:
                return content
        except Exception as e:
            last_err = e

    return f"OpenAI API error: {str(last_err) if last_err else 'Empty model response.'}"


def search_and_recommend(*args, **kwargs):
    """Compatibility wrapper for modules expecting `search_and_recommend`."""
    if args and isinstance(args[0], list):
        return ask_coffee_ai(args[0])
    if "chat_history" in kwargs and isinstance(kwargs["chat_history"], list):
        return ask_coffee_ai(kwargs["chat_history"])
    if args and isinstance(args[0], str):
        return ask_coffee_ai([{"role": "user", "content": args[0]}])
    if "query" in kwargs and isinstance(kwargs["query"], str):
        return ask_coffee_ai([{"role": "user", "content": kwargs["query"]}])
    return ask_coffee_ai([])
