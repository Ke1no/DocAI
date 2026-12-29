# Reproduce the DocAI demo

The [README screenshot](assets/docai-evidence.jpg) shows the running app with synthetic text. The screenshot uses the two-page fixture in [the API tests](../tests/test_docai.py) and replaces the embedding client with deterministic test vectors. The BM25 search, PDF parsing, SQLite storage and source link use the application code.

## Try the workflow

1. Create a text PDF with the two short paragraphs in [project-notes.txt](../examples/project-notes.txt), one per page. Save it as `project-notes.pdf`.
2. Follow **Run locally** in the [README](../README.md). The app calls the configured embedding provider when you select **Index**.
3. Upload the PDF, click **Index** and select the document once its status becomes **ready**.
4. Choose **Keyword BM25**, search for `Project deadline`, then click **Check original**. Page 1 contains the date December 15, 2026.
5. Try **Hybrid BM25 + dense**. In **Ask the agent**, ask “What is the second milestone?” and compare the cited passage with page 2.
6. In **MCP web search**, click **Discover tool**. Look for `search_web`. A live web search requires a SerpApi key.
7. Delete the sample and check that it disappears from the document list.

The live indexing, semantic search, model and public search steps may use paid APIs. For a key-free check, run the [automated tests](../README.md) under **Verify without provider keys**.
