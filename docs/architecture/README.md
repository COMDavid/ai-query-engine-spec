# Architecture Specification

This directory contains the architecture specification of the AI Query Engine.

## Structure

| File | Purpose |
|------|---------|
| `00-preface.md` | Why this specification exists |
| `01-introduction.md` | Problem background and motivation |
| `02-system-overview.md` | End-to-end architecture |
| `03-query-model.md` | Canonical SearchRequest model |
| `04-logical-plan.md` | Storage-independent logical plan |
| `05-query-optimizer.md` | Rule-based optimizer |
| `06-physical-plan.md` | Executable operator graph |
| `07-execution-model.md` | Runtime and execution contract |
| `08-executors.md` | Physical executors |
| `09-arrow-compute.md` | Columnar compute model |
| `10-storage-adapter.md` | Storage abstraction |
| `11-ranking.md` | Ranking model |
| `12-hydration.md` | Result materialization |
| `13-plugin-system.md` | Extension architecture |
| `14-observability.md` | Metrics, tracing, logging |
| `15-performance.md` | Performance considerations |
| `16-deployment.md` | Deployment model |
| `17-future-evolution.md` | Roadmap and future design |

## Architecture Principle

The engine follows a fixed transformation chain:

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
