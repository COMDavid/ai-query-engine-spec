# Glossary

| Term | Definition |
|------|------------|
| User Request | Original input submitted by a client or user-facing interface |
| Search Intent | Semantic meaning of what the user wants to retrieve |
| SearchRequest | Canonical internal model representing search intent |
| LogicalPlan | Storage-independent plan describing what operations should happen |
| Optimizer | Component that rewrites LogicalPlan while preserving semantics |
| PhysicalPlan | Executable operator graph generated from LogicalPlan |
| Executor | Physical execution operator |
| ResultSet | Intermediate columnar dataset exchanged by executors |
| SearchContext | Runtime context containing tenant, permission, trace, deadline, and cancellation state |
| Storage Adapter | Abstraction over concrete storage engines |
| Hydration | Materialization of requested fields into the final response |
| Projection | Requested output fields |
| Predicate | Filter condition |
| Ranking | Ordering strategy for search results |
| Frontend | User-facing query interface such as GraphQL, SDK, REST, CLI, or LLM |
