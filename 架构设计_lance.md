# Lance-first 自动驾驶多模态数据平台设计文档

## 1. 背景与目标

本平台面向辅助驾驶、自动驾驶和具身智能数据闭环场景，目标是建设一个能够支撑海量多模态数据管理、检索、清洗、标注、训练集构建和 Corner Case 回流的生产级数据基础设施。

平台需要管理的数据包括：

* 图像
* 视频
* 激光雷达点云
* Radar 数据
* CAN / IMU / GNSS
* Ego Pose
* 标注数据
* 模型推理结果
* 评测结果
* 多模态 embedding
* VLM 生成的 caption / tags
* 训练集 manifest
* Corner Case 样本池

平台核心目标：

1. 统一管理多模态 AI 样本和 embedding。
2. 支持结构化条件、时空条件、文本、向量的混合检索。
3. 支持场景挖掘和相似样本召回。
4. 支持训练集版本管理和可复现训练。
5. 支持模型失败样本和 Corner Case 回流。
6. 降低传统 Iceberg/Parquet + Milvus + ES + 自研 Manifest 架构的数据割裂问题。
7. 保留生产级系统对强一致状态、事件驱动、分析报表和对象存储的成熟能力。

---

## 2. 总体技术选型

本平台采用 Lance-first 架构，但不是 Lance-only 架构。

核心技术栈如下：

| 层级          | 技术选型                            | 职责                                      |
| ----------- | ------------------------------- | --------------------------------------- |
| 原始数据存储      | S3 / OSS / COS / Ceph           | 原始视频、点云、MCAP、ROS bag、缩略图、Lance 文件       |
| AI 数据湖      | Lance / LanceDB                 | 多模态样本、embedding、向量索引、全文检索、训练样本          |
| 状态数据库       | PostgreSQL                      | 强一致状态、权限、任务、版本、审批、Case 状态机              |
| 事件总线        | Kafka                           | 数据接入、特征生成、索引构建、数据闭环事件                   |
| AI 计算       | Ray                             | embedding、VLM caption、模型批推理、去重、相似挖掘     |
| 批处理         | Spark，可选                        | 历史回填、批量标准化、大规模 SQL ETL、旧湖仓迁移            |
| 分析引擎        | ClickHouse / Doris              | 统计分析、报表、模型评测分布、数据质量趋势                   |
| 本地分析        | DuckDB                          | 算法工程师本地探索、训练集分布检查、轻量 SQL                |
| 联邦查询        | Trino                           | 跨 Lance、PostgreSQL、Iceberg、Hive 的统一 SQL |
| 查询内核        | DataFusion，可选                   | 自研 Search/Dataset Service 内部结构化查询执行     |
| 训练读取        | PyTorch / TensorFlow + Lance 集成 | 训练任务直接读取 Lance dataset                  |
| 表目录         | Lance Namespace / Catalog，可选    | Lance 表发现、命名空间、跨引擎访问                    |
| 高并发 serving | Milvus / Vespa / OpenSearch，可选  | 超大规模向量服务、复杂全文检索、热索引 serving             |

---

## 3. 架构总览

```text
数据源层
  车端采集 / 仿真 / nuScenes / Waymo / Argoverse / 标注平台 / 模型输出
        ↓
数据接入层
  Ingestion Service / Source Adapter / Manifest Validator
        ↓
原始对象存储层
  S3 / OSS / Ceph
  raw video / lidar / MCAP / thumbnails / previews
        ↓
Lance AI 数据湖层
  clips.lance
  frames.lance
  sensor_frames.lance
  object_annotations.lance
  scene_events.lance
  embeddings.lance
  dataset_samples.lance
  case_candidates.lance
        ↓
数据服务层
  Search Service
  Dataset Service
  Feature Service
  Label Service
  Case Service
  Metadata Service
        ↓
计算与分析层
  Ray / Spark / DuckDB / Trino / ClickHouse
        ↓
业务应用层
  场景检索
  相似检索
  数据集构建
  标注任务
  模型评测
  Corner Case 回流
  训练平台
```

