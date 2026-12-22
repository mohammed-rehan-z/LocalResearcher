import test from "node:test";
import assert from "node:assert/strict";

import { cosineSimilarity } from "../lib/embedding-service.js";
import { tokenize, chunkPageText, classifyQueryIntent } from "../lib/rag-engine.js";
import { detectTitleFromFontData } from "../lib/pdf-handler.js";
import { cleanAcademicText, extractNumericalResults } from "../lib/local-summarizer.js";

test("cosineSimilarity handles unit vectors, orthogonal vectors, and edge cases", () => {
  assert.equal(cosineSimilarity([1, 0, 0], [1, 0, 0]), 1);
  assert.equal(cosineSimilarity([1, 0, 0], [0, 1, 0]), 0);
  assert.ok(Math.abs(cosineSimilarity([3, 4], [6, 8]) - 1) < 1e-9);
  assert.equal(cosineSimilarity([], []), 0);
  assert.equal(cosineSimilarity([1, 0], [1, 0, 0]), 0);
  assert.equal(cosineSimilarity([1, 0], [-1, 0]), 0); // clamped to [0, 1]
});

test("tokenize removes stop words and stems academic terms", () => {
  const tokens = tokenize("The evaluating embeddings and quantization methods!");
  assert.ok(!tokens.includes("the"));
  assert.ok(!tokens.includes("and"));
  assert.ok(tokens.includes("evaluat"));
  assert.ok(tokens.includes("embedd"));
  assert.ok(tokens.includes("quantiz"));
  assert.ok(tokens.includes("method"));
});

test("chunkPageText produces overlapping chunks with section metadata", () => {
  const text = "Methodology: " + "neural architecture optimization step ".repeat(40);
  const chunks = chunkPageText(text, 3, "paper-1", 400, 80);

  assert.ok(chunks.length >= 2);
  assert.equal(chunks[0].paperId, "paper-1");
  assert.equal(chunks[0].page, 3);
  assert.equal(chunks[0].section, "methodology");
  assert.equal(chunks[0].id, "paper-1-p3-c0");
  assert.equal(chunks[1].id, "paper-1-p3-c1");
  assert.ok(chunks[0].content.length <= 400);
});

test("chunkPageText returns empty array for empty or whitespace input", () => {
  assert.deepEqual(chunkPageText("", 1, "paper-1"), []);
  assert.deepEqual(chunkPageText("   \n\t  ", 1, "paper-1"), []);
});

test("classifyQueryIntent maps scholarly questions to expected sections", () => {
  assert.equal(classifyQueryIntent("What architecture did the authors propose?"), "methodology");
  assert.equal(classifyQueryIntent("What F1 accuracy score did it achieve?"), "results");
  assert.equal(classifyQueryIntent("Which dataset benchmark was used for evaluation?"), "experiments");
  assert.equal(classifyQueryIntent("What are the key limitations and future work?"), "discussion");
  assert.equal(classifyQueryIntent("Summarize the abstract of this paper"), "abstract");
  assert.equal(classifyQueryIntent("Who funded the workshop?"), "general");
});

test("detectTitleFromFontData picks the largest top-region heading and skips boilerplate", () => {
  const fontItems = [
    { str: "IEEE Transactions on Neural Networks", height: 9, y: 780, x: 50 },
    { str: "Efficient Hybrid Retrieval for Scientific Literature", height: 18, y: 730, x: 60 },
    { str: "Alice Smith, Bob Lee", height: 11, y: 690, x: 80 },
    { str: "Abstract", height: 12, y: 640, x: 50 },
    { str: "We study retrieval over academic PDFs.", height: 10, y: 620, x: 50 },
  ];

  const title = detectTitleFromFontData(fontItems, "fallback-name");
  assert.equal(title, "Efficient Hybrid Retrieval for Scientific Literature");
  assert.equal(detectTitleFromFontData([], "fallback-name"), "fallback-name");
});

test("cleanAcademicText de-hyphenates wrapped words and normalizes whitespace", () => {
  const raw = "transfor-\nmer   models   im-\nprove retrieval";
  assert.equal(cleanAcademicText(raw), "transformer models improve retrieval");
  assert.equal(cleanAcademicText(""), "");
});

test("extractNumericalResults captures benchmark metrics with page attribution", () => {
  const chunks = [
    {
      page: 5,
      section: "results",
      content: "Our proposed retriever achieves 94.2% accuracy on the benchmark dataset with an F1-score: 0.91.",
    },
    {
      page: 2,
      section: "introduction",
      content: "Introduction text with 100% generic prose that should be skipped.",
    },
  ];

  const results = extractNumericalResults(chunks);
  assert.ok(results.length >= 1);
  assert.ok(results.every((r) => r.page === 5));
  assert.ok(results.some((r) => r.value.includes("94.2%") || r.value.includes("0.91")));
});
