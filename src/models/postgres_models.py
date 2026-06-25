"""
PostgreSQL State Models
"""
from sqlalchemy import create_engine, Column, String, Integer, Float, Boolean, DateTime, JSON, Enum, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from datetime import datetime
import enum

Base = declarative_base()


class DatasetStatus(enum.Enum):
    BUILDING = "building"
    VALIDATING = "validating"
    RELEASED = "released"
    DEPRECATED = "deprecated"
    FAILED = "failed"


class ApprovalStatus(enum.Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"


class CaseStatus(enum.Enum):
    NEW = "new"
    TRIAGED = "triaged"
    DATA_MINED = "data_mined"
    LABELED = "labeled"
    ADDED_TO_DATASET = "added_to_dataset"
    TRAINED = "trained"
    EVALUATED = "evaluated"
    RESOLVED = "resolved"


class DataSource(Base):
    """Data source table"""
    __tablename__ = "data_sources"
    
    source_id = Column(String, primary_key=True)
    source_type = Column(String, nullable=False)  # vehicle, simulation, public_dataset
    source_name = Column(String, nullable=False)
    source_uri = Column(String, nullable=False)
    description = Column(String)
    config = Column(JSON)
    status = Column(String, default="active")
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class IngestTask(Base):
    """Ingest task table"""
    __tablename__ = "ingest_tasks"
    
    task_id = Column(String, primary_key=True)
    source_id = Column(String, ForeignKey("data_sources.source_id"))
    clip_id = Column(String)
    task_type = Column(String, nullable=False)
    status = Column(String, default="pending")  # pending, running, completed, failed
    progress = Column(Float, default=0.0)
    error_message = Column(String)
    started_at = Column(DateTime)
    completed_at = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    source = relationship("DataSource", backref="ingest_tasks")


class UploadSession(Base):
    """Upload session table"""
    __tablename__ = "upload_sessions"
    
    session_id = Column(String, primary_key=True)
    source_id = Column(String, ForeignKey("data_sources.source_id"))
    user_id = Column(String)
    upload_type = Column(String)
    total_files = Column(Integer, default=0)
    uploaded_files = Column(Integer, default=0)
    total_size_bytes = Column(Integer, default=0)
    status = Column(String, default="uploading")
    started_at = Column(DateTime, default=datetime.utcnow)
    completed_at = Column(DateTime)
    
    source = relationship("DataSource", backref="upload_sessions")


class LabelVersion(Base):
    """Label version table"""
    __tablename__ = "label_versions"
    
    version_id = Column(String, primary_key=True)
    version_name = Column(String, nullable=False)
    taxonomy_version = Column(String)
    label_type = Column(String)  # object, scene, trajectory
    source_dataset = Column(String)
    label_count = Column(Integer, default=0)
    quality_score = Column(Float, default=0.0)
    status = Column(String, default="draft")
    created_by = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)
    released_at = Column(DateTime)


class DatasetVersion(Base):
    """Dataset version table"""
    __tablename__ = "dataset_versions"
    
    version_id = Column(String, primary_key=True)
    dataset_name = Column(String, nullable=False)
    task_type = Column(String)  # perception, prediction, planning
    version = Column(String, nullable=False)
    lance_uri = Column(String)
    lance_table_version = Column(Integer)
    label_version = Column(String, ForeignKey("label_versions.version_id"))
    feature_versions = Column(JSON)
    status = Column(Enum(DatasetStatus), default=DatasetStatus.BUILDING)
    approval_status = Column(Enum(ApprovalStatus), default=ApprovalStatus.PENDING)
    sample_count = Column(Integer, default=0)
    created_by = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)
    released_at = Column(DateTime)
    deprecated_at = Column(DateTime)
    
    label = relationship("LabelVersion", backref="dataset_versions")


class CaseRecord(Base):
    """Case record table"""
    __tablename__ = "case_records"
    
    case_id = Column(String, primary_key=True)
    case_type = Column(String, nullable=False)  # perception_failure, planning_failure, etc.
    case_subtype = Column(String)
    severity = Column(String)  # critical, high, medium, low
    priority = Column(Integer, default=0)
    status = Column(Enum(CaseStatus), default=CaseStatus.NEW)
    owner_team = Column(String)
    source_clip_id = Column(String)
    key_frame_id = Column(String)
    related_event_ids = Column(JSON)
    related_dataset_versions = Column(JSON)
    root_cause = Column(String)
    resolution_notes = Column(String)
    first_seen_at = Column(DateTime, default=datetime.utcnow)
    resolved_at = Column(DateTime)


class WorkflowTask(Base):
    """Workflow task table"""
    __tablename__ = "workflow_tasks"
    
    task_id = Column(String, primary_key=True)
    workflow_type = Column(String, nullable=False)
    workflow_name = Column(String)
    status = Column(String, default="pending")
    input_params = Column(JSON)
    output_result = Column(JSON)
    parent_task_id = Column(String, ForeignKey("workflow_tasks.task_id"))
    created_by = Column(String)
    started_at = Column(DateTime)
    completed_at = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    parent = relationship("WorkflowTask", remote_side=[task_id], backref="children")


class PermissionPolicy(Base):
    """Permission policy table"""
    __tablename__ = "permission_policies"
    
    policy_id = Column(String, primary_key=True)
    policy_name = Column(String, nullable=False)
    resource_type = Column(String)  # dataset, clip, case, etc.
    resource_id = Column(String)
    action = Column(String)  # read, write, delete, approve
    team = Column(String)
    user_id = Column(String)
    conditions = Column(JSON)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class AuditLog(Base):
    """Audit log table"""
    __tablename__ = "audit_logs"
    
    log_id = Column(String, primary_key=True)
    user_id = Column(String)
    action = Column(String, nullable=False)
    resource_type = Column(String)
    resource_id = Column(String)
    details = Column(JSON)
    ip_address = Column(String)
    timestamp = Column(DateTime, default=datetime.utcnow)


class OutboxEvent(Base):
    """Outbox event table for event sourcing"""
    __tablename__ = "outbox_events"
    
    event_id = Column(String, primary_key=True)
    event_type = Column(String, nullable=False)
    aggregate_type = Column(String)
    aggregate_id = Column(String)
    payload = Column(JSON)
    status = Column(String, default="pending")  # pending, published, failed
    published_at = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)


def init_database(db_uri: str):
    """Initialize PostgreSQL database"""
    engine = create_engine(db_uri)
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)
    return engine, Session()


def get_session(db_uri: str):
    """Get database session"""
    engine = create_engine(db_uri)
    Session = sessionmaker(bind=engine)
    return Session()