---

## 4. Lance 在平台中的定位

Lance 是平台的 AI 数据湖核心，主要承担以下职责：

1. 多模态样本存储。
2. Frame / Object / Event 级数据管理。
3. Image / Video / Trajectory / Text embedding 管理。
4. 向量索引。
5. 全文检索。
6. Hybrid Search。
7. 训练样本 manifest。
8. 训练数据随机读取。
9. 样本级质量分、标签、caption、tags 管理。
10. Case 相似样本池管理。

Lance 不承担以下职责：

1. 上传 session 状态。
2. 任务状态机。
3. 权限审批。
4. 审计日志。
5. 高并发业务状态读写。
6. 大规模 OLAP 报表。
7. 原始长视频和原始 MCAP 文件管理。
8. 事件总线。
9. 业务权限控制。

---

## 5. 存储分层设计

对象存储目录设计：

```text
s3://ad-data-lake/
  raw/
    vehicle/
    simulation/
    public_dataset/
    labels/
    model_outputs/

  preview/
    thumbnails/
    low_res_video/

  lance/
    canonical/
      clips.lance
      frames.lance
      sensor_frames.lance
      object_annotations.lance
      scene_events.lance

    features/
      frame_image_embeddings.lance
      clip_video_embeddings.lance
      object_crop_embeddings.lance
      trajectory_embeddings.lance
      scene_text_embeddings.lance

    datasets/
      perception_train_2026_06_v001.lance
      prediction_train_2026_06_v001.lance
      corner_case_pool_v003.lance

    cases/
      case_candidates.lance
      case_similarity_edges.lance

  exports/
    training_exports/
    evaluation_exports/
```

数据分层：

| 层级             | 存储                 | 内容                                        |
| -------------- | ------------------ | ----------------------------------------- |
| Raw Zone       | Object Storage     | 原始视频、点云、MCAP、ROS bag、上传包                  |
| Canonical Zone | Lance              | clip、frame、sensor_frame、annotation、event  |
| Feature Zone   | Lance              | embedding、caption、quality score、tags      |
| Dataset Zone   | Lance              | 训练集样本、split、label_version、feature_version |
| Case Zone      | Lance + PostgreSQL | Case 候选样本、相似样本、Case 状态                    |
| Analytics Zone | ClickHouse         | 报表、统计、趋势、质量指标                             |
| State Zone     | PostgreSQL         | 状态、版本、权限、审批、任务                            |

---

## 6. 核心数据模型

### 6.1 clips.lance

粒度：驾驶片段。

```text
clip_id
source_id
trip_id
vehicle_id
start_ts
end_ts
duration_ms
city
road_type
weather
time_of_day
trigger_type
event_types
tags
raw_uri
preview_uri
thumbnail_uri
covered_h3_cells
covered_road_ids
covered_lane_ids
covered_intersection_ids
quality_score
scene_value_score
uniqueness_score
metadata
created_at
```

用途：

* 场景检索
* Clip 级相似检索
* 数据集候选池
* Case 关联
* 数据质量筛选

---

### 6.2 frames.lance

粒度：关键帧。

```text
frame_id
clip_id
source_id
timestamp_ns
frame_index
ego_pose
  x
  y
  z
  qw
  qx
  qy
  qz
  lat
  lon
  h3_cell
has_camera
has_lidar
has_radar
has_can
sensor_uris
object_count
event_count
tags
quality_score
```

用途：

* Frame 级检索
* 训练样本读取
* 时空索引
* 样本质量筛选
* 多模态数据 hydrate

---

### 6.3 sensor_frames.lance

粒度：每个 frame 的每路传感器数据。

```text
sensor_frame_id
frame_id
clip_id
sensor_name
modality
timestamp_ns
storage_uri
file_format
file_size_bytes
checksum
width
height
encoding
calibration_id
quality_score
```

