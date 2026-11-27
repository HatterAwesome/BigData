# System Architecture

## Overview

The application separates the presentation layer,
backend processing, structured data, and AI integration.

## Architecture Layers

| Layer | Component | Responsibility |
|-------|-----------|----------------|
| Presentation | Streamlit | User interface |
| Conversation | chatbot.py | Chatbot integration |
| Processing | agent.py | Retrieval and AI generation |
| Data | JSON datasets | Coffee shop information |
| AI | OpenAI API | Natural-language recommendations |

## Request Lifecycle

```mermaid
sequenceDiagram
    participant U as User
    participant S as Streamlit
    participant A as Python Agent
    participant D as JSON Data
    participant O as OpenAI

    U->>S: Submit question
    S->>A: Send conversation
    A->>A: Extract keywords
    A->>D: Search menu records
    D-->>A: Matching records
    A->>A: Rank and limit context
    A->>O: Send focused context
    O-->>A: Generated recommendation
    A-->>S: Return response
    S-->>U: Display recommendation
```

## Retrieval Strategy

Recursive traversal searches nested dictionaries and lists.
Records are ranked according to keyword matches, with
additional weight assigned to matching product names.

## Context Management

The backend limits conversation history and retrieved
context to reduce unnecessary API token consumption.

## Error Handling

If the OpenAI API request fails, the backend can return
locally retrieved information instead.

## Security

Credentials are managed through environment variables
and excluded from version control.
