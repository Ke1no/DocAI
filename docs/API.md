# API reference

Use the browser-facing Next.js routes at `http://127.0.0.1:3001`. The service proxy forwards an allowlisted request with a server-held bearer token and a workspace ID derived from a signed cookie. Write requests must come from `APP_ORIGIN`. The Python service listens on loopback port 8000.

| Browser route | FastAPI route | Result |
| --- | --- | --- |
| GET `/api/service/documents` | GET `/documents` | List the current workspace's PDFs |
| POST `/api/service/documents` | POST `/documents` | Upload a multipart `file` and return a document ID with status 201 |
| GET `/api/service/documents/{id}` | GET `/documents/{id}` | Read the original PDF |
| DELETE `/api/service/documents/{id}` | DELETE `/documents/{id}` | Remove the PDF and its chunks |
| POST `/api/service/documents/{id}/index` | POST `/documents/{id}/index` | Parse, embed and persist passages |
| POST `/api/service/search` | POST `/search` | Return up to five ranked passages |
| GET `/api/service/web-search` | GET `/web-search` | Discover the local MCP tool |
| POST `/api/service/web-search` | POST `/web-search` | Search the public web with a separate query |
| GET `/api/copilotkit/info` | CopilotKit runtime | Discover the document agent |
| POST `/api/copilotkit/agent/document_ai/run` | POST `/run` | Stream AG-UI events, answer text and citation state |

FastAPI also exposes `GET /health` for a local readiness check. A successful response confirms the server is running. It does not contact model providers.

## Passage search

Send JSON using IDs returned by the document list.

```json
{
  "document_ids": ["<indexed-document-id>"],
  "question": "Project deadline",
  "mode": "hybrid"
}
```

The supported modes are `lexical`, `dense` (default) and `hybrid`. Each item includes `id`, `document_id`, `name`, `page`, `text` and `score`. Pages start at 1. A selection accepts 1–10 indexed documents. A missing or inaccessible document returns 404. An unindexed selection returns 409.

## Public search

Send `{"query":"public research topic"}` to the web-search route. The query must contain 1–400 characters after trimming. The response contains a `sources` array of up to five results with `title`, `url` and `text`.
