# DeLand Coffee AI Recommendation Engine

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)
![OpenAI](https://img.shields.io/badge/OpenAI-GPT--4.1--mini-412991?style=for-the-badge)
![JSON](https://img.shields.io/badge/JSON-Datasets-000000?style=for-the-badge&logo=json)

## Project Overview

The DeLand Coffee AI Recommendation Engine is an intelligent
conversational application designed to help users discover coffee
shops, beverages, and menu options in DeLand, Florida.

The application combines structured local coffee shop datasets
with artificial intelligence to generate personalized,
data-driven recommendations.

Rather than relying entirely on the general knowledge of a large
language model, the system retrieves relevant information from
local JSON datasets before generating a response.

## Project Objectives

- Provide personalized coffee recommendations.
- Integrate multiple heterogeneous JSON datasets.
- Implement intelligent keyword-based information retrieval.
- Reduce unnecessary AI token consumption.
- Improve response accuracy through dataset grounding.
- Provide an accessible conversational user interface.
- Demonstrate practical AI integration and data processing.

## Key Features

- AI-powered coffee recommendation chatbot
- Four integrated coffee shop datasets
- Ranked recursive JSON retrieval
- Keyword normalization and relevance scoring
- Retrieval-Augmented Generation (RAG)
- Conversational follow-up questions
- Saved conversation history
- Context size optimization
- Local fallback when the OpenAI API is unavailable
- Secure environment-based API configuration

## Technology Stack

| Technology | Purpose |
|------------|---------|
| Python | Backend development and data processing |
| Streamlit | Interactive web application |
| OpenAI API | AI-generated recommendations |
| GPT-4.1 mini | Language model |
| JSON | Structured coffee shop datasets |
| python-dotenv | Environment variable management |
| Git and GitHub | Version control |

## System Architecture

```mermaid
flowchart TD
    A[User] --> B[Streamlit Interface]
    B --> C[Python Chatbot Backend]
    C --> D[Query Normalization]
    D --> E[Ranked Recursive Retrieval]
    F[(Coffee Shop JSON Datasets)] --> E
    E --> G[Focused Context Builder]
    G --> H[OpenAI GPT-4.1 mini]
    H --> I[AI Recommendation]
    I --> B
    H -->|API Error| J[Local Data Fallback]
    J --> B
```

## Coffee Shop Datasets

The application integrates four independently structured JSON
datasets representing coffee shops in DeLand, Florida.

| Coffee Shop | Dataset | Size |
|-------------|---------|------|
| Starbucks | starbucks.json | 206.7 KB |
| Dunkin' | dunkin.json | 100.6 KB |
| Boston Coffeehouse | boston_Coffee.json | 94.8 KB |
| Trilogy Coffeehouse | triology.json | 39.7 KB |
| **Total** | **4 datasets** | **441.8 KB** |

Depending on the dataset, available information includes:

- Beverage names
- Menu categories
- Food items
- Prices
- Beverage sizes
- Flavors and ingredients
- Business information
- Location information

Not every field is available for every coffee shop or menu item.

## Data Processing and Retrieval

The datasets contain different schemas, nesting levels,
categories, and menu structures.

The application uses recursive traversal to search nested
JSON objects without requiring every dataset to follow
the same structure.

### Retrieval Pipeline

1. Receive the user's natural-language question.
2. Normalize the query and extract relevant keywords.
3. Recursively search the coffee shop datasets.
4. Identify relevant menu records.
5. Rank records using keyword relevance.
6. Prioritize matches in beverage and product names.
7. Construct a focused JSON context.
8. Send the context to the OpenAI language model.
9. Generate a conversational recommendation.

## Retrieval-Augmented Generation

This project implements a lightweight form of
Retrieval-Augmented Generation (RAG).

Unlike vector-based RAG systems, this implementation uses
keyword-based retrieval and relevance ranking.

The language model receives selected records rather than
the complete collection of raw JSON datasets.

This approach is designed to:

- Reduce API token consumption.
- Improve recommendation relevance.
- Reduce unsupported AI-generated claims.
- Support differently structured datasets.
- Improve the efficiency of AI requests.

## Example Questions

Users can interact with the application using questions such as:

- Where can I get a good iced mocha in DeLand?
- What coffee shops offer cold brew?
- What is the cheapest coffee option?
- What drinks are available at Starbucks?
- Which coffee shop is good for studying?
- What iced drinks are available at Dunkin'?
- Can you recommend something with chocolate?

Recommendations depend on the information available in
the local datasets.

## Performance and Optimization

The backend was optimized to reduce unnecessary API requests
and limit the amount of data sent to the language model.

Optimizations include:

- Ranked keyword-based retrieval
- Limited conversation history
- Focused JSON context
- A 6,000-character retrieval context budget
- Limited AI completion length
- Single configurable language model
- Local fallback functionality

### Initial API Test Results

Six successful API requests produced the following
total token usage measurements:

| Test | Tokens |
|------|-------:|
| 1 | 1,659 |
| 2 | 1,477 |
| 3 | 1,574 |
| 4 | 523 |
| 5 | 1,214 |
| 6 | 2,035 |
| **Total** | **8,482** |
| **Average** | **1,414** |

These measurements were recorded during initial testing
of the token-optimized backend, before the final ranked
retrieval upgrade. They are not a comprehensive benchmark.

## Repository Structure

```text
BigData/
├── backend/
│   ├── JSON/
│   │   ├── boston_Coffee.json
│   │   ├── dunkin.json
│   │   ├── starbucks.json
│   │   └── triology.json
│   ├── agent.py
│   ├── chatbot.py
│   ├── data_validator.py
│   ├── intent_handler.py
│   ├── recommendations.py
│   └── response_generator.py
├── frontend/
│   └── app.py
├── docs/
│   ├── ARCHITECTURE.md
│   ├── DATASETS.md
│   └── TESTING.md
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/HatterAwesome/BigData.git
cd BigData
```

### 2. Create a Virtual Environment

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install Dependencies

```bash
python3 -m pip install -r requirements.txt
```

### 4. Configure the OpenAI API

Create an API key at:

https://platform.openai.com/api-keys

Ensure API billing or credits are active.

Create a local environment configuration:

```bash
cp .env.example .env
```

Edit the `.env` file:

```env
OPENAI_API_KEY=your_api_key_here
OPENAI_MODEL=gpt-4.1-mini
```

Never upload your real API key to GitHub.

### 5. Launch the Application

```bash
python3 -m streamlit run frontend/app.py
```

Open the application in your browser:

http://localhost:8501

## Security and Reliability

- API credentials are stored in environment variables.
- The local `.env` file is excluded from Git.
- Saved conversations are excluded from Git.
- User input and conversation history are limited.
- API requests have bounded completion lengths.
- A local fallback is available when API requests fail.
- The AI is instructed to prioritize dataset-supported information.

## Limitations

- Menu prices and availability may change over time.
- The application depends on locally collected datasets.
- Dataset completeness varies between coffee shops.
- Keyword-based retrieval may miss semantic relationships.
- AI-generated recommendations may still contain inaccuracies.
- Live AI functionality requires an internet connection
  and active OpenAI API credits.

## Future Development

- Vector embeddings and semantic search
- Automated menu data updates
- Standardized dataset schemas
- Dietary and allergy filtering
- Budget-based recommendations
- Geographic distance filtering
- User preference profiles
- Expanded coffee shop coverage
- Automated testing and performance benchmarking
- Cloud deployment

## Technical Documentation

- [System Architecture](docs/ARCHITECTURE.md)
- [Dataset Documentation](docs/DATASETS.md)
- [Testing and Validation](docs/TESTING.md)

## Academic Purpose

Developed as a Big Data course project at Stetson University.

This project demonstrates the practical integration of
structured data, information retrieval, artificial intelligence,
Python development, and interactive web applications.

## Author

**Luke Alley**
Kelly Cameron

Computer Information Systems  
Stetson University

## Project Status

Functional academic prototype under continued testing
and development.
