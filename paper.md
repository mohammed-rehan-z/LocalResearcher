---
title: 'LocalResearcher: a privacy-preserving, browser-native tool for hybrid retrieval, question answering and summarization over scientific PDFs'
tags:
  - JavaScript
  - retrieval-augmented generation
  - scientific document processing
  - question answering
  - summarization
  - privacy
authors:
  - name: Mohammed Rehan Z
    orcid: 0009-0001-0568-9519
    affiliation: 1
affiliations:
  - name: HKBK College of Engineering, Bengaluru, Karnataka, India
    index: 1
date: 20 December 2026
bibliography: paper.bib
---

# Summary

Researchers often need to search and compare dozens of papers. LocalResearcher is an open-source JavaScript tool for querying, summarizing and organizing scientific PDFs directly in the web browser, without uploading manuscripts to a server. Documents are parsed, split into passages, converted into numerical vectors (embeddings) and indexed on the user's device. By default, no document text, query or embedding leaves the browser, no API key is required, and there is no per-token cost; quantized model weights are cached locally after first load or pre-downloaded for offline startup. It ships as a web app (<https://localresearcher.vercel.app/>) and an npm package (`localresearcher`) exposing `LocalResearcher.ingest` and `query` for Next.js, Node.js and browser projects.

# Statement of need

Literature review involves reading and comparing many papers. General-purpose large language model (LLM) assistants impose context limits, charge per token, require uploading manuscripts to third parties, and can hallucinate unsupported claims [@ji2023]—unacceptable for unpublished, peer-review or embargoed work. Retrieval-augmented generation [@lewis2020] eases context limits, but typical setups still depend on remote embedding, vector-store and generation services. LocalResearcher serves researchers, students and developers seeking multi-paper search, summarization and question answering with no server, account or per-token cost, and with page-cited answers.

# State of the field

Local RAG tools such as local-rag [@localrag] run offline but require installing a separate runtime such as Ollama. Scholarly parsers such as GROBID [@lopez2009] accurately extract structure using trained models, but run as Java server services. Browser libraries like Transformers.js [@transformersjs] and PDF.js [@pdfjs] supply low-level inference and parsing primitives, not a scholarly workflow.

LocalResearcher was built separately rather than contributed upstream because those projects target different runtimes or scopes. A zero-install browser pipeline conflicts with local-rag's Ollama server architecture and would not remove GROBID's Java server requirement. Conversely, multi-column academic layout recovery, hybrid scholarly retrieval, page-level citations and multi-paper review workflows fall outside the domain-agnostic scope of PDF.js and Transformers.js. LocalResearcher composes them into an end-to-end tool for scientific PDFs, without aiming to match GROBID's parsing accuracy or hosted LLMs' fluency (no head-to-head comparison was performed).

# Software design

The pipeline runs client-side via WebAssembly (and in Node.js via the npm package):

- **Ingestion** (`lib/pdf-handler.js`): PDF.js text and font extraction, font-size title/author detection, recursive band and column segmentation for multi-column layouts, and Tesseract [@smith2007] OCR fallback for scanned pages.
- **Indexing and retrieval** (`lib/rag-engine.js`): overlapping 800-character chunks with section tags, vocabulary-constrained spell correction, and hybrid scoring combining all-MiniLM-L6-v2 cosine similarity [@reimers2019; @minilmcard] with normalized Okapi BM25 [@robertson2009], bigram and section-intent boosts.
- **Question answering** (`lib/embedding-service.js`, `lib/local-summarizer.js`, `src/index.js`): a DistilBERT extractive reader [@sanh2019; @distilcard] with high-confidence early exit, followed by a sentence composer attaching page citations. When confidence is sufficient, a quantized local `LaMini-Flan-T5-77M` model [@wu2023lamini] runs by default with an 8 s timeout for brief grounded synthesis, falling back to extractive output if it fails or times out. A cloud LLM adapter (`lib/ai-service.js`) is off by default and activates only with a user-supplied API key.
- **Summarization** (`lib/local-summarizer.js`): salience-weighted TextRank with maximal marginal relevance.
- **Storage** (`lib/db.js`): IndexedDB with a localStorage fallback.

The core choice is small quantized models with cited, evidence-grounded outputs for commodity hardware without a backend. On first browser load, ONNX weights are fetched from Hugging Face CDN and cached in IndexedDB (`env.allowRemoteModels = true` in `lib/embedding-service.js`) unless pre-downloaded into `public/models/` via `npm run download-models`; document text, queries and embeddings remain local by default. The trade-offs are lower fluency than large hosted LLMs and an extractive reader not trained to abstain, which still returns passages for unanswerable queries. Scoring chunks independently fits small encoder limits but leaves cross-passage reasoning to sentence composition. CPU execution via Transformers.js trades speed for zero-install portability, while timeout-bounded Seq2Seq synthesis preserves responsiveness and citation provenance. IndexedDB persistence avoids re-embedding when reopening a library.

# Research impact statement

Built to support the author's multi-paper literature reviews, the software is published under the MIT license; we have no usage statistics, external adoption or citations to report. To demonstrate near-term significance, retrieval and answer extraction were evaluated on the Qasper benchmark [@dasigi2021] (development split, 892 questions with annotated evidence). The hybrid retriever places an evidence passage in the top five chunks for 55.2% of questions, versus 48.8% for TF-IDF, 54.0% for BM25 and 53.7% for dense-only retrieval; an experimental variant using reciprocal rank fusion [@cormack2009], hierarchical chunking and re-ranking reaches 62.9% (paired $t$-test, $p<0.001$). The extractive reader scores poorly (token F1 9.8%) and rarely abstains on unanswerable questions (0.7%, or 7.4% with a relevance gate). Under Node.js on a laptop, indexing took 1.15–1.40 s per paper and querying 250 papers took 0.72 s. The benchmark harness uses $\alpha=0.7$ rather than the released default ($\alpha=0.68$); neither the harness nor the experimental variant is bundled in this repository. PDF parsing, OCR and summarization quality were not evaluated.

# AI usage disclosure

Antigravity, Claude (Anthropic) and Gemini (Google) were used to assist in generating and editing the software codebase and documentation; Claude (Anthropic) was also used to help draft and edit this paper. The author reviewed the generated code, documentation and text, verified the reported figures against benchmark script outputs, and takes full responsibility for both the software and this paper. All quantitative results were produced by benchmark scripts, not by an AI system.

# Acknowledgements

The author received no funding for this work.

# References
