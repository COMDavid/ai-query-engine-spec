# 02 System Overview

> AI Query Engine Architecture Specification

---

# Abstract

The AI Query Engine is a domain-specific query engine designed for autonomous driving data.

Its responsibility is to transform user search intent into an optimized execution plan capable of retrieving heterogeneous multimodal datasets from multiple storage systems.

Unlike traditional search services, the AI Query Engine separates:

- Query representation
- Query planning
- Query optimization
- Physical execution
- Storage access

into independent architectural layers.

This separation enables storage independence, reusable execution operators, extensibility, and long-term maintainability.

---

# Architecture Overview

The engine consists of five major layers.

```mermaid
flowchart TD

    A[Query Frontend]

    B[SearchRequest]

    C[Logical Planner]

    D[Logical Plan]

    E[Rule Optimizer]

    F[Physical Planner]

    G[Physical Plan]

    H[Execution Engine]

    I[Apache Arrow]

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

# Layer Responsibilities

| Layer | Responsibility |
|---------|----------------|
| Frontend | Accept user queries |
| SearchRequest | Canonical query model |
| Planner | Build execution plans |
| Execution Engine | Execute physical operators |
| Storage Adapter | Access storage systems |

---

# End-to-End Query Lifecycle

Every query follows the same lifecycle.

```mermaid
sequenceDiagram

participant Client

participant Frontend

participant Planner

participant Runtime

participant Storage

Client->>Frontend: Query

Frontend->>Planner: SearchRequest

Planner->>Planner: Build Logical Plan

Planner->>Planner: Optimize

Planner->>Planner: Build Physical Plan

Planner->>Runtime: Physical Plan

Runtime->>Storage: Execute

Storage-->>Runtime: RecordBatch

Runtime-->>Frontend: ResultSet

Frontend-->>Client: Response
```

Regardless of query type, every request follows this execution model.

---

# Architectural Layers

## Query Frontend

The frontend exposes query interfaces to applications.

Supported frontends include:

- GraphQL
- REST (Future)
- Python SDK (Future)
- CLI (Future)
- Natural Language (Future)

The frontend is responsible for:

- Parsing
- Validation
- Authentication
- Authorization
- Request normalization

The frontend MUST NOT access storage directly.

---

## SearchRequest

SearchRequest is the canonical internal representation of user intent.

Every frontend MUST generate a SearchRequest.

The remainder of the engine understands only SearchRequest.

This guarantees that planning remains independent of query language.

---

## Planner

The planner transforms SearchRequest into an executable plan.

Planning consists of three phases.

```text
SearchRequest

↓

Logical Plan

↓

Optimizer

↓

Physical Plan
```

The planner never executes queries.

The planner never accesses storage.

---

## Execution Engine

The execution engine executes PhysicalPlan.

Responsibilities include:

- Scheduling
- Context propagation
- Executor orchestration
- Result streaming
- Error propagation

Execution is entirely independent of GraphQL.

---

## Apache Arrow

Apache Arrow is the unified in-memory data model.

All executors exchange Arrow RecordBatch objects.

Advantages include:

- Zero-copy processing
- SIMD optimization
- Vectorized execution
- Efficient filtering
- Cache-friendly layout

No executor exchanges row-oriented objects.

---

## Storage Adapter

Storage adapters isolate storage-specific implementations.

The engine never interacts directly with:

- Lance
- PostgreSQL
- Object Storage

Instead, storage adapters expose a common capability interface.

This abstraction enables storage replacement without affecting planning or execution.

---

# Component Relationships

The architecture intentionally separates semantics from implementation.

```text
Query

↓

SearchRequest

↓

Logical Plan

↓

Physical Plan

↓

Executor

↓

Arrow RecordBatch

↓

Storage
```

Each transformation reduces ambiguity while increasing implementation specificity.

---

# Why Layered Planning?

Planning is separated into logical and physical stages.

Logical planning answers:

> What operations should be performed?

Examples:

- Filter
- Vector Search
- Projection
- Aggregation

Physical planning answers:

> How should those operations be executed?

Examples:

- MetadataExecutor
- VectorExecutor
- MergeExecutor
- RankingExecutor

This separation enables optimization before execution.

---

# Design Principles

The architecture follows several invariant principles.

## Separation of Semantics and Execution

Logical plans describe semantics.

Physical plans describe execution.

---

## Storage Independence

No planner component depends on storage implementation.

---

## Stateless Execution

Executors operate only on input ResultSet.

Execution state is managed by the runtime.

---

## Columnar Data Flow

Intermediate data MUST be represented using Apache Arrow.

---

## Composable Operators

Physical execution consists of reusable executors.

Complex queries are composed from simple operators.

---

# Runtime Architecture

The execution engine consists of several runtime components.

```mermaid
flowchart LR

A[Physical Plan]

B[Scheduler]

C[Executor]

D[ResultSet]

E[SearchContext]

F[Arrow RecordBatch]

A --> B

B --> C

C --> D

C --> E

D --> F
```

The runtime owns execution state.

Executors remain stateless.

---

# Storage Architecture

```mermaid
flowchart TD

Query

↓

Execution Engine

↓

Storage Adapter

↓

Lance

Storage Adapter

↓

PostgreSQL

Storage Adapter

↓

Object Storage
```

Storage implementations are hidden behind adapters.

Future storage engines can be introduced without modifying upper layers.

---

# Summary

The AI Query Engine separates query processing into independent architectural layers.

Each layer owns a single responsibility.

Planning is independent of execution.

Execution is independent of storage.

Storage is independent of query language.

This separation provides a stable architectural foundation for future capabilities, including distributed execution, additional storage engines, new query languages, and advanced optimization strategies.