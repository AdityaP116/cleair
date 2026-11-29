from typing import Optional, List, Dict, Any
from sqlalchemy import String, DateTime, ForeignKey, Enum as SQLEnum, Text, JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship
from datetime import datetime, timezone
import enum
import uuid

from app.db.base import Base


class WorkOrderStatus(str, enum.Enum):
    OPEN = "OPEN"
    ASSIGNED = "ASSIGNED"
    IN_PROGRESS = "IN_PROGRESS"
    RESOLVED = "RESOLVED"
    CANCELLED = "CANCELLED"


class WorkOrderPriority(str, enum.Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    URGENT = "URGENT"


class InterventionType(str, enum.Enum):
    HVAC_VENTILATION_ADJUSTMENT = "HVAC_VENTILATION_ADJUSTMENT"
    WINDOW_OPENING_PURGE = "WINDOW_OPENING_PURGE"
    WINDOW_SEALING_OUTDOOR_SPIKE = "WINDOW_SEALING_OUTDOOR_SPIKE"
    AIR_PURIFIER_FILTER_REPLACEMENT = "AIR_PURIFIER_FILTER_REPLACEMENT"
    AIR_PURIFIER_SPEED_BOOST = "AIR_PURIFIER_SPEED_BOOST"
    SOURCE_EMISSION_ISOLATION = "SOURCE_EMISSION_ISOLATION"
    OCCUPANCY_REDUCTION = "OCCUPANCY_REDUCTION"
    OTHER = "OTHER"


class WorkOrder(Base):
    __tablename__ = "work_orders"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    organization_id: Mapped[str] = mapped_column(String(36), ForeignKey("organizations.id"), nullable=False)
    site_id: Mapped[str] = mapped_column(String(36), ForeignKey("sites.id"), nullable=False)
    zone_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("zones.id", ondelete="SET NULL"), nullable=True)
    alert_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("alerts.id", ondelete="SET NULL"), nullable=True)

    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    priority: Mapped[WorkOrderPriority] = mapped_column(SQLEnum(WorkOrderPriority), default=WorkOrderPriority.MEDIUM, nullable=False)
    status: Mapped[WorkOrderStatus] = mapped_column(SQLEnum(WorkOrderStatus), default=WorkOrderStatus.OPEN, nullable=False)

    assigned_to_user_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("institutional_users.id", ondelete="SET NULL"), nullable=True)
    assigned_to_name: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)

    created_by_user_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("institutional_users.id", ondelete="SET NULL"), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    due_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    in_progress_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    resolved_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    completion_notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    events: Mapped[List["WorkOrderEvent"]] = relationship("WorkOrderEvent", back_populates="work_order", cascade="all, delete-orphan")
    interventions: Mapped[List["InterventionRecord"]] = relationship("InterventionRecord", back_populates="work_order", cascade="all, delete-orphan")


class WorkOrderEvent(Base):
    __tablename__ = "work_order_events"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    work_order_id: Mapped[str] = mapped_column(String(36), ForeignKey("work_orders.id", ondelete="CASCADE"), nullable=False)
    event_type: Mapped[str] = mapped_column(String(64), nullable=False)
    from_status: Mapped[Optional[str]] = mapped_column(String(32), nullable=True)
    to_status: Mapped[Optional[str]] = mapped_column(String(32), nullable=True)
    actor_name: Mapped[str] = mapped_column(String(255), nullable=False)
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)

    work_order: Mapped["WorkOrder"] = relationship("WorkOrder", back_populates="events")


class InterventionRecord(Base):
    __tablename__ = "intervention_records"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    work_order_id: Mapped[str] = mapped_column(String(36), ForeignKey("work_orders.id", ondelete="CASCADE"), nullable=False)
    site_id: Mapped[str] = mapped_column(String(36), ForeignKey("sites.id"), nullable=False)
    zone_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("zones.id", ondelete="SET NULL"), nullable=True)

    intervention_type: Mapped[InterventionType] = mapped_column(SQLEnum(InterventionType), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    performed_by: Mapped[str] = mapped_column(String(255), nullable=False)
    started_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    completed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    metadata_json: Mapped[Optional[Dict[str, Any]]] = mapped_column(JSON, nullable=True)

    work_order: Mapped["WorkOrder"] = relationship("WorkOrder", back_populates="interventions")
