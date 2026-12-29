# DocAI

[![Verify DocAI](https://github.com/Ke1no/DocAI/actions/workflows/verify.yml/badge.svg?branch=main)](https://github.com/Ke1no/DocAI/actions/workflows/verify.yml)

**Search a PDF, ask a question, and check the answer on the original page.** DocAI lets you compare keyword, semantic and hybrid search over the same files. A document agent returns cited answers. A separate MCP tool searches the public web.

[Run locally](#run-locally) · [Demo](docs/SHOWCASE.md) · [Architecture](docs/ARCHITECTURE.md) · [API](docs/API.md) · [Integrations](docs/INTEGRATIONS.md)

![DocAI finds a project deadline on page one of a two-page PDF](docs/assets/docai-evidence.jpg)

*The local app running a BM25 search on a synthetic PDF. The demo uses test vectors during indexing. BM25 ranks the passages using their text.*

## How it works

- **Ingest** — FastAPI checks each PDF. LangChain loads text by page, splits it into overlapping passages and stores the text, page numbers and OpenAI embeddings in SQLite.
- **Retrieve** — Choose keyword search (BM25), dense search (cosine similarity) or hybrid search (reciprocal rank fusion). Each result links to its source page.
- **Ask** — CopilotKit connects the Next.js UI to a Google ADK agent over AG-UI. Its retrieval tool labels the evidence `[D1]`, `[D2]` and so on. Expand a citation to inspect the passage and open the PDF.
- **Look up public information** — Discover or call the `search_web` tool through MCP over stdio. The web tab accepts a separate public query and uses SerpApi.

## Run locally

Use **Python 3.12**, **Node.js 24** and npm. Run the commands from the repository root. The examples use PowerShell.

```powershell
git clone https://github.com/Ke1no/DocAI.git
Set-Location DocAI
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r api/requirements.txt
npm ci
Copy-Item .env.example .env.local
.\.venv\Scripts\python.exe -c "import secrets; print(secrets.token_hex(32)); print(secrets.token_hex(32))"
```

On macOS or Linux, use `python3.12 -m venv .venv`, replace `.\.venv\Scripts\python.exe` with `.venv/bin/python`, and use `cp .env.example .env.local` for a fresh checkout.

In `.env.local`, paste the two generated values into `AUTH_SECRET` and `AGENT_SERVICE_TOKEN`, one per setting. Set `OPENAI_API_KEY` for indexing and model requests. Choose an available tool-calling model for `OPENAI_MODEL` and an embedding model for `OPENAI_EMBEDDING_MODEL`. Add `SERPAPI_KEY` only for live web searches. See the [configuration guide](docs/INTEGRATIONS.md) for details.

Start FastAPI in the first terminal.

```powershell
.\.venv\Scripts\python.exe -m uvicorn api.main:app --host 127.0.0.1 --port 8000
```

Start Next.js in a second terminal in the same directory.

```powershell
npm run dev
```

Open [DocAI on port 3001](http://127.0.0.1:3001) using the exact configured origin. Check [API health](http://127.0.0.1:8000/health) if the document list fails to load.

Upload a text PDF, click **Index**, then select the file when its status becomes **ready**. Try **Search passages** before **Ask the agent**. Indexing calls the embedding provider even if you plan to search with BM25. Cloud API usage can incur charges.

## Verify without provider keys

Install the dependencies above. The tests use temporary databases, generated PDFs, deterministic embeddings and a local HTTP stand-in for the frontend proxy. They exercise the retrieval tool and its citations without asking a live model for an answer.

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
npm run typecheck
npm run build
node --test tests/proxy.test.mjs
```

## Scope

This is a local research app. Browser sessions separate documents. Files and SQLite databases live in `.data/` by default. Each question starts a new thread. Scanned pages require OCR before upload, the keyword tokenizer targets Latin letters and digits, and the agent is instructed to answer in English. See [current limits and next steps](docs/NEXT_STEPS.md) before public deployment.

The [earlier TXT and Markdown demo](https://github.com/Ke1no/DocAI/tree/3de4029799049388660c948869178a2240930eef) remains available with its original setup and tests. This version uses a new PDF workflow and a separate data format.
