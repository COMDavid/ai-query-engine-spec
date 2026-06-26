# ADR-0001: Canonical Query Model

Status: Accepted

## Context

The engine requires a single canonical internal representation for user search intent.

Candidate names included:

- SearchRequest
- QueryRequest

## Decision

The canonical internal model is named `SearchRequest`.

## Rationale

The engine is a domain-specific search engine for AI data rather than a general SQL or OLAP engine.

The term `SearchRequest` expresses domain intent more clearly than `QueryRequest`.

It also avoids ambiguous phrases such as `query(QueryRequest)`.

## Consequences

All frontends MUST translate user input into SearchRequest.

All planning components MUST consume SearchRequest rather than frontend-specific request models.

## Alternatives

### QueryRequest

Rejected because it is too generic and conflicts with common database terminology.
