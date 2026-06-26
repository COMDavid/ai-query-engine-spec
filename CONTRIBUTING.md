# Contributing

This repository follows a specification-first workflow.

## Contribution Workflow

1. Propose an issue or ADR for major design changes.
2. Update the relevant architecture or reference document.
3. Keep terminology consistent with `docs/glossary.md`.
4. Use RFC language where appropriate: MUST, SHOULD, MAY, MUST NOT.
5. Include Mermaid diagrams for non-trivial workflows.
6. Keep implementation-specific details out of specification chapters unless explicitly marked as reference examples.

## Document Status

Each major document SHOULD include one of the following statuses:

- Draft
- Review
- Accepted
- Frozen
- Deprecated

## Commit Style

Recommended commit messages:

```text
docs: add system overview
docs: define canonical query model
adr: accept SearchRequest as canonical query model
```
