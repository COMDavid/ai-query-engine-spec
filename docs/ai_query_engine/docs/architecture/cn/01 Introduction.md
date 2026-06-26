# 01 引言

> AI 查询引擎架构规范

---

# 摘要

现代自动驾驶平台生成和管理海量多模态数据集，包括摄像头图像、激光雷达点云、雷达观测、高精度地图、轨迹、标注、感知结果、仿真产物和 AI 嵌入向量。

与传统业务系统不同，这些数据集很少通过主键或简单的 CRUD 操作访问。相反，工程师制定语义查询，结合元数据谓词、向量相似度、时间关系和空间约束。

传统的存储中心架构将存储引擎直接暴露给应用程序。随着存储系统和搜索模态数量的增加，这种方法导致应用程序和基础设施之间的强耦合，使优化、扩展性和长期演进变得越来越困难。

AI 查询引擎通过引入统一的规划和执行框架来解决这个问题。客户端不是直接查询存储系统，而是通过规范化的查询模型表达搜索意图。引擎将该意图转换为优化的执行计划，并通过统一的运行时协调多个存储后端。

本文档定义了 AI 查询引擎的架构基础。

---

# 背景

自动驾驶数据与传统事务数据有根本区别。

单次驾驶会话可能包含：

- 多摄像头图像流
- LiDAR 点云
- 雷达观测
- 车辆轨迹
- 高精度地图元素
- 感知对象
- 规划轨迹
- 语义嵌入向量
- 人工标注
- 仿真输出

这些数据类型表现出不同的存储特性和索引策略。

例如：

| 数据类型 | 典型存储 |
|------------|-----------------|
| Metadata | PostgreSQL |
| Embeddings | Lance |
| Images | Object Storage |
| Point Clouds | Object Storage |
| Annotation | PostgreSQL |
| Trajectory | Lance |

应用程序不应该需要了解每个数据集的存储位置。

相反，应用程序应该描述**想要什么**，而由引擎决定**如何执行查询**。

---

# 动机

传统搜索服务通常演变成存储 API 的简单包装层。

例如：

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

每增加一种新的存储能力就引入新的 API。

每个应用程序必须理解多种查询机制。

随着平台的发展，查询逻辑在各个服务之间变得碎片化。

AI 查询引擎采用不同的模式。

应用程序通过单一语义接口进行通信。

存储系统成为执行后端而非公共 API。

这种分离实现了：

- 存储独立性
- 统一优化
- 可复用的执行算子
- 一致的查询语义
- 可扩展的架构

---

# 目标

AI 查询引擎旨在实现以下目标。

## 统一查询模型

所有查询前端必须产生规范化的 SearchRequest。

支持的前端包括：

- GraphQL
- REST
- Python SDK
- CLI
- Natural Language (Future)

---

## 存储独立性

上层必须独立于存储实现细节。

存储引擎是可替换的组件。

查询引擎定义语义。

存储适配器提供能力。

---

## 可扩展规划

新的搜索能力应该通过扩展规划器和执行器来引入，而不是修改现有组件。

例如：

- OCR Search
- Image Search
- Video Search
- Semantic Search
- Hybrid Search

---

## 列式执行

中间数据必须使用 Apache Arrow 表示。

执行器交换列式数据集而非面向行的对象。

---

## 可组合执行

物理执行必须由可复用的执行器组成。

每个执行器恰好执行一个逻辑操作。

---

# 非目标

AI 查询引擎有意排除与查询规划和执行无关的职责。

以下能力不在本规范的范围内。

- 数据集导入 (Dataset ingestion)
- 数据同步 (Data synchronization)
- ETL 管道 (ETL pipelines)
- 标注管理 (Annotation management)
- 模型训练 (Model training)
- 嵌入生成 (Embedding generation)
- 对象存储生命周期 (Object storage lifecycle)
- 数据集版本管理 (Dataset version management)

这些职责属于平台的其他组件。

---

# 架构概览

引擎组织为五个架构层。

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

每个层恰好负责一项职责。

层间通信完全通过明确定义的接口进行。

任何层都不直接依赖于另一层的实现细节。

---

# 查询生命周期

无论查询来源如何，每个查询都遵循相同的生命周期。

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

此生命周期对于以下查询保持一致：

- 元数据搜索 (Metadata search)
- 向量搜索 (Vector search)
- 空间搜索 (Spatial search)
- 时间搜索 (Temporal search)
- 混合搜索 (Hybrid search)

---

# 核心架构原则

AI 查询引擎建立在若干架构原则之上。

## 原则 1

每个查询必须有且仅有一个规范化的内部表示。

该表示就是 SearchRequest。

---

## 原则 2

规划必须独立于执行。

规划器决定应该执行什么。

执行引擎决定如何执行。

---

## 原则 3

逻辑计划必须保持存储无关性。

逻辑计划描述语义而非实现。

---

## 原则 4

执行器必须保持无状态。

执行状态属于运行时而非单个执行器。

---

## 原则 5

Apache Arrow 必须是执行器之间交换的唯一中间数据表示。

---

## 原则 6

存储适配器必须暴露能力而非业务语义。

---

# 为什么需要 AI 查询引擎？

本规范描述的架构不是数据库。

不是搜索引擎。

不是存储引擎。

相反，它是为多模态 AI 数据集设计的领域特定查询引擎。

其职责是将高级搜索意图转换为能够协调异构存储系统的优化执行策略。

应用程序独立于存储技术。

存储系统独立于应用语义。

AI 查询引擎通过规划和执行连接这两个领域。

---

# 阅读指南

本规范按照查询的生命周期组织。

后续章节详细介绍每个阶段。

| 章节 | 描述 |
|----------|-------------|
| Query Model | 用户意图的规范化表示 (Canonical representation of user intent) |
| Logical Plan | 存储无关的查询描述 (Storage-independent query description) |
| Query Optimizer | 基于规则的计划转换 (Rule-based plan transformation) |
| Physical Plan | 可执行的算子图 (Executable operator graph) |
| Execution Model | 运行时架构 (Runtime architecture) |
| Executors | 物理执行算子 (Physical execution operators) |
| Arrow Compute | 列式执行模型 (Columnar execution model) |
| Storage Adapter | 存储抽象 (Storage abstraction) |
| Ranking | 结果排序 (Result ordering) |
| Hydration | 结果物化 (Result materialization) |

这些章节共同定义了 AI 查询引擎的完整架构。