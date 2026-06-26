# AI Query Engine Architecture

> Search Service Design for Autonomous Driving Data Platform

## 1. Vision

Search Service 是整个 Data Platform 的统一查询入口，不是 CRUD Service，也不是 Lance SDK 的包装层。

它的定位是 **AI Query Engine**，负责统一查询 AI 数据，并组织 Hybrid Search、权限控制、Hydration 和 Ranking。

### Goals

- 统一查询入口
- GraphQL API
- Hybrid Search
- 高性能随机读取
- 可扩展 Execution Pipeline

### Non Goals

- ETL
- Embedding 生成
- Dataset 管理
- Label 管理

---

## 2. High Level Architecture

```text
          Web / SDK / Notebook
                    │
              GraphQL API
                    │
            Search Resolver
                    │
             SearchRequest
                    │
             Search Planner
                    │
          Execution Pipeline
                    │
 Metadata / Vector / Spatial
 Temporal / Merge / Ranking
         Hydration Executor
                    │
         Apache Arrow Compute
                    │
     Lance   PostgreSQL   S3
```

---

## 3. 为什么使用 GraphQL

GraphQL 同时承担：

- Query Language
- Projection
- Field Selection

因此不再维护额外 JSON DSL。

例如：

```graphql
query {
  search(
    text:"pedestrian"
    weather:RAIN
    city:BEIJING
    limit:100
  ){
    frame{
      id
      timestamp
    }
    preview
    annotation{
      bbox
    }
  }
}
```

GraphQL Resolver 将请求转换为 SearchRequest。

---

## 4. SearchRequest

```rust
pub struct SearchRequest {

    pub metadata: MetadataFilter,

    pub vector: Option<VectorQuery>,

    pub spatial: Option<SpatialFilter>,

    pub temporal: Option<TemporalFilter>,

    pub full_text: Option<String>,

    pub selected_fields: FieldMask,

    pub limit: usize,
}
```

SearchRequest 是 Search Service 内部统一模型。

---

## 5. Search Planner

Planner 不负责执行。

负责：

- Executor Selection
- Dependency Analysis
- Pipeline Generation

输出：

ExecutionPipeline。

---

## 6. Execution Pipeline

```text
SearchRequest
      │
MetadataExecutor
      │
VectorExecutor
      │
SpatialExecutor
      │
TemporalExecutor
      │
MergeExecutor
      │
RankingExecutor
      │
HydrationExecutor
      │
SearchResponse
```

统一接口：

```rust
trait SearchExecutor {

    fn execute(
        &self,
        ctx: SearchContext,
    ) -> SearchContext;
}
```

---

## 7. Executors

### MetadataExecutor

负责 Metadata Filter。

### VectorExecutor

负责 ANN Search。

### SpatialExecutor

负责 Geo Search。

### TemporalExecutor

负责时间过滤。

### MergeExecutor

负责：

- Union
- Intersection
- Score Merge

### RankingExecutor

综合：

- Vector Score
- Metadata Score
- FTS Score
- Freshness

### HydrationExecutor

根据 GraphQL Selection Set 完成数据补全。

---

## 8. Storage Layer

Search Service 不直接暴露 Lance。

所有 Lance 调用统一封装。

Lance 负责：

- Random Read
- Predicate Pushdown
- ANN
- Scalar Index
- Snapshot

---

## 9. Apache Arrow Compute

Lance 返回 Arrow RecordBatch。

Search Service 使用 Arrow Compute：

- Filter
- Take
- Sort
- Project
- Limit
- Merge

避免数据复制。

---

## 10. Permission

所有查询先经过 Permission Filter。

自动增加：

- Project
- Dataset
- Tenant

限制。

---

## 11. Cache

两层缓存：

- Query Cache
- Hydration Cache

---

## 12. Rust Project Layout

```text
search-service/

api/
graphql/
planner/
executor/
storage/
hydrator/
permission/
cache/
```

---

## 13. 技术选型

| Layer | Technology |
|------|------------|
| API | Axum |
| GraphQL | async-graphql |
| Planner | Custom Planner |
| Execution | Executor Pipeline |
| Compute | Apache Arrow |
| Storage | Lance |
| Metadata | PostgreSQL |
| Cache | Redis |
| Object Storage | S3 |
| Runtime | Tokio |

---

## 14. Future Evolution

- Plugin Executor
- Semantic Search
- Multi Cluster
- Streaming Search
- Query Federation

---

## 15. Summary

职责划分：

| Component | Responsibility |
|-----------|----------------|
| GraphQL | Query API + Field Selection |
| Planner | Execution Pipeline Generation |
| Executors | Query Execution |
| Arrow | Column Compute |
| Lance | Storage Engine |
| PostgreSQL | Metadata |
| S3 | Raw Assets |

整个系统遵循：

GraphQL → SearchRequest → Planner → Execution Pipeline → Arrow Compute → Lance

Search Service 专注 AI 查询语义，Lance 专注高性能存储与随机读取，两者职责清晰，便于后续扩展 Hybrid Search、Semantic Search 和更多 Executor。
