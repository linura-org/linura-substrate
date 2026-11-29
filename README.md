# linura-substrate

An optional extension of [Linura](https://github.com/linura-org/linura) providing portable and hardware-capable execution mechanisms. One product, one authority architecture, separate complementary repositories.

This repository targets an independent Rust WebAssembly engine, WASI, compilation and binary translation, Linux-to-Wasm compatibility and substrate-specific virtual/physical mechanisms for browser, hosted, VM and bare-metal environments. Conventional Linux management, virtualization orchestration, policy, planning, agents, durable transactions and independent system verification stay in Linura.

**Status:** foundation development only; no runtime or supported backend, no A/B/C acceptance, no public release. The planned scope is not an implementation claim.

Read [architecture](docs/architecture.md), [ownership](docs/scope-and-ownership.md), [roadmap](docs/roadmap.md), [security](docs/security-model.md), [qualification](docs/qualification.md), [licensing](docs/licensing.md) and [AGENTS.md](AGENTS.md).

## Development

Use the pinned Rust toolchain and Python 3.11+ (standard library only). Run `python3 -I tools/check_repository.py` as the source preflight before Cargo, then `cargo xtask check` from this repository. Stage intended new source files before checking; the preflight rejects unexpected tracked/untracked entrypoints. The command checks the foundation contracts, negative tests, formatting, Clippy and workspace tests. It is not runtime qualification.

License: existing GNU AGPL v3 license; see [licensing boundaries](docs/licensing.md).

The [capability inventory](docs/capability-inventory.md) retains future specifications and hardware/ABI scope. The [phase closure procedure](docs/phase-closure.md) distinguishes source contracts from independently retrieved GitHub execution evidence. P00 readiness is never a runtime support claim.
