# DocAI

[![Verify DocAI](https://github.com/Ke1no/DocAI/actions/workflows/verify.yml/badge.svg?branch=main)](https://github.com/Ke1no/DocAI/actions/workflows/verify.yml)

DocAI is a PDF research app built with **Next.js, FastAPI and SQLite**. Compare keyword, semantic and hybrid search on the same documents. Ask a question and follow each citation to the passage on the original PDF page.

In the example below, a BM25 search for “Project deadline” finds the date on page one. Select **Check original** in the app to read the source page.

[Search walkthrough](docs/SHOWCASE.md) · [Architecture](docs/ARCHITECTURE.md) · [API](docs/API.md) · [Integrations](docs/INTEGRATIONS.md)

![DocAI showing a project deadline, the matching passage and a link to the original PDF](docs/assets/docai-evidence.jpg)

## How it works

- **Indexing.** FastAPI validates each PDF. LangChain splits the text into overlapping passages, and SQLite stores each passage with its page number and embedding.
- **Ranking.** BM25 finds matching terms. Dense search ranks passages by cosine similarity. Hybrid search combines both rankings with reciprocal rank fusion.
- **Citations.** A Google ADK agent retrieves passages and assigns source IDs. CopilotKit displays the evidence next to the answer. A separate MCP tool handles public web queries.

<details>
<summary>Run locally</summary>

Use Python 3.12 and Node.js 24. From a fresh checkout, run the following in PowerShell.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r api/requirements.txt
npm ci
Copy-Item .env.example .env.local
.\.venv\Scripts\python.exe -c "import secrets; print(secrets.token_hex(32)); print(secrets.token_hex(32))"
```

On macOS or Linux, use `python3.12 -m venv .venv`, `.venv/bin/python` and `cp .env.example .env.local` on a fresh checkout.

Set `AUTH_SECRET` and `AGENT_SERVICE_TOKEN` to the two different values. Configure `OPENAI_API_KEY`, `OPENAI_MODEL` and `OPENAI_EMBEDDING_MODEL` in `.env.local`. Live web search also uses `SERPAPI_KEY`. Indexing calls the embedding provider even for documents used only with BM25. Provider calls may incur charges. See [configuration and data flow](docs/INTEGRATIONS.md).

Start the API, then run `npm run dev` in another terminal at the repository root.

```powershell
.\.venv\Scripts\python.exe -m uvicorn api.main:app --host 127.0.0.1 --port 8000
```

Open [DocAI](http://127.0.0.1:3001) using the configured origin. Upload a text PDF, select **Index**, then choose the document when it is ready. Image-only scans require OCR before upload.

</details>

<details>
<summary>Verify without provider keys</summary>

Install the dependencies above. [GitHub Actions](https://github.com/Ke1no/DocAI/actions/workflows/verify.yml) tests PDF ingestion, ranking, citations and proxy behavior using temporary databases, deterministic embeddings and a local HTTP server.

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
npm run typecheck
npm run build
node --test tests/proxy.test.mjs
```

</details>