用途：

* 获取具体传感器文件
* 训练数据读取
* 图像/点云质量检查
* 多模态对齐

---

### 6.4 object_annotations.lance

粒度：一个 frame 中的一个目标。

```text
annotation_id
frame_id
clip_id
instance_id
label_version
taxonomy_version
category_name
canonical_category
box3d_center
box3d_size
box3d_quat
box2d
coord_system
visibility_level
occlusion_level
distance_to_ego
bearing_to_ego
relative_position
attributes
quality_score
prev_annotation_id
next_annotation_id
```

用途：

* 按目标类别检索场景
* 构建训练标签
* 评测 FN / FP
* 目标级相似检索
* Object Track 构建

---

### 6.5 scene_events.lance

粒度：事件。

```text
event_id
clip_id
key_frame_id
event_type
event_subtype
start_ts_ns
end_ts_ns
event_ts_ns
severity
confidence
trigger_source
trigger_version
related_object_ids
related_track_ids
related_eval_ids
status
metadata
```

事件类型包括：

```text
manual_takeover
hard_brake
aeb_trigger
cut_in
low_confidence
object_lost
perception_false_negative
perception_false_positive
planning_discomfort
low_visibility
near_pedestrian
near_cyclist
```

用途：

* 事件检索
* Case 创建
* 难例回流
* 训练集扩展

---

### 6.6 frame_image_embeddings.lance

粒度：一帧图像或 sensor frame 的 embedding。

```text
embedding_id
target_type
target_id
frame_id
clip_id
sensor_name
timestamp_ns
image_uri
thumbnail_uri
city
weather
time_of_day
road_type
tags
model_name
model_version
vector
caption
objects_summary
quality_score
scene_value_score
```

索引：

```text
vector: ANN index
caption: FTS index
city/weather/time_of_day/tags: scalar index
```

用途：

* 图搜图
* 文搜图
* Hybrid Search
* Case 相似检索
* 数据去重
* 样本聚类

---

### 6.7 clip_video_embeddings.lance

粒度：一个 clip 的视频级 embedding。

```text
embedding_id
clip_id
start_ts_ns
end_ts_ns
video_preview_uri
key_frame_uris
model_name
model_version
vector
scene_caption
tags
quality_score
scene_value_score
```

用途：

* 视频搜视频
* 相似驾驶场景检索
* Clip 聚类
* Corner Case 扩展

---

### 6.8 trajectory_embeddings.lance

粒度：ego trajectory 或 object track。

```text
trajectory_id
target_type
target_id
clip_id
category
start_ts_ns
end_ts_ns
trajectory_points_uri
trajectory_summary
behavior_tags
vector
```

用途：

* Cut-in 相似轨迹
* 行人横穿行为检索
* 急刹前行为模式挖掘
* 预测/规划训练数据构建

---

### 6.9 dataset_samples.lance

粒度：训练集中的一个样本。

```text
dataset_version_id
dataset_name
task_type
split
sample_id
clip_id
frame_id
sensor_uris
label_uri
label_version
feature_versions
embedding_ids
case_ids
tags
quality_score
sampling_weight
created_at
```

用途：

* 训练集版本管理
* 可复现训练
* 训练数据随机读取
* 训练样本分布检查
* 数据回流闭环

---

## 7. PostgreSQL 状态模型

PostgreSQL 不存放大规模样本明细，只存强一致业务状态。

核心表：

```text
data_sources
ingest_tasks
upload_sessions
label_versions
dataset_versions
case_records
workflow_tasks
permission_policies
audit_logs
outbox_events
```

### dataset_versions

```text
dataset_version_id
dataset_name
task_type
version
lance_uri
lance_table_version
label_version
feature_versions
status
approval_status
created_by
created_at
released_at
deprecated_at
```

状态：

```text
building
validating
released
deprecated
failed
```

### case_records

