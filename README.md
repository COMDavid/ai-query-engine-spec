# AI Query Engine Specification

> A domain-specific query engine architecture specification for multimodal autonomous driving data.

## Overview

AI Query Engine Specification defines a storage-independent planning and execution architecture for querying autonomous driving datasets such as frames, clips, scenes, objects, trajectories, annotations, embeddings, and raw multimodal assets.

This repository is **specification-first**. It defines architecture, terminology, contracts, and design decisions before implementation.

## Core Architecture

```text
Frontend
    ↓
SearchRequest
    ↓
LogicalPlan
    ↓
PhysicalPlan
    ↓
ExecutionEngine
    ↓
ResultSet
```

## Core Objects

| Object | Responsibility |
|--------|----------------|
| SearchRequest | Canonical search intent model |
| LogicalPlan | Storage-independent query description |
| PhysicalPlan | Executable operator graph |
| Executor | Physical execution operator |
| ResultSet | Intermediate columnar dataset |
| SearchContext | Runtime execution context |

## Documentation

- [Architecture](docs/architecture/README.md)
- [ADR](docs/adr/README.md)
- [Reference](docs/reference/README.md)
- [Examples](docs/examples/README.md)
- [Glossary](docs/glossary.md)
- [Style Guide](docs/style-guide.md)

## Status

Version: `v0.1 Draft`

This repository is currently in the architecture specification phase.

## Build the Docs

This repository uses MkDocs.

```bash
pip install mkdocs mkdocs-material
mkdocs serve
```

## License

TBD.
