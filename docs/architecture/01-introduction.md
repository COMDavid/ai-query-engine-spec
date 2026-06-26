# 01 Introduction

> AI Query Engine Architecture Specification

Status: Draft  
Version: v0.1

---

## Abstract

Modern autonomous driving platforms generate and manage massive multimodal datasets, including camera images, LiDAR point clouds, radar observations, HD maps, trajectories, annotations, perception results, simulation artifacts, and AI embeddings.

Unlike traditional business systems, these datasets are rarely accessed through primary keys or simple CRUD operations. Instead, engineers formulate semantic searches that combine metadata predicates, vector similarity, temporal relationships, and spatial constraints.

Traditional storage-centric architectures expose storage engines directly to applications. As the number of storage systems and search modalities increases, this approach introduces strong coupling between applications and infrastructure, making optimization, extensibility, and long-term evolution increasingly difficult.

The AI Query Engine addresses this problem by introducing a unified planning and execution framework.

---

## Background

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

| Data Type | Typical Storage |
|----------|-----------------|
| Metadata | PostgreSQL |
| Embeddings | Lance |
| Images | Object Storage |
| Point Clouds | Object Storage |
| Annotation | PostgreSQL |
| Trajectory | Lance |

Applications should not need to understand where each dataset resides.

Instead, applications should describe what they want, while the engine determines how the search should be executed.

---

## Motivation

Traditional search services often evolve into thin wrappers around storage APIs.

```text
GraphQL → PostgreSQL
GraphQL → Vector Database
GraphQL → Object Storage
```

Every new storage capability introduces new APIs. Every application must understand multiple query mechanisms. As the platform grows, search logic becomes fragmented across services.

The AI Query Engine adopts a different model.

Applications communicate with a single semantic interface. Storage systems become execution backends rather than public APIs.

This separation enables:

- Storage independence
- Unified optimization
- Reusable execution operators
- Consistent search semantics
- Extensible architecture

---

## Goals

### Unified Query Model

All query frontends MUST produce a canonical SearchRequest.

Supported frontends include:

- GraphQL
- REST
- Python SDK
- CLI
- Natural Language

### Storage Independence

Upper layers MUST remain independent of storage implementation details.

Storage engines are replaceable components.

### Extensible Planning

New search capabilities SHOULD be introduced by extending planners and executors rather than modifying existing components.

### Columnar Execution

Intermediate data MUST be represented using Apache Arrow.

### Composable Execution

Physical execution MUST be composed of reusable executors.

---

## Non Goals

The AI Query Engine intentionally excludes responsibilities unrelated to query planning and execution:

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

## Why an AI Query Engine?

The architecture described in this specification is not a database, not a traditional search engine, and not a storage engine.

It is a domain-specific query engine designed for multimodal AI datasets.

Its responsibility is to transform high-level search intent into an optimized execution strategy capable of coordinating heterogeneous storage systems.