```text
case_id
case_type
case_subtype
severity
priority
status
owner_team
source_clip_id
key_frame_id
related_event_ids
related_dataset_versions
root_cause
first_seen_at
resolved_at
```

状态流转：

```text
new
triaged
data_mined
labeled
added_to_dataset
trained
evaluated
resolved
```

---

## 8. Kafka 事件设计

Kafka 用于异步解耦数据接入、标准化、特征生成、索引构建和回流。

核心 Topic：

```text
ad.raw_clip_uploaded
ad.clip_normalized
ad.quality_checked
ad.embedding_requested
ad.embedding_generated
ad.caption_generated
ad.index_build_requested
ad.index_built
ad.case_created
ad.dataset_version_created
ad.dataset_version_released
ad.model_evaluation_completed
```

事件示例：

```json
{
  "event_id": "evt_001",
  "event_type": "ClipNormalized",
  "clip_id": "clip_001",
  "source_id": "vehicle_001",
  "lance_table": "frames.lance",
  "lance_version": 23,
  "created_at": "2026-06-24T10:00:00Z"
}
```

---

## 9. 计算层设计

### 9.1 Ray：主力 AI Pipeline

Ray 负责 AI/ML 类型的计算任务。

主要任务：

```text
image embedding
video embedding
object crop embedding
trajectory embedding
VLM caption
quality score
model batch inference
dedup
clustering
case similarity mining
active learning sampling
```

典型流程：

```text
frames.lance
  ↓
Ray workers
  ↓
读取 image_uri / pointcloud_uri
  ↓
模型推理
  ↓
生成 vector / caption / quality_score
  ↓
写入 embeddings.lance
  ↓
发布 embedding_generated 事件
```

Ray 适合的原因：

```text
Python 友好
GPU 调度友好
适合模型推理
适合动态任务图
适合 AI pipeline
和训练/推理生态接近
```

---

### 9.2 Spark：可选的大规模批处理引擎

Spark 不作为第一阶段必需组件，但在以下场景引入：

```text
PB 级历史数据回填
大量 Hive/Iceberg/Parquet 历史表
复杂 SQL ETL
大规模 join / group by
批量 schema migration
旧湖仓迁移到 Lance
大规模 map association 回填
```

典型流程：

```text
old Iceberg / Parquet / raw metadata
  ↓
Spark batch job
  ↓
标准化
  ↓
写入 clips.lance / frames.lance / objects.lance
```

Ray 和 Spark 分工：

| 任务           | Ray | Spark |
| ------------ | --- | ----- |
| Embedding 生成 | 主力  | 可选    |
| VLM Caption  | 主力  | 不推荐   |
| 模型批推理        | 主力  | 一般    |
| 样本去重/聚类      | 主力  | 可选    |
| 大规模 SQL ETL  | 可做  | 主力    |
| 历史回填         | 可做  | 主力    |
| 多表 Join/聚合   | 一般  | 主力    |
| 旧湖仓迁移        | 一般  | 主力    |

平台初期可以 Ray-only；当历史数据规模、SQL ETL 和湖仓迁移复杂度上升后，再引入 Spark。

---

## 10. 查询与检索设计

### 10.1 Search Service 职责

Search Service 是统一查询入口，不允许前端直接访问 LanceDB、PostgreSQL 或对象存储。

职责：

```text
解析用户 Query DSL
权限校验
结构化过滤
时空过滤
全文检索
向量检索
Hybrid Search
结果 rerank
样本 hydrate
返回 signed URL
审计记录
```

---

### 10.2 查询链路

```text
User Query
  ↓
Search Service
  ↓
Query Planner
  ↓
Permission Filter from PostgreSQL
  ↓
LanceDB metadata filter / FTS / vector search
  ↓
Result Hydration
  ↓
Rerank
  ↓
Return clips / frames / objects / cases
```

---

### 10.3 结构化检索

示例：

```text
查夜晚、雨天、前方 30 米内有 pedestrian 的 frame
```

查询路径：

