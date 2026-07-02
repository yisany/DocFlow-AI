# Architecture Overview

## Initial delivery path

```text
Web upload (DOCX / Markdown / TXT)
  -> API document record
  -> Worker parse job
  -> derive DocType and run bounded preflight
  -> automatic or explicit business Parser selection
  -> deterministic Extractor/Parser routing
  -> physical extraction and business parsing
  -> parse quality checker
  -> Standard artifacts
  -> RAGFlow indexing adapter
  -> Knowledge assistant
```

## Boundaries

1. HTTP handlers create and inspect jobs; they do not parse documents directly.
2. Workers invoke parsers through the format-neutral `DocumentParser` protocol.
3. Parser implementations return local artifact metadata and never write database records.
4. RAGFlow details remain inside `packages/ragflow_client`.
5. The browser communicates only with the DocFlow API and never stores external service keys.
6. Extractors own physical extraction; business Parsers own semantic organization.
7. Routing snapshots, quality reports, and controlled pipeline errors remain queryable on ParseJob.

## Current milestone

The completed v0.5 routing path supports DOCX (`job-guide`/`generic`), Markdown (`generic`), and TXT
(`generic`) through one API and Worker workflow. PDF, office formats beyond DOCX, and OCR are planned
for v0.6. New formats must reuse the DocType/Extractor/business Parser split and must not reintroduce
Profiles as a public routing concept.
