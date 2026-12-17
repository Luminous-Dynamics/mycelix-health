"""Adversarial tests for the AgeWell serviceability reference contract."""
import unittest

from scripts.agewell.serviceability_reference import (
    GENESIS_HASH,
    HoldEvent,
    ServiceabilityLedger,
    TransitionError,
    active_holds,
    append_event,
    build_event,
    evaluate_use,
)


OWNER = "agent:owner"
PRODUCT = "product:serial-001"
T0 = "2026-12-17T10:00:00Z"
T1 = "2026-12-17T10:01:00Z"
T2 = "2026-12-17T10:02:00Z"
T3 = "2026-12-17T10:03:00Z"


def base_ledger():
    return ServiceabilityLedger(owner_ref=OWNER, product_ref=PRODUCT)


def place(ledger, hold_id, reason, *, at=T0, continuity=None):
    event = build_event(
        ledger,
        event_id=f"event:{hold_id}:place",
        occurred_at=at,
        operation="place",
        hold_id=hold_id,
        reason=reason,
        continuity_ref=continuity,
    )
    return append_event(ledger, event)


def release(ledger, hold_id, reason, *, at=T1, inspection="evidence:inspection",
            repair="evidence:repair", recall="evidence:recall-clearance"):
    event = build_event(
        ledger,
        event_id=f"event:{hold_id}:release",
        occurred_at=at,
        operation="release",
        hold_id=hold_id,
        reason=reason,
        inspection_evidence_ref=inspection,
        repair_completion_ref=repair if reason == "repair_started" else None,
        recall_clearance_ref=recall if reason == "recall" else None,
    )
    return append_event(ledger, event)


def allowed(ledger, **overrides):
    args = dict(
        listing_available=True,
        recall_state="clear",
        fit_state="current",
        training_state="current",
        consent=True,
        task_eligible=True,
        status_freshness="fresh",
    )
    args.update(overrides)
    return evaluate_use(ledger, **args)


