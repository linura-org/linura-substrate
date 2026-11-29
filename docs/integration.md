# Integration

The reviewed Linura reference is pinned in contracts/integration.toml. It is a review baseline, not a build dependency or compatibility certification. Recheck the latest relevant Linura contracts when implementing an adapter.

Integration is optional and versioned; no floating main, no mandatory dependency from Linura, no cyclic runtime dependency. Prefer a small typed adapter at existing provider/executor/observer/verifier boundaries. Reuse the canonical Linura semantics rather than mirroring them. Keep native handles, file descriptors and transport details local. The substrate can be tested standalone at the mechanism level.

For managed operations authenticate the principal at Linura, preserve the canonical reviewed plan and exact one-shot prepared handoff, bind capability/target/generation/expiry and deny replay, widening or stale requests. Substrate enforces local resource and capability limits. Independent re-observation, verification, durable commit/audit/reconcile belong to Linura. Ambiguous dispatch is not success; never blindly retry an external effect.

Before public integration, qualify both exact repository revisions and artifact digests, version/feature negotiation, denied/expired/replayed grants, races, interruption, restart, stale evidence, compatibility and rollback. Unsupported combinations fail closed. Any change to the main repository's naming or contracts needs its own reviewed PR; this foundation does not modify Linura.

Before integration, verify the pinned upstream reference and each referenced path through the actual repository, not SHA shape alone. A baseline update must be a reviewed change with a compatibility impact report. The foundation CI is offline and validates the exact reviewed reference identity; it does not assert live compatibility or confer authority.
