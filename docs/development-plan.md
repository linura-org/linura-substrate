# Development plan

P00 establishes real repository checks, documentation and future inventory. P01 begins the first safe Rust Wasm component with conformance fixtures and negative parsing tests. No partially implemented runtime in P00. Subsequent phases follow the explicit dependency graph; build narrow end-to-end slices, not all skeletons. A planned crate starts as a module unless a separate crate is justified by compilation target, trust boundary, dependency graph or test isolation.

Before each phase: review existing Linura ownership and current integration constraints; pin specs/toolchain; write milestone contract and ADRs; define failure and qualification paths; implement and review; consolidate; run exact-head gates; retain evidence; promote only with review. Keep main Linura work independent.

Use `python3 -I tools/phase_readiness.py` after P00 has merged to derive P00 completion and the dependency-ready frontier from live GitHub evidence. Until the exact merged source and required checks are confirmed, P00 remains open. Future phase acceptance mechanisms must be implemented against their own bounded contracts before closure. The canonical source roadmap records planned scope; external accepted evidence records progress. See [phase closure](phase-closure.md).
