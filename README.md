# Auto Data Platform - Lance-first Architecture

自动驾驶多模态数据平台 - Lance-first架构实现

## 项目概述

本项目是一个面向辅助驾驶、自动驾驶和具身智能数据闭环场景的生产级数据基础设施,采用Lance-first架构设计。

### 核心特性

- **Lance AI数据湖**: 多模态样本、embedding、向量索引、全文检索统一管理
- **PostgreSQL状态管理**: 强一致状态、权限、任务、版本、审批管理
- **Kafka事件驱动**: 数据接入、特征生成、索引构建、数据闭环事件
- **Ray分布式计算**: embedding、VLM caption、模型批推理、去重、相似挖掘
- **ClickHouse分析**: 统计分析、报表、模型评测分布、数据质量趋势
- **完整数据闭环**: 从数据接入到Corner Case回流的全流程支持

## 技术架构

### 核心组件

| 层级 | 技术选型 | 职责 |
|------|---------|------|
| AI数据湖 | Lance/LanceDB | 多模态样本、embedding、向量索引、全文检索 |
| 状态数据库 | PostgreSQL | 强一致状态、权限、任务、版本、审批 |
| 事件总线 | Kafka | 数据接入、特征生成、索引构建、数据闭环 |
| AI计算 | Ray | embedding、VLM caption、模型批推理 |
| 分析引擎 | ClickHouse | 统计分析、报表、模型评测分布 |
| API服务 | FastAPI | REST API接口 |

### Lance数据模型

- `clips.lance`: 驾驶片段
- `frames.lance`: 关键帧
- `sensor_frames.lance`: 传感器帧数据
- `object_annotations.lance`: 目标标注
- `scene_events.lance`: 场景事件
- `frame_image_embeddings.lance`: 图像embedding
- `clip_video_embeddings.lance`: 视频embedding
- `trajectory_embeddings.lance`: 轨迹embedding
- `dataset_samples.lance`: 训练集样本
- `case_candidates.lance`: Case候选样本

## 项目结构

```
auto_data_platform/
├── src/
│   ├── config.py                 # 配置文件
│   ├── models/
│   │   ├── lance_schemas.py      # Lance数据模型
│   │   └── postgres_models.py    # PostgreSQL状态模型
│   ├── services/
│   │   ├── ingestion_service.py  # 数据接入服务
│   │   ├── search_service.py     # 搜索服务
│   │   ├── dataset_service.py    # 数据集构建服务
│   │   ├── feature_service.py    # 特征生成服务
│   │   ├── case_service.py       # Case管理服务
│   │   ├── ray_compute_service.py # Ray计算服务
│   │   └── kafka_event_service.py # Kafka事件服务
│   └── api/
│       └── main.py               # FastAPI接口
├── scripts/
│   ├── initialize.py             # 初始化脚本
│   ├── example_usage.py          # 使用示例
│   └── test_basic.py             # 测试脚本
├── data/
│   ├── raw/                      # 原始数据
│   ├── metadata/                 # 元数据
│   ├── lance/                    # Lance数据湖
│   └── datasets/                 # 数据集
├── main.py                       # 主入口
├── requirements.txt              # 依赖包
└── README.md                     # 说明文档
```

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 初始化平台

```bash
python main.py init
```

这将:
- 创建必要的目录结构
- 初始化Lance数据库和所有表
- 初始化PostgreSQL数据库和所有表

### 3. 启动API服务

```bash
python main.py api
```

API服务将在 `http://localhost:8000` 启动

### 4. 运行示例

```bash
python main.py example
```

这将演示完整的数据闭环流程:
- 数据接入
- 数据检索
- Embedding生成
- 数据集构建
- Case创建和回流

### 5. 运行测试

```bash
python main.py test
```

## API接口

### 数据源管理

- `POST /data-sources`: 创建数据源
- `GET /data-sources`: 列出数据源
- `POST /ingest/nuscenes-mini`: 导入nuScenes数据集

### 数据检索

- `POST /search/clips`: 搜索clips
- `POST /search/frames`: 搜索frames
- `POST /search/objects`: 搜索目标标注
- `POST /search/vector`: 向量检索
- `GET /clips/{clip_id}`: 获取clip详情
- `GET /frames/{frame_id}`: 获取frame详情

### 数据集管理

- `POST /datasets`: 创建数据集版本
- `GET /datasets`: 列出数据集版本
- `GET /datasets/{version_id}`: 获取数据集详情
- `POST /datasets/{version_id}/approve`: 批准数据集
- `GET /datasets/{version_id}/samples`: 获取数据集样本

