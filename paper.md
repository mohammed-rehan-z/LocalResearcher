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
    affiliation: 1
affiliations:
  - name: HKBK College of Engineering, Bengaluru, Karnataka, India
    index: 1
date: 20 December 2026
bibliography: paper.bib
---

# Summary

Researchers often need to find and compare information across dozens of papers. LocalResearcher is an open-source JavaScript tool that lets them search, ask questions about and summarize collections of scientific PDFs entirely inside the web browser, so that the papers never have to be uploaded anywhere. Documents are parsed, split into chunks, embedded and indexed on the user's device. By default, no document text, query or embedding is sent to a server, no API key is needed, and there is no per-token cost. It is available as a web application (https://localresearcher.vercel.app/) and as an npm package (`localresearcher`) whose `LocalResearcher` class exposes `ingest` and `query` methods, so the same components can be reused in other Next.js, Node.js or browser projects.

# Statement of need

Literature review requires reading and comparing many papers. General-purpose large language model (LLM) assistants have finite context windows, charge per token, require uploading manuscripts to a third party, and can generate statements that are not supported by the source [@ji2023]. This is a problem for unpublished work, peer-review material and embargoed data. Retrieval-augmented generation [@lewis2020] reduces the context problem, but typical deployments still rely on remote embedding services, vector stores and generators. LocalResearcher targets researchers, students and developers who need multi-paper search and question answering without a server, an account or a cost, and who want answers that point back to a page of their own documents.

# State of the field

Local RAG applications such as local-rag [@localrag] run offline but require installing and operating a separate model runtime such as Ollama. Scholarly PDF parsers such as GROBID [@lopez2009] extract metadata and structure with trained models but are Java services that are normally deployed on a server. Browser inference libraries such as Transformers.js [@transformersjs] and PDF.js [@pdfjs] provide the building blocks but not a scholarly workflow. LocalResearcher combines these components into a zero-install tool aimed at scientific papers. It does not aim to match the structural accuracy of GROBID or the fluency of large hosted models, and no head-to-head comparison with either was performed.

# Software design

The pipeline runs in the browser through WebAssembly:

- **Ingestion** (`lib/pdf-handler.js`): PDF.js text and font extraction, title and author detection from font sizes, recursive band and column segmentation for multi-column layouts, and a Tesseract [@smith2007] OCR fallback for scanned pages.
- **Indexing and retrieval** (`lib/rag-engine.js`): overlapping 800-character chunks with section tags, vocabulary-constrained spelling correction, and hybrid scoring that combines cosine similarity of all-MiniLM-L6-v2 embeddings [@reimers2019; @minilmcard] with normalized Okapi BM25 [@robertson2009], plus bigram and section-intent boosts.
- **Question answering** (`lib/embedding-service.js`, `src/index.js`): a DistilBERT extractive reader [@sanh2019; @distilcard] applied to retrieved chunks, followed by an answer composer that selects supporting sentences and attaches page citations. An optional small local sequence-to-sequence model [@wu2023lamini] and an optional user-supplied cloud LLM adapter exist but are off by default.
- **Summarization** (`lib/local-summarizer.js`): salience-weighted TextRank with maximal marginal relevance.
- **Storage** (`lib/db.js`): IndexedDB with a localStorage fallback.

The main design choice is to favor small quantized models and extractive, cited outputs so that everything runs on commodity hardware with no network dependency. The trade-offs are limited answer fluency and a reader that was not trained to abstain: when the paper contains no answer, it still returns some passage. Chunks are read independently, which keeps every model input within the encoder's length limit but means that answers needing evidence from several passages are handled only by the sentence-level composer. Models are quantized and loaded through Transformers.js, which runs on the CPU, so the tool trades speed for portability; a relevance gate in the experimental variant partly addresses abstention. Processed papers persist in the browser, so a library can be reopened without re-embedding.

# Research impact statement

The software was built to support the author's own multi-paper literature reviews and is publicly available under the MIT license. We have no usage statistics, third-party adoption or citations to report. To establish credible near-term significance, we evaluated the retrieval and answer-extraction components on the Qasper benchmark [@dasigi2021] (development split, 892 questions with annotated evidence). The hybrid retriever places an evidence passage in the top five chunks for 55.2% of questions, compared with 48.8% for keyword-only TF-IDF, 54.0% for BM25 and 53.7% for dense-only retrieval; an experimental enhanced variant using reciprocal rank fusion [@cormack2009], hierarchical chunking and re-ranking reaches 62.9% (paired $t$-test, $p<0.001$). The extractive reader performs poorly on this benchmark (token F1 9.8%) and almost never abstains on unanswerable questions (0.7%, rising to 7.4% with a relevance gate). In command-line tests under Node.js on a laptop, indexing took 1.15 to 1.40 s per paper and a 250-paper library was queried in 0.72 s. These results come from a benchmark harness whose hybrid configuration ($\alpha=0.7$) differs slightly from the released defaults ($\alpha=0.68$), and the enhanced variant is a separate experimental module; PDF parsing, OCR and summarization quality were not evaluated.

# AI usage disclosure

Generative AI (Claude, developed by Anthropic) was used to help draft and edit this paper. The author reviewed the text, verified the reported figures against the benchmark outputs, and takes full responsibility for the content. All reported numbers were produced by the author's benchmark scripts and not by an AI system.

# Acknowledgements

The author received no funding for this work.

# References
