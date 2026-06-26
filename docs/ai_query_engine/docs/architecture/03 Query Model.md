# 03 Query Model

> AI Query Engine Architecture Specification

---

# Abstract

The Query Model defines the canonical representation of user search intent.

Every query frontend, regardless of protocol or syntax, MUST translate user requests into a SearchRequest before entering the planning phase.

SearchRequest is the only query representation understood by the AI Query Engine.

Neither the planner nor the execution engine depends on GraphQL, REST, SDK-specific models, or natural language prompts.

This separation establishes a stable boundary between query frontends and the internal planning engine.

---

# Motivation

Different query frontends expose different syntactic representations.

For example:

- GraphQL expresses queries through a typed schema.
- REST uses JSON payloads.
- Python SDK constructs queries through builder APIs.
- Natural language queries are interpreted by LLMs.
- CLI tools may use command-line flags.

Although these interfaces differ syntactically, they often describe identical search intent.

For example, the following requests are semantically equivalent.

GraphQL

```graphql
query {

  search(

    metadata: {

      weather: RAIN

    }

  ) {

    frameId

  }

}
```

REST

```json
POST /search

{

  "metadata": {

    "weather": "RAIN"

  }

}
```

Python

```python
search() \
    .where(weather="RAIN")
```

Natural Language

```
Find all rainy driving scenes.
```

These requests SHOULD produce exactly the same SearchRequest.

The planner therefore operates on semantics rather than syntax.

---

# Goals

The Query Model is designed to achieve the following goals.

## Canonical Representation

Every frontend MUST generate the same SearchRequest for semantically identical queries.

---

## Language Independence

SearchRequest MUST NOT contain GraphQL-specific concepts.

SearchRequest MUST NOT contain REST-specific concepts.

SearchRequest MUST remain independent of frontend implementation.

---

## Storage Independence

SearchRequest MUST NOT reference:

- Lance
- PostgreSQL
- Object Storage
- SQL
- Index implementation

Storage decisions belong to physical planning.

---

## Immutable

SearchRequest SHOULD be immutable after construction.

Planning stages MAY create transformed copies.

---

## Serializable

SearchRequest MUST be serializable.

This enables:

- Logging
- Debugging
- Testing
- Remote Planning
- Distributed Execution

---

# Query Lifecycle

Every query follows the same transformation pipeline.

```text
GraphQL

↓

Binder

↓

SearchRequest

↓

Logical Plan

↓

Physical Plan
```

The Binder is frontend-specific.

SearchRequest is frontend-independent.

---

# SearchRequest

SearchRequest represents complete user intent.

It does not describe execution.

It does not describe storage.

It describes only what data the user wants.

```