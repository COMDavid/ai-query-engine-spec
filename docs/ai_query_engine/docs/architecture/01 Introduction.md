# 01 Introduction

> AI Query Engine Architecture Specification

---

# Abstract

Modern autonomous driving platforms generate and manage massive multimodal datasets, including camera images, LiDAR point clouds, radar observations, HD maps, trajectories, annotations, perception results, simulation artifacts, and AI embeddings.

Unlike traditional business systems, these datasets are rarely accessed through primary keys or simple CRUD operations. Instead, engineers formulate semantic queries that combine metadata predicates, vector similarity, temporal relationships, and spatial constraints.

Traditional storage-centric architectures expose storage engines directly to applications. As the number of storage systems and search modalities increases, this approach introduces strong coupling between applications and infrastructure, making optimization, extensibility, and long-term evolution increasingly difficult.

The AI Query Engine addresses this problem by introducing a unified planning and execution framework. Rather than querying storage systems directly, clients express search intent through a canonical query model. The engine transforms that intent into an optimized execution plan and coordinates multiple storage backends through a unified runtime.

This document defines the architectural foundations of the AI Query Engine.

---

# Background

Autonomous driving data differs fundamentally from traditional transactional data.

A single driving session may contain:

- Multi-camera image streams
- LiDAR point clouds
- Radar observations
- Vehicle trajectories
- HD map elements
- Perception objects
- Planning trajectories
- Semantic embeddings
- Human annotations
- Simulation outputs

These data types exhibit different storage characteristics and indexing strategies.

For example:

| Data Type | Typical Storage |
|------------|-----------------|
| Metadata | PostgreSQL |
| Embeddings | Lance |
| Images | Object Storage |
| Point Clouds | Object Storage |
| Annotation | PostgreSQL |
| Trajectory | Lance |

Applications should not need to understand where each dataset resides.

Instead, applications should describe **what they want**, while the engine determines **how the query should be executed**.

---

# Motivation

Traditional search services often evolve into thin wrappers around storage APIs.

For example:

```
GraphQL

↓

PostgreSQL

↓

GraphQL

↓

Vector Database

↓

GraphQL

↓

Object Storage
```

Every new storage capability introduces new APIs.

Every application must understand multiple query mechanisms.

As the platform grows, query logic becomes fragmented across services.

The AI Query Engine adopts a different model.

Applications communicate with a single semantic interface.

Storage systems become execution backends rather than public APIs.

This separation enables:

- Storage independence
- Unified optimization
- Reusable execution operators
- Consistent query semantics
- Extensible architecture

---

# Goals

The AI Query Engine is designed to achieve the following goals.

## Unified Query Model

All query frontends MUST produce a canonical SearchRequest.

Supported frontends include:

- GraphQL
- REST
- Python SDK
- CLI
- Natural Language (Future)

---

## Storage Independence

Upper layers MUST remain independent of storage implementation details.

Storage engines are replaceable components.

The query engine defines semantics.

Storage adapters provide capabilities.

---

## Extensible Planning

New search capabilities SHOULD be introduced by extending planners and executors rather than modifying existing components.

Examples include:

- OCR Search
- Image Search
- Video Search
- Semantic Search
- Hybrid Search

---

## Columnar Execution

Intermediate data MUST be represented using Apache Arrow.

Executors exchange columnar datasets instead of row-oriented objects.

---

## Composable Execution

Physical execution MUST be composed of reusable executors.

Each executor performs exactly one logical operation.

---

# Non Goals

The AI Query Engine intentionally excludes responsibilities unrelated to query planning and execution.

The following capabilities are outside the scope of this specification.

- Dataset ingestion
- Data synchronization
- ETL pipelines
- Annotation management
- Model training
- Embedding generation
- Object storage lifecycle
- Dataset version management

These responsibilities belong to other platform components.

---

# Architecture Overview

The engine is organized into five architectural layers.

```text
Frontend

↓

SearchRequest

↓

Logical Plan

↓

Physical Plan

↓

Execution Engine
```

Each layer owns exactly one responsibility.

Communication between layers occurs exclusively through well-defined interfaces.

No layer directly depends on implementation details of another layer.

---

# Query Lifecycle

Every query follows the same lifecycle regardless of its origin.

```text
User Query

↓

Frontend

↓

SearchRequest

↓

Logical Planner

↓

Logical Plan

↓

Optimizer

↓

Physical Planner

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

This lifecycle remains consistent for:

- Metadata search
- Vector search
- Spatial search
- Temporal search
- Hybrid search

---

# Core Architectural Principles

The AI Query Engine is built upon several architectural principles.

## Principle 1

Every query MUST have exactly one canonical internal representation.

That representation is SearchRequest.

---

## Principle 2

Planning MUST remain independent of execution.

The planner determines what should be executed.

The execution engine determines how execution occurs.

---

## Principle 3

Logical plans MUST remain storage-independent.

Logical plans describe semantics rather than implementation.

---

## Principle 4

Executors MUST remain stateless.

Execution state belongs to the runtime rather than individual executors.

---

## Principle 5

Apache Arrow MUST be the only intermediate data representation exchanged between executors.

---

## Principle 6

Storage adapters MUST expose capabilities rather than business semantics.

---

# Why an AI Query Engine?

The architecture described in this specification is not a database.

It is not a search engine.

It is not a storage engine.

Instead, it is a domain-specific query engine designed for multimodal AI datasets.

Its responsibility is to transform high-level search intent into an optimized execution strategy capable of coordinating heterogeneous storage systems.

Applications remain independent of storage technologies.

Storage systems remain independent of application semantics.

The AI Query Engine bridges these two domains through planning and execution.

---

# Reading Guide

This specification is organized according to the lifecycle of a query.

Subsequent chapters introduce each stage in detail.

| Chapter | Description |
|----------|-------------|
| Query Model | Canonical representation of user intent |
| Logical Plan | Storage-independent query description |
| Query Optimizer | Rule-based plan transformation |
| Physical Plan | Executable operator graph |
| Execution Model | Runtime architecture |
| Executors | Physical execution operators |
| Arrow Compute | Columnar execution model |
| Storage Adapter | Storage abstraction |
| Ranking | Result ordering |
| Hydration | Result materialization |

Together, these chapters define the complete architecture of the AI Query Engine.