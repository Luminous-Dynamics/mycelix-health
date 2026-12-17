import unittest
from dataclasses import replace
from datetime import datetime, timedelta, timezone

from scripts.agewell.at_lifecycle_reference import (
    EventType,
    LifecycleEvent,
    LifecycleProjection,
    Stage,
    apply_event,
    can_use,
)


NOW = datetime(2026, 12, 17, 12, 0, tzinfo=timezone.utc)


def event(event_type, sequence, **kwargs):
    data = dict(
        event_id=f"evt-{sequence}",
        event_type=event_type,
        sequence=sequence,
        occurred_at=NOW + timedelta(seconds=sequence),
        actor_ref="agent:synthetic",
        authority_ref="authority:synthetic",
        evidence_ref="evidence:synthetic",
    )
    data.update(kwargs)
    return LifecycleEvent(**data)


def apply(projection, event_type, **kwargs):
    return apply_event(projection, event(event_type, projection.sequence + 1, **kwargs))


def ready_to_use():
    p = LifecycleProjection(case_ref="case:synthetic-01")
    p = apply(p, EventType.NEED_IDENTIFIED)
    p = apply(p, EventType.ASSESSMENT_COMPLETED)
    p = apply(p, EventType.OPTIONS_REVIEWED)
    p = apply(p, EventType.PRODUCT_ALLOCATED, product_ref="product:serial:001")
    p = apply(p, EventType.DELIVERY_CONFIRMED)
    p = apply(p, EventType.FITTING_COMPLETED)
    p = apply(p, EventType.TRAINING_COMPLETED)
    return p


