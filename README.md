# DeLand Coffee AI Recommendation Engine

A Streamlit application that recommends coffee shops and drinks in DeLand, FL using local JSON datasets grounded with the OpenAI API.

## 1. Install Dependencies

Create and activate a virtual environment (recommended), then install the required packages:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install openai streamlit python-dotenv
```

## 2. Create an OpenAI API Key

1. Sign in to the OpenAI Platform (https://platform.openai.com/api-keys).
2. Select or create your project, click **Create new secret key**, and copy the key immediately.
3. Ensure your project/account has API billing or credits active if requests return quota or rate-limit errors.

## 3. Configure .env

Copy `.env.example` to `.env` in the project root and paste your key:

```bash
cp .env.example .env
```

Inside `.env`:

```env
OPENAI_API_KEY=sk-your-actual-key-here
```

Do not commit `.env` to Git (`.env` is listed in `.gitignore`).

## 4. Run the App

```bash
streamlit run frontend/app.py
```
