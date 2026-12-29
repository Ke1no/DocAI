# DocAI architecture

```mermaid
flowchart TD
    UI["Browser • React"] -->|PDFs and search| Proxy["Next.js service route"]
    UI -->|Questions| Copilot["CopilotKit runtime"]
    Proxy -->|Service token and owner| API["FastAPI"]
    Copilot -->|AG-UI over SSE| Agent["Google ADK document agent"]
    Agent -->|retrieve_documents| Search["BM25 • dense • hybrid"]
    API --> Search
    API --> Index["PDF loader and text splitter"]
    Index --> Embed["OpenAI embeddings"]
    Embed --> DB[("SQLite passages and vectors")]
    Search --> DB
    Search -->|Dense query| Embed
    Agent -->|Via LiteLLM| Model["OpenAI chat model"]
    Agent --> Sessions[("SQLite agent sessions")]
    API -->|Public query only| MCP["MCP server over stdio"]
    MCP --> Serp["SerpApi"]
```

## Document lifecycle

1. Next.js creates a signed, HTTP-only browser cookie. The server derives the workspace owner and adds the service token and owner headers on requests to FastAPI.
2. FastAPI accepts a PDF up to 5 MiB with 1–30 unencrypted pages. It stores the file under an owner-specific directory and inserts an `uploaded` row in `documents.sqlite3`.
3. **Index** loads each page and splits the text into passages of up to 700 characters with a target overlap of 100. An index can hold up to 200 nonempty passages per PDF. Each row records the document, owner, page, text, embedding and model.
4. Search loads passages for 1–10 selected, indexed documents. Deletion removes the file, document row and indexed passages. Agent session history has a separate lifecycle in `sessions.sqlite3`.

## Ranking and evidence

| Mode | Ranking rule | Provider call during passage search |
| --- | --- | --- |
| Keyword | BM25 term frequency, rarity and length normalization | None |
| Dense | Cosine similarity between the query and stored embeddings | Query embedding |
| Hybrid | Reciprocal rank fusion of the first 20 items from each ranking | Query embedding |

Each ranking contributes `1 / (60 + rank)` to a matching passage, with ranks starting at one. Hybrid retrieval adds the contributions and sorts by the total. Search returns at most five passages. Scores describe rank, with no calibrated probability of correctness.

The agent calls the same retriever, assigns a citation ID to each result and exposes the passages to the browser through agent state. The user can compare each claim with the original PDF. The web search panel runs independently and sends only its own query to the MCP tool.

## Storage and session boundaries

A signed browser cookie identifies a workspace for seven days. Losing the cookie can leave documents on disk that the browser can no longer open. By default, files and SQLite databases live in `.data/`. Deleting a PDF removes the file and its passages. Previously retrieved text can remain in agent sessions.

Each question starts a new thread. The agent answers in English. Keyword search recognizes ASCII letters, digits and hyphenated terms. Scanned PDFs need OCR before indexing. See [configuration and data flow](INTEGRATIONS.md) for the requests sent to external services.
