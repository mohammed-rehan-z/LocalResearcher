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

Researchers often need to search and compare dozens of papers. LocalResearcher (`v1.5.0`) is an open-source JavaScript tool for querying, summarizing and organizing scientific PDFs directly in the web browser, without uploading manuscripts to a server. Documents are parsed, segmented, split into passages, converted into numerical embeddings and indexed on the user's device via WebAssembly and ONNX Runtime. By default, no document text, query or embedding leaves the browser, no API key is required, and there is no per-token cost; quantized weights are cached in IndexedDB after first load or pre-downloaded for offline startup. It ships as a web app (<https://localresearcher.vercel.app/>) and an ESM npm package (`localresearcher`) exposing `LocalResearcher.ingest` and `query` for browser, Next.js and Node.js projects.

# Statement of need

Literature review involves reading and comparing many papers. General-purpose large language model (LLM) assistants impose context limits, charge per token, require uploading manuscripts to third parties, and can hallucinate unsupported claims [@ji2023]—unacceptable for unpublished, peer-review or embargoed work. Retrieval-augmented generation (RAG) [@lewis2020] eases context limits, but typical setups still depend on remote embedding, vector-store and generation services. LocalResearcher serves researchers, students and developers needing multi-paper search, summarization and page-cited question answering with no server, account or per-token cost.

# State of the field

Local RAG tools such as local-rag [@localrag] run offline but require installing a separate runtime such as Ollama. Scholarly parsers such as GROBID [@lopez2009] accurately extract bibliographic structure using trained models, but run as Java server services. Browser libraries like Transformers.js [@transformersjs] and PDF.js [@pdfjs] provide low-level inference and parsing primitives, not a scholarly workflow.

LocalResearcher was built separately rather than contributed upstream because these projects target different runtimes or scopes. A zero-install browser pipeline conflicts with local-rag's Ollama server architecture and would not remove GROBID's Java server requirement. Conversely, multi-column layout recovery, hybrid scholarly retrieval, page-level citations and multi-paper review workflows fall outside PDF.js's and Transformers.js's domain-agnostic scope. LocalResearcher composes them into an end-to-end tool for scientific PDFs, without aiming to match GROBID's parsing accuracy or hosted LLMs' fluency (no head-to-head comparison was performed).

# Software design

The pipeline runs client-side via WebAssembly (or in Node.js via the `localresearcher` npm package). Figure \ref{fig:architecture} shows the three on-device lanes separated from optional network integrations.

![System architecture of LocalResearcher (`v1.5.0`), separating the on-device execution zone (PDF/OCR ingestion, hybrid retrieval, QA, TextRank/MMR summarization and IndexedDB storage) from optional network integrations (initial asset/model bootstrap, SSE literature search and off-by-default cloud LLM adapter).\label{fig:architecture}](figures/architecture.png){width=100%}

## Ingestion and layout recovery (`lib/pdf-handler.js`)

PDFs are read locally as an `ArrayBuffer` (up to five PDFs per browser batch; `File`, `Buffer`, `Blob` or `ArrayBuffer` in the SDK) and parsed concurrently across pages with PDF.js [@pdfjs]. First-page font transform matrices drive title and author detection (`detectTitleFromFontData`, `detectAuthorsFromFontData`), restricting title candidates to the top 55% of the page, filtering DOI/affiliation boilerplate, and grouping lines within 2 pt of the largest font.

Text items are grouped by median glyph height and tested for central-gutter gaps wider than $1.8 \times \text{medianHeight}$. Multi-column pages are partitioned into contiguous single-column and multi-column bands (classified as 2- or 3-column), producing `single-column`, `multi-column` or `mixed` output with soft-hyphen merging and margin page-number removal. Pages with fewer than 40 extracted characters are rendered at `2.0x` scale and processed locally by a lazy Tesseract.js [@smith2007] WebAssembly worker (`layout: "ocr-scanned"`).

## Indexing and hybrid retrieval (`lib/rag-engine.js`)

Pages are split into overlapping 800-character chunks (`overlap = 150`), snapping end boundaries to a space past 70% of the window and tagging heuristic sections (`abstract`, `introduction`, `methodology`, `experiments`, `results`, `discussion`, `conclusion`, `related`, `body`). Queries undergo stop-word removal, morphological stemming, bigram extraction and section-intent classification. Out-of-vocabulary tokens (length $\ge 4$) receive bounded Levenshtein spell correction (edit distance $\le 2$) against the corpus vocabulary. Per-chunk token frequencies and bigrams are cached in a `WeakMap`.

`retrieveChunks` fuses normalized Okapi BM25 [@robertson2009] ($k_1 = 1.5$, $b = 0.75$) with dense cosine similarity over L2-normalized 384-dimensional `all-MiniLM-L6-v2` vectors [@reimers2019; @minilmcard]:

$$
s_{\text{BM25}} = \frac{r_{\text{BM25}}}{r_{\text{BM25}} + 2.0}, \qquad
S(q, d) = \alpha s_{\text{dense}} + (1 - \alpha) s_{\text{BM25}} + b_{\text{bigram}} + b_{\text{intent}}
$$