```text
object_annotations.lance
  filter canonical_category = pedestrian
  filter distance_to_ego <= 30
  ↓
join/hydrate frames.lance
  filter weather = rainy
  filter time_of_day = night
```

---

### 10.4 文搜图

示例：

```text
"pedestrian crossing at night"
```

查询路径：

```text
text encoder
  ↓
query vector
  ↓
frame_image_embeddings.lance
  FTS on caption
  vector search
  metadata filter
  hybrid rerank
```

---

### 10.5 图搜图

```text
query image
  ↓
image encoder
  ↓
query vector
  ↓
frame_image_embeddings.lance vector search
  ↓
filter city/weather/tags/model_version
  ↓
return frame_id / clip_id / image_uri / caption
```

---

### 10.6 Case 相似检索

```text
case_id
  ↓
找到 key_frame / key_clip
  ↓
取 embedding
  ↓
vector search
  ↓
过滤同类 ODD / 城市 / 天气 / 类别
  ↓
clip 去重
  ↓
返回相似样本
```

---

## 11. DuckDB / Trino / DataFusion 的使用位置

### 11.1 DuckDB

定位：

```text
本地分析
Notebook 探索
训练集分布检查
轻量数据质检
```

典型用途：

```text
算法工程师本地查询 dataset_samples.lance
检查 label_version 类别分布
抽样查看 case candidates
CI 中做轻量数据校验
```

不用于：

```text
在线 Search Service
高并发服务
生产报表
权限复杂场景
```

---

### 11.2 Trino

定位：

```text
跨数据源联邦 SQL 查询入口
```

适合：

```text
Lance + PostgreSQL 联查
Lance + Iceberg/Hive 联查
数据分析师统一 SQL
跨团队数据探索
```

典型场景：

```sql
SELECT
  d.dataset_name,
  s.split,
  COUNT(*) AS sample_count
FROM lance.dataset_samples s
JOIN postgres.dataset_versions d
  ON s.dataset_version_id = d.dataset_version_id
WHERE d.status = 'released'
GROUP BY d.dataset_name, s.split;
```

不用于：

```text
向量检索主链路
训练数据随机读取
高 QPS 在线服务
```

---

### 11.3 DataFusion

定位：

```text
自研 Search Service / Dataset Service 内部的可选查询执行内核
```

适合：

```text
自定义 Query DSL
结构化 filter
projection
aggregation
predicate pushdown
自研轻量查询服务
```

是否必须：

```text
第一版不必须。
如果 LanceDB 查询能力已满足，可以先不引入。
当 Query Planner 复杂度上升时，再考虑引入。
```

---

## 12. 训练数据读取设计

训练集不再导出为大量 JSON manifest，而是直接存为 Lance table。

训练读取链路：

```text
dataset_samples.lance
  ↓
PyTorch LanceDataset / TensorFlow tf.data
  ↓
Training Job
```

优势：

```text
训练集版本可追溯
样本和 label/feature/embedding 共存
支持随机读取
减少自研 DataLoader
减少 S3 URI + JSON label 拼装逻辑
```

训练任务绑定：

```text
dataset_version_id
lance_uri
lance_table_version
label_version
feature_versions
model_config
```

这样可以保证训练可复现。

---

## 13. 数据集构建流程

```text
Search Query / Case Pool
  ↓
LanceDB 检索候选样本
  ↓
质量过滤
  ↓
去重
  ↓
分布均衡
  ↓
采样
  ↓
生成 dataset_samples.lance
  ↓
PostgreSQL 写 dataset_version 状态
  ↓
发布 DatasetVersionCreated 事件
  ↓
验证通过后标记 released
```

Dataset Service 需要记录：

```text
source_query
sampling_policy
dedup_policy
split_policy
label_version
feature_versions
lance_table_version
statistics_uri
created_by
created_at
```

---

## 14. Corner Case 回流流程

