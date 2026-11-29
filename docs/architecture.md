# Architecture

Status: proposed target architecture, foundation development only.

Linura's experience and intelligence planes submit typed intents to its existing deterministic authority/control plane. Its provider plane exposes observers, narrow executors and independent verifiers. The substrate is an optional mechanism implementation beneath those boundaries, not a new authority plane.

```text
Linura experience / intelligence (untrusted proposals)
    -> Linura Control / policy / planning / durable transactions
    -> existing typed observer / executor / verifier boundaries
    -> existing Linux mechanisms OR linura-substrate mechanisms
       -> Wasm / WASI / compilation / translation / Linux compatibility
       -> local isolation / virtual devices / substrate hardware mechanisms
       -> browser | hosted | VM | bare metal
```

No new runtime is required for existing Linura. Managed effects retain request/intent → observe → plan → validate → authorize → prepare → execute → verify → commit → audit → reconcile. Internal instruction execution and scheduling are local mechanisms, not managed transactions. Deterministic control does not imply deterministic guest execution: clocks, entropy, concurrency and external I/O require explicit semantics and bounds.

The reference architecture is browser-independent. Prefer a small safe interpreter and conformance oracle before JIT/AOT; isolate backend-specific privilege and unsafe code. Target x86-64 first, arm64 subsequently; RISC-V is planned, not supported. Linux kernel architecture support uses a legally reviewed upstream source/build boundary, not a wholesale kernel rewrite. Define the exact Wasm/WASI feature set, Linux ABI and architecture compatibility per phase; unsupported features fail explicitly. No claim of full upstream compatibility by design alone.

The authoritative prospective inventory is [components](../contracts/components.toml); [roadmap](../contracts/roadmap.toml) binds every planned component to a phase. No placeholders. Each phase must define precise feature/version scope, threat and failure cases, implementation, dependency rules, tests and exit evidence.

See [capability inventory](capability-inventory.md) for the full prospective specification and hardware/ABI inventory. The first interpreter must enforce limits and checked access even before expanded scheduling/isolation work. Shared portable host interfaces are defined before backends; pure Wasm browser execution is independent of Linux guest support.