class LifecycleTransitionTests(unittest.TestCase):
    def test_initial_need_identified(self):
        p = apply_event(LifecycleProjection(case_ref="case:01"), event(EventType.NEED_IDENTIFIED, 1))
        self.assertEqual(p.stage, Stage.NEED_IDENTIFIED)

    def test_happy_path_reaches_trained(self):
        p = ready_to_use()
        self.assertEqual(p.stage, Stage.TRAINED)
        self.assertTrue(can_use(p.stage))

    def test_use_not_permitted_before_training(self):
        p = LifecycleProjection(case_ref="case:01")
        p = apply(p, EventType.NEED_IDENTIFIED)
        p = apply(p, EventType.ASSESSMENT_COMPLETED)
        p = apply(p, EventType.OPTIONS_REVIEWED)
        p = apply(p, EventType.PRODUCT_ALLOCATED, product_ref="product:01")
        p = apply(p, EventType.DELIVERY_CONFIRMED)
        p = apply(p, EventType.FITTING_COMPLETED)
        self.assertFalse(can_use(p.stage))
        with self.assertRaisesRegex(ValueError, "invalid_stage_transition"):
            apply(p, EventType.USE_STARTED)

    def test_assessment_not_required_requires_reason(self):
        p = LifecycleProjection(case_ref="case:01")
        p = apply(p, EventType.NEED_IDENTIFIED)
        bad = event(EventType.ASSESSMENT_NOT_REQUIRED, 2)
        with self.assertRaisesRegex(ValueError, "not_required_reason_missing"):
            apply_event(p, bad)

    def test_assessment_not_required_with_reason(self):
        p = apply(LifecycleProjection(case_ref="case:01"), EventType.NEED_IDENTIFIED)
        p = apply(p, EventType.ASSESSMENT_NOT_REQUIRED, reason_ref="reason:policy")
        self.assertEqual(p.stage, Stage.ASSESSED)

    def test_fitting_not_required_requires_reason(self):
        p = ready_to_use()
        p = apply(p, EventType.USE_STARTED)
        p = apply(p, EventType.MAINTENANCE_DUE)
        p = apply(p, EventType.REPAIR_STARTED, continuity_ref="continuity:loan")
        p = apply(p, EventType.REPAIR_COMPLETED)
        p = apply(p, EventType.REASSESSMENT_COMPLETED)
        with self.assertRaisesRegex(ValueError, "not_required_reason_missing"):
            apply(p, EventType.FITTING_NOT_REQUIRED)

    def test_training_not_required_requires_reason(self):
        p = LifecycleProjection(case_ref="case:01")
        p = apply(p, EventType.NEED_IDENTIFIED)
        p = apply(p, EventType.ASSESSMENT_COMPLETED)
        p = apply(p, EventType.OPTIONS_REVIEWED)
        p = apply(p, EventType.PRODUCT_ALLOCATED, product_ref="product:01")
        p = apply(p, EventType.DELIVERY_CONFIRMED)
        p = apply(p, EventType.FITTING_COMPLETED)
        with self.assertRaisesRegex(ValueError, "not_required_reason_missing"):
            apply(p, EventType.TRAINING_NOT_REQUIRED)

    def test_fitting_and_training_can_be_explicitly_not_required(self):
        p = LifecycleProjection(case_ref="case:01")
        p = apply(p, EventType.NEED_IDENTIFIED)
        p = apply(p, EventType.ASSESSMENT_NOT_REQUIRED, reason_ref="reason:assessment")
        p = apply(p, EventType.OPTIONS_REVIEWED)
        p = apply(p, EventType.PRODUCT_ALLOCATED, product_ref="product:01")
        p = apply(p, EventType.DELIVERY_CONFIRMED)
        p = apply(p, EventType.FITTING_NOT_REQUIRED, reason_ref="reason:fitting")
        p = apply(p, EventType.TRAINING_NOT_REQUIRED, reason_ref="reason:training")
        self.assertEqual(p.stage, Stage.TRAINED)
        self.assertTrue(can_use(p.stage))

    def test_maintenance_due_holds_use_until_repair_and_reassessment(self):
        p = ready_to_use()
        p = apply(p, EventType.USE_STARTED)
        p = apply(p, EventType.MAINTENANCE_DUE)
        self.assertEqual(p.stage, Stage.MAINTENANCE_DUE)
        self.assertFalse(can_use(p.stage))
        p = apply(p, EventType.REPAIR_STARTED, continuity_ref="continuity:loan-02")
        p = apply(p, EventType.REPAIR_COMPLETED)
        p = apply(p, EventType.REASSESSMENT_COMPLETED)
        self.assertEqual(p.stage, Stage.FITTED)
        self.assertFalse(can_use(p.stage))

    def test_repair_requires_continuity_reference(self):
        p = ready_to_use()
        p = apply(p, EventType.USE_STARTED)
        p = apply(p, EventType.MAINTENANCE_DUE)
        with self.assertRaisesRegex(ValueError, "repair_continuity_plan_missing"):
            apply(p, EventType.REPAIR_STARTED)

    def test_repair_then_refit_and_retrain_before_use(self):
        p = ready_to_use()
        p = apply(p, EventType.USE_STARTED)
        p = apply(p, EventType.MAINTENANCE_DUE)
        p = apply(p, EventType.REPAIR_STARTED, continuity_ref="continuity:01")
        p = apply(p, EventType.REPAIR_COMPLETED)
        p = apply(p, EventType.REASSESSMENT_COMPLETED)
        self.assertEqual(p.stage, Stage.DELIVERED)
        p = apply(p, EventType.FITTING_COMPLETED)
        p = apply(p, EventType.TRAINING_COMPLETED)
        p = apply(p, EventType.USE_STARTED)
        self.assertEqual(p.stage, Stage.IN_USE)

    def test_loan_return_from_use(self):
        p = ready_to_use()
        p = apply(p, EventType.USE_STARTED)
        p = apply(p, EventType.LOAN_RETURNED)
        self.assertEqual(p.stage, Stage.RETURNED)

    def test_return_to_refurbished_reuse_creates_ready_inventory_state(self):
        p = ready_to_use()
        p = apply(p, EventType.LOAN_RETURNED)
        p = apply(p, EventType.REFURBISHMENT_STARTED)
        p = apply(p, EventType.REFURBISHMENT_COMPLETED, product_ref="product:serial:001")
        self.assertEqual(p.stage, Stage.READY_FOR_REUSE)
        with self.assertRaisesRegex(ValueError, "same_product_reuse_requires_new_allocation_record"):
            apply(p, EventType.PRODUCT_ALLOCATED, product_ref="product:serial:001")

    def test_refurbishment_cannot_change_product_identity(self):
        p = ready_to_use()
        p = apply(p, EventType.LOAN_RETURNED)
        p = apply(p, EventType.REFURBISHMENT_STARTED)
        with self.assertRaisesRegex(ValueError, "refurbishment_product_mismatch"):
            apply(p, EventType.REFURBISHMENT_COMPLETED, product_ref="product:other")

    def test_product_allocation_requires_reference(self):
        p = LifecycleProjection(case_ref="case:01")
        p = apply(p, EventType.NEED_IDENTIFIED)
        p = apply(p, EventType.ASSESSMENT_COMPLETED)
        p = apply(p, EventType.OPTIONS_REVIEWED)
        with self.assertRaisesRegex(ValueError, "product_ref_missing"):
            apply(p, EventType.PRODUCT_ALLOCATED)

    def test_reused_product_can_be_allocated_to_a_new_service_case(self):
        old_case = ready_to_use()
        old_case = apply(old_case, EventType.LOAN_RETURNED)
        old_case = apply(old_case, EventType.REFURBISHMENT_STARTED)
        old_case = apply(old_case, EventType.REFURBISHMENT_COMPLETED, product_ref="product:serial:001")
        self.assertEqual(old_case.stage, Stage.READY_FOR_REUSE)

        new_case = LifecycleProjection(case_ref="case:synthetic-02")
        new_case = apply(new_case, EventType.NEED_IDENTIFIED)
        new_case = apply(new_case, EventType.ASSESSMENT_COMPLETED)
        new_case = apply(new_case, EventType.OPTIONS_REVIEWED)
        new_case = apply(new_case, EventType.PRODUCT_ALLOCATED, product_ref="product:serial:001")
        self.assertEqual(new_case.product_ref, "product:serial:001")

    def test_recall_blocks_all_further_normal_transitions(self):
        p = ready_to_use()
        p = apply(p, EventType.RECALL_ISSUED)
        self.assertEqual(p.stage, Stage.RECALLED)
        with self.assertRaisesRegex(ValueError, "invalid_stage_transition"):
            apply(p, EventType.USE_STARTED)

    def test_out_of_service_blocks_all_further_normal_transitions(self):
        p = ready_to_use()
        p = apply(p, EventType.OUT_OF_SERVICE)
        self.assertEqual(p.stage, Stage.OUT_OF_SERVICE)
        with self.assertRaisesRegex(ValueError, "invalid_stage_transition"):
            apply(p, EventType.USE_STARTED)

    def test_recall_can_interrupt_any_live_stage(self):
        p = LifecycleProjection(case_ref="case:01")
        p = apply(p, EventType.NEED_IDENTIFIED)
        p = apply(p, EventType.RECALL_ISSUED)
        self.assertEqual(p.stage, Stage.RECALLED)

    def test_retirement_is_terminal(self):
        p = ready_to_use()
        p = apply(p, EventType.RETIRED)
        with self.assertRaisesRegex(ValueError, "terminal_or_unstarted_case"):
            apply(p, EventType.RETIRED)

    def test_event_requires_actor_authority_and_evidence_references(self):
        p = LifecycleProjection(case_ref="case:01")
        bad = replace(event(EventType.NEED_IDENTIFIED, 1), authority_ref=" ")
        with self.assertRaisesRegex(ValueError, "authority_ref_missing"):
            apply_event(p, bad)

    def test_event_ids_must_be_unique(self):
        p = apply(LifecycleProjection(case_ref="case:01"), EventType.NEED_IDENTIFIED)
        bad = replace(event(EventType.ASSESSMENT_COMPLETED, 2), event_id="evt-1")
        with self.assertRaisesRegex(ValueError, "duplicate_event_id"):
            apply_event(p, bad)

    def test_sequence_must_be_contiguous(self):
        p = LifecycleProjection(case_ref="case:01")
        with self.assertRaisesRegex(ValueError, "sequence_mismatch"):
            apply_event(p, replace(event(EventType.NEED_IDENTIFIED, 2), sequence=2))

    def test_event_time_must_be_timezone_aware(self):
        p = LifecycleProjection(case_ref="case:01")
        bad = replace(event(EventType.NEED_IDENTIFIED, 1), occurred_at=datetime(2026, 12, 17, 12, 0))
        with self.assertRaisesRegex(ValueError, "event_time_invalid"):
            apply_event(p, bad)

    def test_event_time_cannot_move_backwards(self):
        p = apply(LifecycleProjection(case_ref="case:01"), EventType.NEED_IDENTIFIED)
        bad = replace(event(EventType.ASSESSMENT_COMPLETED, 2), occurred_at=NOW)
        with self.assertRaisesRegex(ValueError, "event_time_regression"):
            apply_event(p, bad)

    def test_unknown_or_wrong_stage_event_is_rejected(self):
        p = LifecycleProjection(case_ref="case:01")
        with self.assertRaisesRegex(ValueError, "invalid_stage_transition"):
            apply(p, EventType.USE_STARTED)

    def test_use_not_possible_from_recalled_or_out_of_service(self):
        self.assertFalse(can_use(Stage.RECALLED))
        self.assertFalse(can_use(Stage.OUT_OF_SERVICE))
        self.assertFalse(can_use(Stage.UNDER_REPAIR))
        self.assertFalse(can_use(Stage.MAINTENANCE_DUE))


if __name__ == "__main__":
    unittest.main(verbosity=2)