class ServiceabilityReferenceTests(unittest.TestCase):
    def test_empty_ledger_allows_when_all_external_evidence_is_current(self):
        self.assertEqual(allowed(base_ledger()).decision, "allow")

    def test_repair_hold_requires_continuity_plan(self):
        ledger = base_ledger()
        event = build_event(
            ledger, event_id="e1", occurred_at=T0, operation="place",
            hold_id="h1", reason="repair_started",
        )
        with self.assertRaisesRegex(TransitionError, "continuity_ref"):
            append_event(ledger, event)

    def test_only_owner_can_place_or_release_hold(self):
        ledger = base_ledger()
        event = build_event(
            ledger, event_id="e1", occurred_at=T0, operation="place",
            hold_id="h1", reason="inspection",
        )
        forged = HoldEvent(**{**event.__dict__, "actor_ref": "agent:other"})
        with self.assertRaisesRegex(TransitionError, "only the product owner"):
            append_event(ledger, forged)

    def test_authority_and_evidence_references_are_required(self):
        ledger = base_ledger()
        event = build_event(
            ledger, event_id="e1", occurred_at=T0, operation="place",
            hold_id="h1", reason="inspection", evidence_ref=" ",
        )
        with self.assertRaisesRegex(TransitionError, "evidence_ref"):
            append_event(ledger, event)

    def test_timestamps_must_include_timezone(self):
        ledger = base_ledger()
        event = build_event(
            ledger, event_id="e1", occurred_at="2026-12-17T10:00:00",
            operation="place", hold_id="h1", reason="inspection",
        )
        with self.assertRaisesRegex(TransitionError, "timezone"):
            append_event(ledger, event)

    def test_sequence_must_be_contiguous(self):
        ledger = base_ledger()
        event = build_event(
            ledger, event_id="e1", occurred_at=T0, operation="place",
            hold_id="h1", reason="inspection",
        )
        event = HoldEvent(**{**event.__dict__, "sequence": 2})
        with self.assertRaisesRegex(TransitionError, "contiguous"):
            append_event(ledger, event)

    def test_previous_event_hash_must_match(self):
        ledger = base_ledger()
        event = build_event(
            ledger, event_id="e1", occurred_at=T0, operation="place",
            hold_id="h1", reason="inspection",
        )
        event = HoldEvent(**{**event.__dict__, "previous_event_hash": "forged"})
        with self.assertRaisesRegex(TransitionError, "latest event hash"):
            append_event(ledger, event)

    def test_event_ids_cannot_be_replayed(self):
        ledger = place(base_ledger(), "h1", "inspection")
        event = build_event(
            ledger, event_id="event:h1:place", occurred_at=T1, operation="place",
            hold_id="h2", reason="inspection",
        )
        with self.assertRaisesRegex(TransitionError, "duplicate event_id"):
            append_event(ledger, event)

    def test_hold_id_cannot_be_reused_after_release(self):
        ledger = place(base_ledger(), "h1", "inspection")
        ledger = release(ledger, "h1", "inspection")
        event = build_event(
            ledger, event_id="e3", occurred_at=T2, operation="place",
            hold_id="h1", reason="inspection",
        )
        with self.assertRaisesRegex(TransitionError, "cannot be reused"):
            append_event(ledger, event)

    def test_release_requires_active_hold(self):
        ledger = base_ledger()
        event = build_event(
            ledger, event_id="e1", occurred_at=T0, operation="release",
            hold_id="missing", reason="inspection",
            inspection_evidence_ref="evidence:inspection",
        )
        with self.assertRaisesRegex(TransitionError, "active hold"):
            append_event(ledger, event)

    def test_repair_release_requires_repair_completion_and_inspection(self):
        ledger = place(base_ledger(), "h1", "repair_started", continuity="continuity:loan")
        event = build_event(
            ledger, event_id="e2", occurred_at=T1, operation="release",
            hold_id="h1", reason="repair_started",
            inspection_evidence_ref="evidence:inspection",
        )
        with self.assertRaisesRegex(TransitionError, "repair_completion_ref"):
            append_event(ledger, event)

    def test_recall_release_requires_authoritative_clearance_reference(self):
        ledger = place(base_ledger(), "h1", "recall")
        event = build_event(
            ledger, event_id="e2", occurred_at=T1, operation="release",
            hold_id="h1", reason="recall",
            inspection_evidence_ref="evidence:inspection",
        )
        with self.assertRaisesRegex(TransitionError, "recall_clearance_ref"):
            append_event(ledger, event)

    def test_release_reason_must_match_active_hold(self):
        ledger = place(base_ledger(), "h1", "recall")
        event = build_event(
            ledger, event_id="e2", occurred_at=T1, operation="release",
            hold_id="h1", reason="inspection",
            inspection_evidence_ref="evidence:inspection",
        )
        with self.assertRaisesRegex(TransitionError, "must match"):
            append_event(ledger, event)

    def test_overlapping_holds_must_all_be_released(self):
        ledger = place(base_ledger(), "repair", "repair_started", continuity="continuity:loan")
        event = build_event(
            ledger, event_id="event:recall:place", occurred_at=T1, operation="place",
            hold_id="recall", reason="recall",
        )
        ledger = append_event(ledger, event)
        ledger = release(ledger, "repair", "repair_started", at=T2)
        self.assertEqual(set(active_holds(ledger)), {"recall"})
        self.assertEqual(allowed(ledger).decision, "deny")
        ledger = release(ledger, "recall", "recall", at=T3)
        self.assertEqual(active_holds(ledger), {})
        self.assertEqual(allowed(ledger).decision, "allow")

    def test_second_release_of_same_hold_is_rejected(self):
        ledger = place(base_ledger(), "h1", "inspection")
        ledger = release(ledger, "h1", "inspection")
        event = build_event(
            ledger, event_id="e3", occurred_at=T2, operation="release",
            hold_id="h1", reason="inspection",
            inspection_evidence_ref="evidence:inspection",
        )
        with self.assertRaisesRegex(TransitionError, "active hold"):
            append_event(ledger, event)

    def test_timestamp_regression_is_rejected(self):
        ledger = place(base_ledger(), "h1", "inspection", at=T1)
        event = build_event(
            ledger, event_id="e2", occurred_at=T0, operation="place",
            hold_id="h2", reason="recall",
        )
        with self.assertRaisesRegex(TransitionError, "must not regress"):
            append_event(ledger, event)

    def test_held_product_is_denied_even_if_other_evidence_is_good(self):
        ledger = place(base_ledger(), "h1", "safety_incident")
        self.assertEqual(allowed(ledger).decision, "deny")

    def test_recalled_product_is_denied(self):
        self.assertEqual(allowed(base_ledger(), recall_state="recalled").decision, "deny")

    def test_unknown_recall_state_is_indeterminate(self):
        result = allowed(base_ledger(), recall_state="unknown")
        self.assertEqual(result.decision, "indeterminate")

    def test_stale_status_is_indeterminate(self):
        result = allowed(base_ledger(), status_freshness="stale")
        self.assertEqual(result.decision, "indeterminate")

    def test_unavailable_listing_is_denied_even_after_hold_release(self):
        ledger = place(base_ledger(), "h1", "inspection")
        ledger = release(ledger, "h1", "inspection")
        self.assertEqual(allowed(ledger, listing_available=False).decision, "deny")

    def test_missing_fit_or_training_evidence_is_denied(self):
        self.assertEqual(allowed(base_ledger(), fit_state="missing").decision, "deny")
        self.assertEqual(allowed(base_ledger(), training_state="missing").decision, "deny")

    def test_unknown_fit_or_training_state_is_indeterminate(self):
        self.assertEqual(allowed(base_ledger(), fit_state="unknown").decision, "indeterminate")
        self.assertEqual(allowed(base_ledger(), training_state="stale").decision, "indeterminate")

    def test_consent_false_denies_and_unknown_consent_is_indeterminate(self):
        self.assertEqual(allowed(base_ledger(), consent=False).decision, "deny")
        self.assertEqual(allowed(base_ledger(), consent=None).decision, "indeterminate")

    def test_task_eligibility_false_denies_and_unknown_is_indeterminate(self):
        self.assertEqual(allowed(base_ledger(), task_eligible=False).decision, "deny")
        self.assertEqual(allowed(base_ledger(), task_eligible=None).decision, "indeterminate")

    def test_empty_owner_or_product_reference_is_rejected(self):
        with self.assertRaisesRegex(TransitionError, "owner_ref"):
            active_holds(ServiceabilityLedger(owner_ref=" ", product_ref=PRODUCT))
        with self.assertRaisesRegex(TransitionError, "product_ref"):
            active_holds(ServiceabilityLedger(owner_ref=OWNER, product_ref=" "))

    def test_malformed_availability_consent_and_eligibility_are_indeterminate(self):
        self.assertEqual(allowed(base_ledger(), listing_available="true").decision, "indeterminate")
        self.assertEqual(allowed(base_ledger(), consent="yes").decision, "indeterminate")
        self.assertEqual(allowed(base_ledger(), task_eligible=1).decision, "indeterminate")

    def test_non_string_timestamp_is_rejected_as_transition_error(self):
        ledger = base_ledger()
        event = build_event(
            ledger, event_id="e1", occurred_at=T0, operation="place",
            hold_id="h1", reason="inspection",
        )
        event = HoldEvent(**{**event.__dict__, "occurred_at": None})
        with self.assertRaisesRegex(TransitionError, "ISO-8601"):
            append_event(ledger, event)


    def test_product_instance_mismatch_is_rejected(self):
        ledger = base_ledger()
        event = build_event(
            ledger, event_id="e1", occurred_at=T0, operation="place",
            hold_id="h1", reason="inspection",
        )
        event = HoldEvent(**{**event.__dict__, "product_ref": "product:other"})
        with self.assertRaisesRegex(TransitionError, "does not match"):
            append_event(ledger, event)


if __name__ == "__main__":
    unittest.main()
