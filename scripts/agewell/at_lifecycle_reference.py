"""Non-production reference state machine for assistive-technology service cases.

This contract coordinates lifecycle references, not medical suitability, product
certification, identity, consent, procurement, or real-world device safety.
Production events must be authorized and backed by authoritative source records.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from enum import Enum
from typing import Optional, Tuple


class Stage(str, Enum):
    NEED_IDENTIFIED = "need_identified"
    ASSESSED = "assessed"
    OPTIONS_REVIEWED = "options_reviewed"
    ALLOCATED = "allocated"
    DELIVERED = "delivered"
    FITTED = "fitted"
    TRAINED = "trained"
    IN_USE = "in_use"
    MAINTENANCE_DUE = "maintenance_due"
    UNDER_REPAIR = "under_repair"
    REASSESSMENT_DUE = "reassessment_due"
    RETURNED = "returned"
    REFURBISHING = "refurbishing"
    READY_FOR_REUSE = "ready_for_reuse"
    RECALLED = "recalled"
    OUT_OF_SERVICE = "out_of_service"
    RETIRED = "retired"


class EventType(str, Enum):
    NEED_IDENTIFIED = "need_identified"
    ASSESSMENT_COMPLETED = "assessment_completed"
    ASSESSMENT_NOT_REQUIRED = "assessment_not_required"
    OPTIONS_REVIEWED = "options_reviewed"
    PRODUCT_ALLOCATED = "product_allocated"
    DELIVERY_CONFIRMED = "delivery_confirmed"
    FITTING_COMPLETED = "fitting_completed"
    FITTING_NOT_REQUIRED = "fitting_not_required"
    TRAINING_COMPLETED = "training_completed"
    TRAINING_NOT_REQUIRED = "training_not_required"
    USE_STARTED = "use_started"
    MAINTENANCE_DUE = "maintenance_due"
    REPAIR_STARTED = "repair_started"
    REPAIR_COMPLETED = "repair_completed"
    REASSESSMENT_COMPLETED = "reassessment_completed"
    LOAN_RETURNED = "loan_returned"
    REFURBISHMENT_STARTED = "refurbishment_started"
    REFURBISHMENT_COMPLETED = "refurbishment_completed"
    RECALL_ISSUED = "recall_issued"
    OUT_OF_SERVICE = "out_of_service"
    RETIRED = "retired"


@dataclass(frozen=True)
class LifecycleEvent:
    event_id: str
    event_type: EventType
    sequence: int
    occurred_at: datetime
    actor_ref: str
    authority_ref: str
    evidence_ref: str
    reason_ref: Optional[str] = None
    product_ref: Optional[str] = None
    continuity_ref: Optional[str] = None


@dataclass(frozen=True)
class LifecycleProjection:
    case_ref: str
    stage: Optional[Stage] = None
    sequence: int = 0
    last_occurred_at: Optional[datetime] = None
    event_ids: Tuple[str, ...] = ()
    product_ref: Optional[str] = None


_TRANSITIONS = {
    EventType.NEED_IDENTIFIED: {None: Stage.NEED_IDENTIFIED},
    EventType.ASSESSMENT_COMPLETED: {Stage.NEED_IDENTIFIED: Stage.ASSESSED},
    EventType.ASSESSMENT_NOT_REQUIRED: {Stage.NEED_IDENTIFIED: Stage.ASSESSED},
    EventType.OPTIONS_REVIEWED: {Stage.ASSESSED: Stage.OPTIONS_REVIEWED},
    EventType.PRODUCT_ALLOCATED: {
        Stage.OPTIONS_REVIEWED: Stage.ALLOCATED,
        Stage.READY_FOR_REUSE: Stage.ALLOCATED,
    },
    EventType.DELIVERY_CONFIRMED: {Stage.ALLOCATED: Stage.DELIVERED},
    EventType.FITTING_COMPLETED: {Stage.DELIVERED: Stage.FITTED},
    EventType.FITTING_NOT_REQUIRED: {Stage.DELIVERED: Stage.FITTED},
    EventType.TRAINING_COMPLETED: {Stage.FITTED: Stage.TRAINED},
    EventType.TRAINING_NOT_REQUIRED: {Stage.FITTED: Stage.TRAINED},
    EventType.USE_STARTED: {Stage.TRAINED: Stage.IN_USE},
    EventType.MAINTENANCE_DUE: {Stage.IN_USE: Stage.MAINTENANCE_DUE},
    EventType.REPAIR_STARTED: {Stage.MAINTENANCE_DUE: Stage.UNDER_REPAIR},
    EventType.REPAIR_COMPLETED: {Stage.UNDER_REPAIR: Stage.REASSESSMENT_DUE},
    EventType.REASSESSMENT_COMPLETED: {Stage.REASSESSMENT_DUE: Stage.FITTED},
    EventType.LOAN_RETURNED: {
        Stage.ALLOCATED: Stage.RETURNED,
        Stage.DELIVERED: Stage.RETURNED,
        Stage.FITTED: Stage.RETURNED,
        Stage.TRAINED: Stage.RETURNED,
        Stage.IN_USE: Stage.RETURNED,
        Stage.MAINTENANCE_DUE: Stage.RETURNED,
        Stage.UNDER_REPAIR: Stage.RETURNED,
        Stage.REASSESSMENT_DUE: Stage.RETURNED,
    },
    EventType.REFURBISHMENT_STARTED: {Stage.RETURNED: Stage.REFURBISHING},
    EventType.REFURBISHMENT_COMPLETED: {Stage.REFURBISHING: Stage.READY_FOR_REUSE},
}


def _aware(value: object) -> bool:
    return (
        isinstance(value, datetime)
        and value.tzinfo is not None
        and value.utcoffset() is not None
    )


def apply_event(
    projection: LifecycleProjection,
    event: LifecycleEvent,
) -> LifecycleProjection:
    """Apply one event if sequence, provenance and lifecycle preconditions hold.

    This pure transition check does not verify the authority/evidence references.
    A production coordinator must resolve and validate them against trusted sources.
    """
    if not isinstance(projection.case_ref, str) or not projection.case_ref.strip():
        raise ValueError("case_ref_missing")
    if not isinstance(event.event_id, str) or not event.event_id.strip():
        raise ValueError("event_id_missing")
    if event.event_id in projection.event_ids:
        raise ValueError("duplicate_event_id")
    if type(event.sequence) is not int or event.sequence != projection.sequence + 1:
        raise ValueError("sequence_mismatch")
    if not _aware(event.occurred_at):
        raise ValueError("event_time_invalid")
    if projection.last_occurred_at is not None:
        if not _aware(projection.last_occurred_at):
            raise ValueError("projection_time_invalid")
        if event.occurred_at < projection.last_occurred_at:
            raise ValueError("event_time_regression")

    for name, value in (
        ("actor_ref_missing", event.actor_ref),
        ("authority_ref_missing", event.authority_ref),
        ("evidence_ref_missing", event.evidence_ref),
    ):
        if not isinstance(value, str) or not value.strip():
            raise ValueError(name)

    if event.event_type in (
        EventType.ASSESSMENT_NOT_REQUIRED,
        EventType.FITTING_NOT_REQUIRED,
        EventType.TRAINING_NOT_REQUIRED,
    ) and (not isinstance(event.reason_ref, str) or not event.reason_ref.strip()):
        raise ValueError("not_required_reason_missing")

    if event.event_type is EventType.PRODUCT_ALLOCATED:
        if not isinstance(event.product_ref, str) or not event.product_ref.strip():
            raise ValueError("product_ref_missing")
        if projection.product_ref is not None and event.product_ref == projection.product_ref:
            raise ValueError("same_product_reuse_requires_new_allocation_record")

    if event.event_type is EventType.REPAIR_STARTED:
        if not isinstance(event.continuity_ref, str) or not event.continuity_ref.strip():
            raise ValueError("repair_continuity_plan_missing")

    if event.event_type is EventType.REFURBISHMENT_COMPLETED:
        if not isinstance(event.product_ref, str) or event.product_ref != projection.product_ref:
            raise ValueError("refurbishment_product_mismatch")

    if event.event_type in (EventType.RECALL_ISSUED, EventType.OUT_OF_SERVICE, EventType.RETIRED):
        if projection.stage is None or projection.stage is Stage.RETIRED:
            raise ValueError("terminal_or_unstarted_case")
        if event.event_type is EventType.RECALL_ISSUED:
            next_stage = Stage.RECALLED
        elif event.event_type is EventType.OUT_OF_SERVICE:
            next_stage = Stage.OUT_OF_SERVICE
        else:
            next_stage = Stage.RETIRED
    else:
        allowed = _TRANSITIONS.get(event.event_type)
        if allowed is None or projection.stage not in allowed:
            raise ValueError("invalid_stage_transition")
        next_stage = allowed[projection.stage]

    product_ref = projection.product_ref
    if event.event_type is EventType.PRODUCT_ALLOCATED:
        product_ref = event.product_ref

    return LifecycleProjection(
        case_ref=projection.case_ref,
        stage=next_stage,
        sequence=event.sequence,
        last_occurred_at=event.occurred_at,
        event_ids=projection.event_ids + (event.event_id,),
        product_ref=product_ref,
    )


def can_use(stage: Optional[Stage]) -> bool:
    """Only a fitted-and-trained case can enter active use."""
    return stage is Stage.TRAINED
