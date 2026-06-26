# Preface

> AI Query Engine Architecture Specification
>
> Version: 1.0 (Draft)

---

# Why This Document Exists

Modern autonomous driving platforms manage enormous volumes of heterogeneous data.

A single driving session may contain synchronized camera images, LiDAR point clouds, radar observations, GNSS trajectories, HD map information, perception results, planning outputs, simulation artifacts, annotations, and machine learning embeddings.

Unlike traditional business systems, these datasets are rarely accessed through primary keys or simple CRUD operations.

Instead, engineers ask questions such as:

- Find all rainy driving scenes.
- Find clips similar to this image.
- Search for pedestrians within 20 meters of an intersection.
- Retrieve all frames containing emergency braking.
- Find similar trajectories within a specific geographic region.
- Search by semantic embedding.
- Combine metadata, vector similarity, spatial constraints, and temporal conditions in a single query.

These are no longer database lookups.

They are query execution problems.

As the diversity of search requirements increases, exposing storage systems directly to applications becomes increasingly difficult to maintain.

Different storage engines expose different APIs.

Different query types require different execution strategies.

Different optimization opportunities emerge depending on query semantics.

Consequently, the central challenge is no longer **where the data is stored**, but **how queries are represented, planned, optimized, executed, and materialized**.

This document describes the architecture of an **AI Query Engine** designed specifically for autonomous driving data platforms.

Rather than documenting a particular implementation, this specification defines the architectural model, core abstractions, execution pipeline, and design principles required to build a scalable multimodal query engine.

---

# Audience

This document is intended for:

- Backend engineers implementing the query engine.
- Infrastructure engineers responsible for storage systems.
- Platform architects designing autonomous driving data platforms.
- Contributors extending the execution engine.
- Researchers interested in multimodal query systems.

Readers are expected to have a basic understanding of:

- GraphQL
- Distributed systems
- Columnar data processing
- Apache Arrow
- Vector search
- Rust (recommended)

---

# Scope

This document specifies the architecture of the AI Query Engine.

It focuses on:

- Query language abstraction
- Internal query representation
- Logical planning
- Query optimization
- Physical planning
- Execution pipeline
- Executor runtime
- Columnar computation
- Storage abstraction
- Ranking
- Hydration
- Plugin architecture
- Performance considerations

The document intentionally avoids implementation details that are unrelated to the query engine itself.

Topics such as:

- Dataset ingestion
- Model training
- Embedding generation
- Data annotation
- Workflow orchestration
- Object storage management

are outside the scope of this specification.

---

# Philosophy

The architecture presented in this document is built around a simple idea.

> Applications describe **what** they need.
>
> The query engine determines **how** the request should be executed.

This separation between query semantics and execution strategy is the foundation of every modern query engine.

The AI Query Engine applies the same principle to multimodal autonomous driving data.

Clients never communicate directly with storage engines.

Storage engines never understand user queries.

Instead, every request passes through a unified planning and execution pipeline.

This architecture provides:

- Storage independence
- Extensibility
- Optimization opportunities
- Consistent programming model
- Long-term maintainability

---

# Architecture at a Glance

The AI Query Engine is organized into several independent layers.

```text
                Query Frontend

      GraphQL / SDK / REST / CLI / LLM

                     │

                     ▼

              SearchRequest Model

                     │

                     ▼

              Logical Planner

                     │

                     ▼

               Logical Plan

                     │

                     ▼

              Rule Optimizer

                     │

                     ▼

              Physical Planner

                     │

                     ▼

              Physical Plan

                     │

                     ▼

             Execution Engine

                     │

                     ▼

             Apache Arrow Compute

                     │

                     ▼

       Storage Adapters / Indexes

                     │

                     ▼

    LanceDB / PostgreSQL / Object Storage
```

Each layer owns exactly one responsibility.

Communication between layers occurs only through well-defined interfaces.

No layer depends on implementation details of another layer.

---

# Core Design Principles

This specification follows several architectural principles.

## Separation of Concerns

Each component has one clearly defined responsibility.

API layers do not perform execution.

Executors do not understand GraphQL.

Storage adapters do not implement business logic.

---

## Unified Query Model

Every query, regardless of its source, is translated into a canonical internal representation.

This representation is called **SearchRequest**.

SearchRequest is the only query model understood by the query engine.

---

## Storage Independence

Storage technologies evolve continuously.

The query engine must remain independent of any particular storage implementation.

Storage engines provide capabilities.

The query engine provides semantics.

---

## Pipeline-Oriented Execution

Queries are executed through a pipeline composed of independent execution operators.

Each operator performs exactly one task.

Operators can therefore be:

- reused
- reordered
- optimized
- tested independently
- extended through plugins

---

## Columnar Processing

Intermediate data is represented using Apache Arrow.

Executors exchange columnar datasets rather than row-oriented objects.

This enables:

- zero-copy processing
- SIMD optimization
- efficient filtering
- vectorized execution

---

## Extensibility

New query capabilities should be implemented by introducing new planners, optimizers, or executors rather than modifying existing components.

The architecture is designed to evolve incrementally.

---

# Reading Guide

The remainder of this document is organized according to the lifecycle of a query.

```
Query

↓

SearchRequest

↓

Logical Plan

↓

Optimizer

↓

Physical Plan

↓

Execution Engine

↓

ResultSet

↓

Hydration

↓

Response
```

Each chapter introduces one stage of this lifecycle.

Earlier chapters define the abstractions.

Later chapters explain how these abstractions interact during query execution.

Readers unfamiliar with the project are encouraged to read the chapters in order.

Experienced contributors may navigate directly to the sections relevant to their work.

---

# Terminology

Throughout this specification, several terms have precise meanings.

| Term | Definition |
|------|------------|
| Query | User search intent |
| SearchRequest | Canonical internal request model |
| Logical Plan | Storage-independent query description |
| Optimizer | Rule-based plan transformation |
| Physical Plan | Executable operator graph |
| Executor | Physical execution operator |
| ResultSet | Intermediate columnar dataset |
| SearchContext | Runtime execution context |
| Hydration | Materialization of requested fields |
| Storage Adapter | Abstraction over storage engines |

These terms are used consistently throughout the document.

---

# Conformance

This document is an architecture specification rather than an implementation guide.

Different implementations may vary internally.

However, conforming implementations should preserve the architectural principles and core abstractions defined by this specification.

Future revisions of this document may introduce additional execution strategies, storage adapters, optimization rules, or query frontends without changing the overall architecture.