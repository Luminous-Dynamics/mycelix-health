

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
