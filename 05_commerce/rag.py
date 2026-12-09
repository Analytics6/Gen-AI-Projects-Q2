"""Local hybrid search. No embedding download or remote index."""

import os
import re
import math
import hashlib
from collections import Counter
from functools import lru_cache
from langchain_core.documents import Document
from langchain_core.retrievers import BaseRetriever
from seed import ROOT
from pypdf import PdfReader
import json


def load_pages():
    docs = []
    for item in json.loads((ROOT / "data/manifest.json").read_text()):
        path = ROOT / "data/pdfs" / (item["id"] + ".pdf")
        for page_no, page in enumerate(PdfReader(path).pages, 1):
            lines = [x.strip() for x in page.extract_text().splitlines() if x.strip()]
            if len(lines) < 5 or lines[1] != item["title"]:
                raise ValueError("Unexpected handbook layout: " + path.name)
            doc = dict(**item, body=" ".join(lines[2:-1]), pdf=path.name, page=page_no)
            docs.append(doc)
    return docs


DOCS = load_pages()

os.environ.setdefault("ANONYMIZED_TELEMETRY", "False")
import chromadb  # noqa: E402
from chromadb.config import Settings  # noqa: E402

STOP = set(
    "i my the a an and is are can do how what which when where for of it in to me about you show please tell with does have this that much any your want would like also need on get".split()
)


def words(s):
    return [
        w.removesuffix("s") if len(w) > 4 else w
        for w in re.findall("[a-z0-9]+", s.lower())
        if w not in STOP
    ]


def vector(s):
    v = [0.0] * 768
    for w in words(s):
        for t in [w, w] + [w[i : i + 3] for i in range(len(w) - 2)]:
            v[
                int.from_bytes(
                    hashlib.blake2s(t.encode(), digest_size=4).digest(), "little"
                )
                % 768
            ] += 1
    norm = math.sqrt(sum(x * x for x in v)) or 1
    return [x / norm for x in v]


def content(d):
    return d["title"] + ". " + d["body"]


@lru_cache
def index():
    client = chromadb.EphemeralClient(settings=Settings(anonymized_telemetry=False))
    col = client.get_or_create_collection(
        "handbook", metadata={"hnsw:space": "cosine"}, embedding_function=None
    )
    col.upsert(
        ids=[d["id"] for d in DOCS],
        embeddings=[vector(content(d)) for d in DOCS],
        metadatas=[{"kind": d["kind"]} for d in DOCS],
    )
    return col


class Hybrid(BaseRetriever):
    kind: str

    def _get_relevant_documents(self, query, *, run_manager):
        docs = [d for d in DOCS if d["kind"] == self.kind]
        result = index().query(
            query_embeddings=[vector(query)],
            where={"kind": self.kind},
            n_results=len(docs),
            include=["distances"],
        )
        sim = dict(zip(result["ids"][0], result["distances"][0]))
        terms = set(words(query))
        freq = Counter(w for d in docs for w in set(words(content(d))))

        def score(d):
            hits = terms.intersection(words(content(d) + " " + d["id"]))
            title = terms.intersection(
                words(d["title"] + " " + d["id"] + " " + d.get("category", ""))
            )
            return (
                sum(1 + math.log((len(docs) + 1) / (1 + freq[w])) for w in hits)
                + 4 * len(title)
                + 1
                - sim[d["id"]]
            )

        ranked = sorted(docs, key=score, reverse=True)
        return [
            Document(
                page_content=d["body"],
                metadata=dict(
                    id=d["id"], title=d["title"], page=1, score=round(score(d), 3)
                ),
            )
            for d in ranked[:1]
        ]
