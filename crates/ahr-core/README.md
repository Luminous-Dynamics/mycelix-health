# ahr-core

AHR's dependency-free Rust reference gate for research-evidence qualification.

This crate is deliberately narrow. It checks whether a pre-specified, evidence-bound, multidimensional assessment is complete enough to be **sent for independent human review**. It does not select interventions, prescribe treatment, certify safety, diagnose, or execute an action.

## Run

From the Mycelix Health workspace root:

```sh
cargo fmt -p ahr-core -- --check
cargo test -p ahr-core --target "$(rustc -vV | awk '/^host:/{print $2}')"
cargo clippy -p ahr-core --all-targets --target "$(rustc -vV | awk '/^host:/{print $2}')" -- -D warnings
```

## Semantics

- Benefit and harm endpoints remain separate.
- Every assessment requires at least one preregistered primary/co-primary benefit endpoint and one harm guardrail. Secondary/exploratory outcomes remain in the study record but are not passed as additional qualification gates.
- Consent refusal/withdrawal blocks; unknown consent abstains.
- A non-frozen protocol, unqualified inference, exploratory instrument, or missing endpoint abstains.
- A qualified harm interval fully beyond its predeclared ceiling blocks, regardless of benefit.
- An interval crossing a harm ceiling abstains.
- Every benefit endpoint must clear its own predeclared minimum meaningful effect.
- SHA-256 strings identify the protocol, inference receipt, measurement receipt and consent receipt. This crate checks digest syntax only; a trusted ingestion layer must hash the actual bytes and verify source/consent authority. Digests do not establish authorship or scientific truth.

A `ReadyForIndependentReview` result is not treatment approval or clinical authorization.

## Trust boundary

This is a pure deterministic gate over caller-provided assessment fields. It does **not** authenticate the caller, verify the raw bytes behind a digest, prove that a protocol was followed, independently verify consent scope/currentness, or run posterior qualification. A trusted upstream adapter must obtain those facts from Mycelix Health / the appropriate research authority, verify them, and bind them to the assessment before calling this crate.

The enum values `Granted`, `Frozen` and `Qualified` are verified-state declarations from that upstream boundary—not self-authenticating credentials. Never expose this crate directly as an API that accepts participant- or provider-supplied status fields.
