

### Assistive-technology lifecycle reference

AgeWell now has a source-mapped, non-production lifecycle state-machine contract:

- [Assistive technology lifecycle v0.1](AT_LIFECYCLE_V0_1.md)
- [Lifecycle transition reference](../../scripts/agewell/at_lifecycle_reference.py)
- [Lifecycle adversarial tests](../../scripts/agewell/test_at_lifecycle_reference.py)

This reuses the existing Commons \`SharedResource\`, \`Booking\`, \`Usage\`, \`Maintenance\` and \`Tool/Lending\` primitives. It does not add a new marketplace. It makes explicit the missing orchestration between assessment, fitting, training, use, repair/continuity, reassessment, return, refurbishment, inspection and reuse.


Run the lifecycle reference tests from the repository root:

~~~sh
python3 -m unittest scripts.agewell.test_at_lifecycle_reference -v
~~~


### Commons product serviceability and repair holds

The next integration contract separates catalogue availability from product-instance serviceability, overlapping repair/recall holds, recall clearance, fitting, training, consent and task eligibility.

- [Commons resource hold integration v0.1](COMMONS_RESOURCE_HOLD_INTEGRATION_V0_1.md)
- [Serviceability reference model](../../scripts/agewell/serviceability_reference.py)
- [Adversarial serviceability tests](../../scripts/agewell/test_serviceability_reference.py)

The hold model is a non-production reference contract. It does not authenticate actors/evidence, query recall authorities, persist Holochain state, or provide global concurrency control. The accompanying design defines an owner-authoritative, capability-controlled permit as a candidate protocol to test on the pinned Holochain 0.6 stack.
