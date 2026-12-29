# Configuration and data flow

Both services load settings from the repository root. Copy [the template](../.env.example) to `.env.local` once. Restart both processes after changes.

| Setting | Purpose |
| --- | --- |
| `APP_ORIGIN` | Exact browser origin, including the scheme and port, with no trailing slash |
| `AGENT_SERVICE_URL` | FastAPI base URL used by the Next.js server |
| `AUTH_SECRET` | Signs the browser cookie. Use a unique random value of at least 32 characters. Changing it invalidates existing browser identities. |
| `AGENT_SERVICE_TOKEN` | Shared service credential. Use a different random value of at least 32 characters, identical on the two servers. |
| `DOCUMENTAI_DATA_DIR` | Local data directory, relative to the project root or absolute |
| `OPENAI_API_KEY` | Authorizes indexing, query embeddings and generated answers |
| `OPENAI_MODEL` | Tool-calling chat model available to your account through LiteLLM |
| `OPENAI_EMBEDDING_MODEL` | Embedding model. Reindex after changing it. |
| `SERPAPI_KEY` | Optional credential for live public web searches |

## Which requests leave the machine?

- Upload, PDF viewing, deletion, keyword search on an existing index and MCP tool discovery use local services.
- Indexing sends extracted passage text for embedding. Dense and hybrid searches send the query for embedding. The document agent sends the question and retrieved evidence to the configured model.
- The separate web panel sends the public search string to SerpApi through the MCP subprocess. Keep private document text out of these queries.

Store credentials only on the server. Keep the local data folder private. Documents, embeddings and session history can contain sensitive text. Use synthetic or approved files when testing.

## Troubleshooting

- **The document list fails to load** — Check `/health`, both secrets, and the FastAPI URL. Open the exact URL in `APP_ORIGIN`.
- **Indexing fails** — Check that the file contains selectable text, fits the page and passage limits, and that your embedding provider is available. Check the Python console for details.
- **The answer fails** — Verify model access and tool support, then confirm all selected PDFs are indexed.
- **The web tool is discovered but search fails** — Discovery is local. Searching also needs a configured SerpApi key and available quota.