```text
模型评测发现 FP/FN/规划异常
  ↓
写 evaluation result
  ↓
创建 scene_event
  ↓
Case Service 创建 case
  ↓
基于 key_frame / key_clip 做相似检索
  ↓
LanceDB 找相似样本
  ↓
生成 case_candidates.lance
  ↓
数据清洗和去重
  ↓
进入标注任务
  ↓
发布 label_version
  ↓
加入 dataset_samples.lance
  ↓
训练新模型
  ↓
回归评测
  ↓
case resolved
```

---

## 15. 时空索引与地图关联

时空信息存放在：

```text
frames.lance.ego_pose
clips.lance.covered_h3_cells
clips.lance.covered_road_ids
clips.lance.covered_lane_ids
clips.lance.covered_intersection_ids
```

地图关联表可以设计为：

```text
frame_map_associations.lance
object_map_associations.lance
clip_map_associations.lance
```

字段包括：

```text
map_version
lane_id
road_id
intersection_id
crosswalk_id
stop_line_id
traffic_light_id
distance_to_crosswalk
distance_to_stop_line
distance_to_intersection
speed_limit
lane_turn_type
map_match_confidence
```

用途：

```text
查某个路口接管事件
查人行横道附近行人漏检
查高速匝道 cut-in
查停止线附近急刹
查无保护左转失败 case
```

---

## 16. 数据接入流程

```text
车端 / 开源数据集 / 仿真数据
  ↓
Ingestion Service
  ↓
Manifest 校验
  ↓
Raw blob 写对象存储
  ↓
PostgreSQL 写 ingest task 状态
  ↓
发布 RawClipUploaded
  ↓
Source Adapter 标准化
  ↓
写 clips.lance / frames.lance / sensor_frames.lance
  ↓
写 object_annotations.lance / scene_events.lance
  ↓
发布 ClipNormalized
  ↓
Ray 生成 embedding / caption / quality
  ↓
写 embeddings.lance
  ↓
构建索引
```

---

## 17. 一致性设计

平台包含 PostgreSQL、Lance、Kafka、ClickHouse、对象存储等多个系统，因此不做跨系统分布式事务。

采用 Outbox + Eventual Consistency：

```text
业务状态写 PostgreSQL
  ↓
同事务写 outbox_events
  ↓
Outbox Publisher 发布 Kafka
  ↓
下游 Ray / Index Builder / ClickHouse Sink 消费
  ↓
任务完成后回写状态
```

例如 embedding 生成：

```text
ClipNormalized
  ↓
Ray Feature Job
  ↓
写 embeddings.lance
  ↓
构建 vector index
  ↓
PostgreSQL 标记 feature_status = completed
```

---

## 18. 权限与安全

权限不依赖 Lance 文件级权限，而是在服务层控制。

机制：

```text
Search Service 做权限过滤
Dataset Service 做版本审批
Object Storage 返回短期 signed URL
PostgreSQL 存 ACL 和审计日志
所有查询写 audit_logs
敏感字段脱敏
人脸/车牌脱敏
敏感区域过滤
```

权限维度：

```text
team
project
dataset
city
vehicle_group
label_version
case_type
data_sensitivity_level
```

---

## 19. 监控与运维

核心监控指标：

### Lance

```text
table size
fragment count
version count
index build status
compaction status
query latency
vector search latency
FTS latency
metadata filter latency
```

### Ray

```text
job success rate
GPU utilization
task retry count
embedding throughput
caption throughput
failed samples
```

### Kafka

```text
consumer lag
event delay
failed events
dead letter queue size
```

### PostgreSQL

```text
transaction latency
outbox backlog
workflow state delay
connection count
```

### ClickHouse

```text
query latency
insert throughput
merge backlog
storage usage
```

---

## 20. 小文件与 Compaction 策略

Lance 不适合每条车端消息实时写入，应采用 micro-batch 写入。

策略：

```text
车端上传 raw blob
云端按 clip/frame 聚合
批量写 Lance
异步 compact
冷热分表
按 model_version / date / source 分批索引
```

