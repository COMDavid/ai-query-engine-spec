# 02 System Overview

> AI Query Engine Architecture Specification

Status: Draft  
Version: v0.1

---

## Abstract

The AI Query Engine is a domain-specific query engine designed for autonomous driving data.

Its responsibility is to transform user search intent into an optimized execution plan capable of retrieving heterogeneous multimodal datasets from multiple storage systems.

Unlike traditional search services, the AI Query Engine separates query representation, planning, optimization, physical execution, and storage access into independent architectural layers.

---

## Architecture Overview

The engine consists of five major layers.

```mermaid
flowchart TD
    A[Query Frontend]
    B[SearchRequest]
    C[Logical Planner]
    D[LogicalPlan]
    E[Rule Optimizer]
    F[Physical Planner]
    G[PhysicalPlan]
    H[ExecutionEngine]
    I[ResultSet / Apache Arrow]
    J[Storage Adapter]
    K[Lance]
    L[PostgreSQL]
    M[Object Storage]

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
    I --> J
    J --> K
    J --> L
    J --> M
```

Every layer owns a single responsibility.

Communication between adjacent layers occurs only through stable interfaces.

---

## Layer Responsibilities

| Layer | Responsibility |
|------|----------------|
| Frontend | Accept and validate user requests |
| SearchRequest | Canonical search intent model |
| Planner | Build logical and physical plans |
| Execution Engine | Execute physical operators |
| Storage Adapter | Access storage systems |

---

## End-to-End Lifecycle

Every search follows the same lifecycle.

```mermaid
sequenceDiagram
    participant Client
    participant Frontend
    participant Planner
    participant Runtime
    participant Storage

    Client->>Frontend: User Request
    Frontend->>Planner: SearchRequest
    Planner->>Planner: Build LogicalPlan
    Planner->>Planner: Optimize LogicalPlan
    Planner->>Planner: Build PhysicalPlan
    Planner->>Runtime: PhysicalPlan
    Runtime->>Storage: Execute Storage Operations
    Storage-->>Runtime: RecordBatch
    Runtime-->>Frontend: ResultSet
    Frontend-->>Client: Response
```

This lifecycle remains consistent for:

- Metadata search
- Vector search
- Spatial search
- Temporal search
- Hybrid search

---

## Query Frontend

The frontend exposes query interfaces to applications.

Supported frontends include:

- GraphQL
- REST
- Python SDK
- CLI
- Natural Language

The frontend is responsible for:

- Parsing
- Validation
- Authentication
- Authorization
- Request normalization

The frontend MUST NOT access storage directly.

---

## SearchRequest

SearchRequest is the canonical internal representation of user search intent.

Every frontend MUST generate a SearchRequest.

The remainder of the engine understands only SearchRequest.

This guarantees that planning remains independent of query language.

---

## Planner

The planner transforms SearchRequest into an executable plan.

Planning consists of three phases:

```text
SearchRequest
    ↓
LogicalPlan
    ↓
Optimizer
    ↓
PhysicalPlan
```

The planner MUST NOT execute searches.

The planner MUST NOT access storage directly.

---

## Execution Engine

The execution engine executes PhysicalPlan.

Responsibilities include:

- Scheduling
- Context propagation
- Executor orchestration
- Result streaming
- Error propagation

Execution is independent of GraphQL and other frontends.

---

## Apache Arrow

Apache Arrow is the unified in-memory data model.

All executors exchange Arrow RecordBatch-based ResultSet objects.

Advantages include:

- Zero-copy processing
- SIMD optimization
- Vectorized execution
- Efficient filtering
- Cache-friendly layout

---

## Storage Adapter

Storage adapters isolate storage-specific implementations.

The engine never interacts directly with Lance, PostgreSQL, or Object Storage.

Instead, storage adapters expose common capability interfaces.

---

## Design Invariants

The following invariants MUST hold:

1. Frontends MUST produce SearchRequest.
2. Planners MUST operate on SearchRequest and plans only.
3. LogicalPlan MUST remain storage-independent.
4. PhysicalPlan MUST represent executable operators.
5. Executors MUST exchange ResultSet.
6. ResultSet MUST be columnar.
7. Storage adapters MUST hide storage implementation details.

---

## Summary

The AI Query Engine separates search processing into independent architectural layers.

Planning is independent of execution.

Execution is independent of query language.

Storage is independent of application semantics.

This separation provides a stable foundation for future capabilities, including distributed execution, additional storage engines, new query frontends, and advanced optimization strategies.
