"""Exercise the real PDF, SQLite and HTTP paths with deterministic test vectors."""

import asyncio
import io
import os
import secrets
import tempfile
import unittest
from types import SimpleNamespace
from unittest.mock import patch

from fastapi.testclient import TestClient
from pypdf import PdfWriter
from pypdf.generic import DecodedStreamObject, DictionaryObject, NameObject

# The app configures storage on import. Always isolate the tests from .env.local.
_data = tempfile.TemporaryDirectory()
unittest.addModuleCleanup(_data.cleanup)
_env = patch.dict(os.environ, {
    "DOCUMENTAI_DATA_DIR": _data.name,
    "AGENT_SERVICE_TOKEN": secrets.token_hex(32),
    "OPENAI_API_KEY": "offline-test",
    "SERPAPI_KEY": "",
    "LITELLM_LOCAL_MODEL_COST_MAP": "True",
    "LANGSMITH_TRACING": "false",
    "LANGCHAIN_TRACING_V2": "false",
    "OTEL_SDK_DISABLED": "true",
})
_env.start()
unittest.addModuleCleanup(_env.stop)

from api import hybrid, retrieval, storage
from api.agent import retrieve_documents
from api.main import app


def sample_pdf():
    """Two text pages with separate facts, no external fonts or files."""
    pdf = PdfWriter()
    font = pdf._add_object(DictionaryObject({
        NameObject("/Type"): NameObject("/Font"),
        NameObject("/Subtype"): NameObject("/Type1"),
        NameObject("/BaseFont"): NameObject("/Helvetica"),
    }))
    for line in ("The project deadline is December 15, 2026.",
                 "The second milestone is retrieval quality evaluation."):
        page = pdf.add_blank_page(612, 792)
        page[NameObject("/Resources")] = DictionaryObject({
            NameObject("/Font"): DictionaryObject({NameObject("/F1"): font}),
        })
        text = DecodedStreamObject()
        text.set_data(f"BT /F1 12 Tf 65 730 Td ({line}) Tj ET".encode("ascii"))
        page[NameObject("/Contents")] = pdf._add_object(text)
    out = io.BytesIO()
    pdf.write(out)
    return out.getvalue()


class TestVectors:
    def embed_query(self, text):
        return [1.0, 0.0] if "deadline" in text else [0.0, 1.0]

    def embed_documents(self, texts):
        return [self.embed_query(text) for text in texts]


class DocAITests(unittest.TestCase):
    def setUp(self):
        self.client = self.enterContext(TestClient(app))
        self.enterContext(patch.object(retrieval, "embeddings", return_value=TestVectors()))
        self.headers = {
            "authorization": "Bearer " + os.environ["AGENT_SERVICE_TOKEN"],
            "x-documentai-owner": "session:" + secrets.token_hex(12),
        }

    def upload(self):
        data = sample_pdf()
        response = self.client.post("/documents", headers=self.headers,
                                    files={"file": ("notes.pdf", data, "application/pdf")})
        self.assertEqual(response.status_code, 201)
        doc_id = response.json()["id"]
        path = f"/documents/{doc_id}"
        self.assertEqual(self.client.get(path, headers=self.headers).content, data)
        return doc_id

    def index(self, doc_id):
        result = self.client.post(f"/documents/{doc_id}/index", headers=self.headers)
        self.assertEqual(result.json(), {"indexed": 2})

    def test_pdf_search_and_delete(self):
        doc_id = self.upload()
        query = {"document_ids": [doc_id], "question": "deadline"}
        self.assertEqual(self.client.post("/search", json=query, headers=self.headers).status_code, 409)
        self.index(doc_id)
        for mode in ("lexical", "dense", "hybrid"):
            with self.subTest(mode=mode):
                result = self.client.post("/search", headers=self.headers, json={**query, "mode": mode})
                self.assertEqual(result.status_code, 200)
                first = result.json()[0]
                self.assertEqual((first["document_id"], first["page"]), (doc_id, 1))
                self.assertIn("December 15", first["text"])
        missing = {**query, "mode": "lexical", "question": "zebras"}
        self.assertEqual(self.client.post("/search", headers=self.headers, json=missing).json(), [])
        path = storage.path_for(self.headers["x-documentai-owner"], doc_id)
        self.assertEqual(self.client.delete(f"/documents/{doc_id}", headers=self.headers).status_code, 200)
        self.assertFalse(path.exists())
        self.assertEqual(self.client.post("/search", json=query, headers=self.headers).status_code, 404)
        with storage.db() as db:
            count = db.execute("SELECT COUNT(*) FROM chunks WHERE document_id=?", (doc_id,)).fetchone()[0]
        self.assertEqual(count, 0)

    def test_retrieval_tool_provides_page_citations(self):
        doc_id = self.upload()
        self.index(doc_id)
        context = SimpleNamespace(user_id=self.headers["x-documentai-owner"],
                                  state={"document_ids": [doc_id], "retrieval_mode": "hybrid"})
        result = asyncio.run(retrieve_documents("milestone", context))
        self.assertEqual(context.state["sources"], result["sources"])
        source = result["sources"][0]
        self.assertEqual((source["citation"], source["page"]), ("D1", 2))
        self.assertIn("evaluation", source["text"])

    def test_sessions_are_separate(self):
        self.assertEqual(self.client.get("/documents").status_code, 401)
        doc_id = self.upload()
        self.index(doc_id)
        other = {**self.headers, "x-documentai-owner": "session:other"}
        self.assertEqual(self.client.get("/documents", headers=other).json(), [])
        url = f"/documents/{doc_id}"
        self.assertEqual(self.client.get(url, headers=other).status_code, 404)
        self.assertEqual(self.client.post(url + "/index", headers=other).status_code, 404)
        query = {"document_ids": [doc_id], "question": "deadline"}
        self.assertEqual(self.client.post("/search", json=query, headers=other).status_code, 404)
        self.assertEqual(self.client.delete(url, headers=other).status_code, 404)
        self.assertEqual(self.client.get(url, headers=self.headers).status_code, 200)

    def test_upload_limits(self):
        for data, expected in ((b"wrong format", 400), (b"x" * (5 * 1024 * 1024 + 1), 413)):
            result = self.client.post("/documents", headers=self.headers, files={"file": ("bad.pdf", data)})
            self.assertEqual(result.status_code, expected)

    def test_rank_fusion_uses_position_and_deduplicates_each_list(self):
        scores = hybrid.rrf([[("a", 9), ("b", 1), ("a", 0)], [("b", 0.5)]])
        self.assertEqual([item[0] for item in scores], ["b", "a"])
        self.assertAlmostEqual(scores[0][1], 1 / 62 + 1 / 61)
        self.assertAlmostEqual(scores[1][1], 1 / 61)

    def test_mcp_discovery_and_missing_key(self):
        info = self.client.get("/web-search", headers=self.headers)
        self.assertEqual(info.status_code, 200, info.text)
        self.assertEqual(info.json()["name"], "search_web")
        result = self.client.post("/web-search", json={"query": "public demo"}, headers=self.headers)
        self.assertEqual(result.status_code, 503)