Compaction 触发条件：

```text
fragment 数过多
小文件比例过高
查询延迟上升
数据版本过多
写入批次过碎
```

---

## 21. 是否引入 Spark 的决策

第一阶段可以 Ray-only。

引入 Spark 的条件：

```text
已有大量 Hive/Iceberg/Parquet 历史数据
PB 级历史回填
复杂 SQL ETL 较多
大规模 join/group by 很多
数据工程团队已有 Spark 经验
企业已有 Spark 调度和治理体系
```

推荐阶段：

```text
阶段 1：
  Lance + Ray + PostgreSQL + Kafka + ClickHouse

阶段 2：
  如果历史数据和 SQL ETL 增多，引入 Spark

阶段 3：
  如果向量 QPS 或规模过高，引入 Milvus/Vespa 作为 serving index
```

---

## 22. 是否引入 Milvus / ES

默认不引入，优先 LanceDB。

引入 Milvus / Vespa 的条件：

```text
十亿级以上向量
高 QPS 在线服务
严格 p99 延迟
多租户向量检索
复杂召回策略
```

引入 OpenSearch 的条件：

```text
复杂全文检索
复杂业务搜索语法
高并发搜索
大量已有 ES 运维体系
复杂权限过滤和聚合
```

定位：

```text
Lance 是 AI data source of truth
Milvus / Vespa / OpenSearch 是 serving index
```

---

## 23. 生产演进路线

### 阶段 1：Lance-first 核心闭环

```text
对象存储
PostgreSQL
Kafka
LanceDB
Ray
ClickHouse
Search Service
Dataset Service
Case Service
```

目标：

```text
完成 clip/frame/object/event 建模
完成 embedding 生成
完成图搜图/文搜图
完成 dataset_samples.lance
完成基础 Case 回流
```

---

### 阶段 2：增强计算与分析

```text
引入 Trino
引入 DuckDB 工作流
完善 ClickHouse 报表
完善 Ray pipeline
可选 Spark backfill
```

目标：

```text
跨源 SQL
训练集分布分析
大规模回填
质量评分体系
数据集构建自动化
```

---

### 阶段 3：规模化 serving

```text
可选 Milvus / Vespa
可选 OpenSearch
可选 Lance Catalog
完善权限审计
完善多租户
```

目标：

```text
支撑十亿级向量
提升在线检索 QPS
支持复杂权限
支持多团队数据治理
```

---

## 24. 架构总结

本平台采用 Lance-first 设计，将多模态样本、embedding、caption、tags、quality score 和训练样本 manifest 统一到 Lance AI 数据湖中，减少传统 Iceberg/Parquet、Milvus、ES、自研 Manifest 之间的数据割裂。

最终分工如下：

```text
Lance / LanceDB：
  多模态样本
  embedding
  向量检索
  全文检索
  Hybrid Search
  dataset manifest
  训练随机读取

Object Storage：
  原始视频
  点云
  MCAP
  ROS bag
  preview
  Lance 文件

PostgreSQL：
  状态
  权限
  任务
  审批
  dataset release
  case workflow
  audit

Kafka：
  事件驱动
  异步解耦
  特征生产
  数据闭环

Ray：
  AI pipeline
  embedding
  caption
  model inference
  case mining

Spark：
  可选
  大规模 SQL ETL
  历史回填
  湖仓迁移

DuckDB：
  本地探索
  训练集分布检查

Trino：
  跨源 SQL
  联邦查询

DataFusion：
  可选
  自研查询服务内核

ClickHouse：
  OLAP 报表
  统计分析
  模型评测分布
```

一句话总结：

Lance 负责 AI 数据湖和多模态检索，Ray 负责 AI 特征生产，PostgreSQL 负责强一致业务状态，Kafka 负责事件驱动，ClickHouse 负责分析报表，对象存储负责原始大文件；Spark、Trino、DuckDB、DataFusion 根据规模和使用场景按需引入。
