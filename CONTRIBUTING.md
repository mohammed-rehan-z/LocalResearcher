# Contributing to LocalResearcher

Thank you for your interest in contributing to **LocalResearcher**. Contributions of bug reports, documentation improvements, test coverage, and code changes are welcome.

All contributors are expected to follow our [Code of Conduct](./CODE_OF_CONDUCT.md).

## Ways to Contribute

- **Report a bug:** Open an issue using the [Bug Report template](./.github/ISSUE_TEMPLATE/bug_report.md) with reproduction steps, environment details (browser or Node.js version), and whether local models (`public/models/`) or CDN fallback were used.
- **Request a feature or ask a question:** Open an issue using the [Feature Request template](./.github/ISSUE_TEMPLATE/feature_request.md).
- **Submit a pull request:** Fork the repository, create a feature branch, make focused changes, add or update tests where applicable, and open a pull request describing what changed and why.

## Local Development Setup

```bash
git clone https://github.com/mohammed-rehan-z/LOCALRESEARCHER.git
cd LOCALRESEARCHER
npm install
```

Optional — pre-download the quantized ONNX models into `public/models/` for 100% offline inference:

```bash
npm run download-models
```

Start the development server:

```bash
npm run dev
```

## Checks Before Opening a Pull Request

Run the unit tests, linter, and production build:

```bash
npm test
npm run lint
npm run build
```

When modifying core modules in `lib/` or `src/`:

- Use explicit `.js` extensions on relative ES module imports (required by Node.js ESM).
- Keep the default ingestion, indexing, retrieval, and Q&A pipeline strictly local (no mandatory cloud API calls or keys).
- Add unit tests in `tests/` for deterministic logic.
- Regenerate `figures/architecture.png` with `python scripts/generate-architecture-diagram.py` if architectural boundaries or pipeline stages change.

## Reporting Security or Privacy Issues

If you discover a vulnerability or an unintended outbound transmission of user documents, queries, or embeddings, please open a minimal issue or contact the maintainer through the repository's GitHub profile before disclosing sensitive details publicly.

## License

By contributing to LocalResearcher, you agree that your contributions will be licensed under the [MIT License](./LICENSE).
