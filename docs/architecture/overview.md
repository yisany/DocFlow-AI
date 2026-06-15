# Architecture Overview

## Initial delivery path

```text
Web upload
  -> API document record
  -> Worker parse job
  -> Parser registry
  -> DOCX parser adapter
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

## First milestone

Upload one DOCX, execute parsing asynchronously, display progress, preview the generated Markdown files, and download the output archive. RAGFlow indexing and chat follow after this workflow is stable.

