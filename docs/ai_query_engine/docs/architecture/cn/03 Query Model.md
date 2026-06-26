# 03 查询模型

> AI 查询引擎架构规范

---

# 摘要

查询模型定义了用户搜索意图的规范表示。

每个查询前端，无论使用何种协议或语法，在进入规划阶段之前，**必须**将用户请求翻译为 SearchRequest。

SearchRequest 是 AI 查询引擎唯一理解的查询表示形式。

规划器和执行引擎均不依赖于 GraphQL、REST、SDK 特定模型或自然语言提示。

这种分离在查询前端与内部规划引擎之间建立了稳定的边界。

---

# 动机

不同的查询前端暴露不同的语法表示。

例如：

- GraphQL 通过类型化 schema 表达查询。
- REST 使用 JSON 载荷。
- Python SDK 通过构建器 API 构造查询。
- 自然语言查询由 LLM 解释。
- CLI 工具可能使用命令行标志。

尽管这些接口在语法上不同，但它们通常描述相同的搜索意图。

例如，以下请求在语义上是等价的。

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

自然语言

```
查找所有雨天驾驶场景。
```

这些请求**应当**产生完全相同的 SearchRequest。

因此，规划器基于语义而非语法进行操作。

---

# 目标

查询模型旨在实现以下目标。

## 规范表示

每个前端**必须**为语义相同的查询生成相同的 SearchRequest。

---

## 语言独立性

SearchRequest **不得**包含 GraphQL 特定的概念。

SearchRequest **不得**包含 REST 特定的概念。

SearchRequest **必须**保持独立于前端实现。

---

## 存储独立性

SearchRequest **不得**引用：

- Lance
- PostgreSQL
- 对象存储
- SQL
- 索引实现

存储决策属于物理规划的范畴。

---

## 不可变性

SearchRequest 在构造后**应当**保持不可变。

规划阶段**可以**创建转换后的副本。

---

## 可序列化

SearchRequest **必须**可序列化。

这使得以下操作成为可能：

- 日志记录
- 调试
- 测试
- 远程规划
- 分布式执行

---

# 查询生命周期

每个查询都遵循相同的转换流水线。

```text
GraphQL

↓

绑定器（Binder）

↓

搜索请求（SearchRequest）

↓

逻辑计划

↓

物理计划
```

绑定器是前端特定的。

搜索请求是前端无关的。

---

# 搜索请求

SearchRequest 表示完整的用户意图。

它不描述执行。

它不描述存储。

它仅描述用户想要什么数据。

```
