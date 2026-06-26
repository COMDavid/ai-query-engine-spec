# AI Query Engine Specification

AI Query Engine Specification defines a reference architecture for a domain-specific query engine designed for multimodal autonomous driving datasets.

## Why This Exists

Autonomous driving data is rarely queried by primary key. Engineers search using intent:

- Find rainy scenes.
- Find similar pedestrians.
- Retrieve clips with emergency braking.
- Search frames near intersections.
- Combine vector similarity, metadata, temporal constraints, and spatial predicates.

These workloads require a query engine, not a CRUD service.

## Start Reading

- [Architecture Overview](architecture/README.md)
- [Introduction](architecture/01-introduction.md)
- [System Overview](architecture/02-system-overview.md)
- [Query Model](architecture/03-query-model.md)
