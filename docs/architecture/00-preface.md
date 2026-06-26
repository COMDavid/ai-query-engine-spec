# 00 Preface

> AI Query Engine Architecture Specification

Status: Draft  
Version: v0.1

---

## Why This Document Exists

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

These are no longer simple database lookups.

They are query execution problems.

As search requirements become more diverse, exposing storage systems directly to applications becomes increasingly difficult to maintain. Different storage engines expose different APIs. Different query types require different execution strategies. Different optimization opportunities emerge depending on query semantics.

Consequently, the central challenge is no longer where the data is stored, but how search intent is represented, planned, optimized, executed, and materialized.

This document describes the architecture of an AI Query Engine designed specifically for autonomous driving data platforms.

Rather than documenting one implementation, this specification defines the architectural model, core abstractions, execution pipeline, and design principles required to build a scalable multimodal query engine.

---

## Audience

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
- Rust

---

## Scope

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

The document intentionally avoids implementation details unrelated to the query engine itself.

Topics such as dataset ingestion, model training, embedding generation, data annotation, workflow orchestration, and object storage lifecycle management are outside the scope of this specification.

---

## Philosophy

The architecture presented in this document is built around a simple idea:

> Applications describe what they need.
>
> The query engine determines how the request should be executed.

This separation between query semantics and execution strategy is the foundation of modern query engines.

The AI Query Engine applies the same principle to multimodal autonomous driving data.

Clients never communicate directly with storage engines. Storage engines never understand user queries. Instead, every request passes through a unified planning and execution pipeline.

---

## Reading Guide

The remainder of this specification is organized according to the lifecycle of a query.

```text
User Request
    ↓
SearchRequest
    ↓
LogicalPlan
    ↓
Optimizer
    ↓
PhysicalPlan
    ↓
ExecutionEngine
    ↓
ResultSet
    ↓
Hydration
    ↓
Response
```

Each chapter introduces one stage of this lifecycle.