### 特征生成

- `POST /embeddings/frame`: 生成frame embedding
- `POST /embeddings/batch`: 批量生成embedding

### Case管理

- `POST /cases`: 创建Case
- `GET /cases`: 列出Case
- `GET /cases/{case_id}`: 获取Case详情
- `POST /cases/{case_id}/mine`: 挖掘相似样本
- `POST /cases/{case_id}/add-to-dataset`: 添加到数据集

## 核心功能

### 1. 数据接入流程

```
车端/开源数据集/仿真数据
  ↓
Ingestion Service
  ↓
Manifest校验
  ↓
Raw blob写对象存储
  ↓
PostgreSQL写状态
  ↓
发布RawClipUploaded事件
  ↓
标准化为Lance格式
  ↓
发布ClipNormalized事件
```

### 2. 数据检索

支持多种检索方式:
- **结构化检索**: 按城市、天气、道路类型等条件过滤
- **向量检索**: 图搜图、视频搜视频
- **全文检索**: 文搜图(基于caption)
- **混合检索**: 结合结构化、向量、全文检索

### 3. 数据集构建

```
Search Query/Case Pool
  ↓
LanceDB检索候选样本
  ↓
质量过滤
  ↓
去重
  ↓
分布均衡
  ↓
采样
  ↓
生成dataset_samples.lance
  ↓
PostgreSQL写状态
  ↓
发布DatasetVersionCreated事件
```

### 4. Corner Case回流

```
模型评测发现FP/FN
  ↓
创建scene_event
  ↓
Case Service创建case
  ↓
基于key_frame做相似检索
  ↓
LanceDB找相似样本
  ↓
生成case_candidates.lance
  ↓
数据清洗和去重
  ↓
进入标注任务
  ↓
加入dataset_samples.lance
  ↓
训练新模型
  ↓
回归评测
  ↓
case resolved
```

## 配置

主要配置项在 `src/config.py`:

```python
# Lance数据库
LANCE_DB_URI = "data/lance"

# PostgreSQL
POSTGRES_HOST = "localhost"
POSTGRES_PORT = 5432
POSTGRES_DB = "auto_data_platform"

# Kafka
KAFKA_BOOTSTRAP_SERVERS = "localhost:9092"

# Ray
RAY_ADDRESS = "auto"

# API
API_HOST = "0.0.0.0"
API_PORT = 8000
```

可通过环境变量覆盖:

```bash
export POSTGRES_HOST="your-host"
export KAFKA_BOOTSTRAP_SERVERS="your-kafka:9092"
```

## 扩展和定制

### 添加新的数据源

在 `IngestionService` 中添加新的数据源适配器:

```python
def ingest_custom_dataset(self, dataset_path: str):
    # 实现自定义数据集的标准化逻辑
    pass
```

### 添加新的embedding模型

在 `FeatureService` 中添加新的embedding生成方法:

```python
def generate_custom_embedding(self, sample_id: str, model_name: str):
    # 实现自定义embedding生成
    pass
```

### 添加新的查询类型

在 `SearchService` 中添加新的查询方法:

```python
def custom_search(self, query: Dict):
    # 实现自定义查询逻辑
    pass
```

## 生产部署建议

### 1. 数据库配置

- PostgreSQL: 使用生产级配置,配置连接池、备份、监控
- Lance: 配置compaction策略,定期清理旧版本

### 2. 计算资源配置

- Ray: 配置GPU资源池,设置合理的任务调度策略
- Kafka: 配置分区策略,设置合理的副本数

### 3. 监控和运维

- Lance: 监控table size、fragment count、query latency
- Ray: 监控job success rate、GPU utilization
- Kafka: 监控consumer lag、event delay
- PostgreSQL: 监控transaction latency、connection count

### 4. 安全和权限

- 所有API调用记录审计日志
- 实现基于角色的权限控制
- 对敏感数据实现脱敏处理

## 技术演进路线

### 阶段1: Lance-first核心闭环(当前)

- Lance AI数据湖
- PostgreSQL状态管理
- Kafka事件驱动
- Ray计算
- Search/Dataset/Case Service
- 基础API接口

### 阶段2: 增强计算与分析

- 引入Trino联邦查询
- 引入DuckDB本地分析
- 完善ClickHouse报表
- 完善Ray pipeline
- 可选Spark backfill

### 阶段3: 规模化serving

- 可选Milvus/Vespa向量服务
- 可选OpenSearch全文检索
- 完善权限审计
- 完善多租户支持

## 许可证

MIT License

## 联系方式

如有问题或建议,请提交Issue或Pull Request。