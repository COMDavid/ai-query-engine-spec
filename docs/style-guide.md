# Style Guide

This repository follows a specification-first writing style.

## Language

Use RFC-style normative language where appropriate:

| Keyword | Meaning |
|---------|---------|
| MUST | Required behavior |
| MUST NOT | Forbidden behavior |
| SHOULD | Recommended behavior |
| MAY | Optional behavior |

## Terminology

Use the terms defined in `docs/glossary.md`.

Prefer:

- SearchRequest
- LogicalPlan
- PhysicalPlan
- Executor
- ResultSet
- SearchContext

Avoid mixing these with ambiguous alternatives such as QueryRequest, Operator, Result, or Pipeline unless explicitly defined.

## Diagrams

Use Mermaid diagrams.

Prefer simple top-down flowcharts and sequence diagrams.

## Code Examples

Rust examples are reference models, not mandatory implementations.

A specification MAY include Rust, GraphQL, JSON, or Python snippets when they clarify the design.

## Chapter Template

Each architecture chapter SHOULD follow this structure:

```markdown
# Chapter Title

## Abstract
## Motivation
## Goals
## Non Goals
## Architecture
## Reference Model
## Design Invariants
## Rust Reference
## Examples
## Tradeoffs
## Future Evolution
```
