# Current limits and next steps

## Local use

The app uses local PDF files, SQLite and an in-process similarity scan. Users share a workspace only when they share the signed cookie. The browser cookie lasts seven days. Losing the cookie can leave documents on disk without a way to reopen them from the UI. Deleting a PDF removes the file and indexed passages. Agent session records may still contain previously retrieved text.

The current document agent starts a new thread for each question. It is instructed to use document evidence and answer in English. Web search runs in its own panel. The keyword tokenizer recognizes ASCII letters, digits and hyphenated terms. Image-only scans need OCR before indexing.

## Before exposing a public service

- Add account authentication, explicit access policies and a retention process for files, chunks and session history.
- Set upload and provider usage quotas. Test concurrent indexing, timeouts, retries and backups on isolated data.
- Validate the deployed proxy, streaming responses and storage across restarts.
- Evaluate live answers for citation support and appropriate refusal when the PDF lacks evidence. Compare retrieval modes on a labeled set before drawing conclusions about ranking quality.

## Optional extensions

Consider OCR, multilingual tokenization, reranking or an external vector store if the document collection requires them. Record any changes in retrieval quality, latency and cost against the current baseline.