with default $\alpha = 0.68$ (BM25-only fallback if embeddings fail), bigram phrase boost $b_{\text{bigram}} \in [0, 0.12]$, and intent boost $b_{\text{intent}} = 0.15$ for matching sections. Cosine similarity uses a dot-product fast path for unit vectors.

## Local models, QA and grounded synthesis (`lib/embedding-service.js`, `lib/local-summarizer.js`, `src/index.js`)

Three quantized (INT8) ONNX models run as promise-locked lazy singletons:

| Model (ONNX, INT8) | Task | Safeguards / parameters |
| :--- | :--- | :--- |
| `all-MiniLM-L6-v2` [@minilmcard] | Embeddings | 384-d unit vectors; 600-entry LRU cache |
| `distilbert-base-uncased-distilled-squad` [@distilcard] | Extractive QA | Single-paper top-3 chunks; exit $>0.65$; gate $>0.25$ |
| `LaMini-Flan-T5-77M` [@wu2023lamini] | Seq2Seq synthesis | Greedy; `rep_penalty=1.2`; 140 tok; 8 s timeout |

Single-paper queries evaluate the top three chunks with DistilBERT SQuAD [@sanh2019; @distilcard], forwarding spans above `0.25` as a cited lead-in. All scoped queries (`@all`, `@selected`, `@paper`) then enter `synthesizeAnswer()`, which pre-filters up to 36 sentences, reranks them (`0.65` semantic + `0.35` lexical + up to `0.08` rank boost), flags low confidence (`topScore < 0.22`, zero lexical overlap), and deduplicates overlaps ($> 0.65$). When confident, `LaMini-Flan-T5-77M` generates a brief answer grounded in at most 1,100 characters of the top four sentences within an 8 s timeout, falling back to extractive output otherwise. Responses attach clickable `[Page X]` citations and quote blockquotes, sanitized with `DOMPurify`.

## Summarization, persistence and optional integrations

`textRankSummary` samples up to 45 abbreviation-safe sentences per section, builds a cosine-similarity centrality graph with academic salience boosts (`+0.14` metrics, `+0.14` contribution verbs, `+0.08` lead bias), and selects diverse sentences via maximal marginal relevance (MMR, $\lambda = 0.72$). Missing headers are filled via semantic RAG, while deterministic extractors capture datasets, keywords and up to 20 numerical results.

Browser persistence (`lib/db.js`) uses IndexedDB (`LocalResearcherDB`: `papers` and `chats` stores) with a `localStorage` fallback (stripping vectors above 4 MB). The web studio (`app/dashboard/page.js`) provides comparison matrices, batch summarization, BibTeX/CSV/Markdown exports and an independent SSE search route (`app/api/search/stream/route.js`, `lib/scraper.js`) querying seven open sources (arXiv, PubMed, Semantic Scholar, CrossRef, MDPI, Springer, IEEE). A LangChain cloud LLM adapter (`lib/ai-service.js`) is off by default and activates only with a user-supplied API key.

## Design rationale and trade-offs

Using compact quantized models keeps processing local on commodity hardware. Document text, queries and embeddings never leave the device by default; however, first browser load fetches ONNX weights from Hugging Face CDN (`env.allowRemoteModels = true`) unless pre-downloaded via `npm run download-models`, and `loadPdfJS()` loads PDF.js `3.11.174` from CDN in browser mode. Trade-offs include lower fluency than hosted LLMs, an extractive reader not trained to abstain on unanswerable queries, independent chunk scoring (leaving cross-passage synthesis to sentence composition) and slower CPU WebAssembly throughput mitigated by caching, early exit and bounded generation timeouts.

# Research impact statement

Built to support the author's multi-paper literature reviews, LocalResearcher is MIT-licensed with no external usage statistics, adoption or citations to report yet. On the Qasper benchmark [@dasigi2021] (dev split, 892 evidence-annotated questions):

| Variant / metric | Value | Notes |
| :--- | ---: | :--- |
| TF-IDF / Dense-only / BM25 Hit@5 | 48.8% / 53.7% / 54.0% | Baselines |
| **Released hybrid retriever Hit@5** | **55.2%** | Harness used $\alpha=0.70$ (default $0.68$) |
| Experimental RRF + hierarchical + rerank [@cormack2009] | 62.9% | Paired $t$-test, $p<0.001$; not bundled |
| DistilBERT token F1 / abstention | 9.8% / 0.7% | 7.4% abstention with relevance gate |
| Laptop Node.js indexing / 250-paper query | 1.15–1.40 s / 0.72 s | Runtime throughput |

Neither the benchmark harness nor the experimental variant is bundled here, and PDF parsing, OCR and summarization quality were not evaluated.

# AI usage disclosure

Antigravity, Claude (Anthropic) and Gemini (Google) assisted with generating and editing the codebase, architecture figure script and documentation; Claude and Gemini also assisted with drafting and editing this paper. The author reviewed all code, figures and text, verified reported figures against benchmark script outputs, and takes full responsibility for both the software and paper. All quantitative results were produced by benchmark scripts, not by an AI system.

# Acknowledgements

The author received no funding for this work.

# References
