# Roadmap

Foundation development is P00; v0.0.0 is a candidate foundation milestone, not a published version. No phase is complete or release-qualified at this initial commit. Main Linura v0.10 and v1.0 scope is unchanged. Integration release assignment requires explicit main-repository roadmap review.

| Phase | Scope | Dependencies | Target |
| --- | --- | --- | --- |
| P00 | Architecture and trustworthy development foundation | — | foundation |
| P01 | WebAssembly core decoding, validation and interpreter | P00 | A |
| P02 | Memory, local scheduling and isolation | P01 | A |
| P03 | WASI and component model | P02 | A |
| P04 | Native hosted execution | P02, P03 | A |
| P05 | Linura integration | P04 | A |
| P06 | Compiler IR, JIT and AOT | P02 | A |
| P07 | Native binary translation | P06 | A |
| P08 | Linux kernel architecture port and ABI | P03, P07 | A |
| P09 | Virtual devices, filesystems, networking and IPC | P04, P08 | A |
| P10 | Checkpoint and execution-state recovery | P09 | A |
| P11 | Browser deployment | P03 | A/B |
| P12 | Interactive graphics, media and input | P09 | A/B |
| P13 | Interactive qualification and integration | P05, P10, P11, P12 | B |
| P14 | Physical hardware mediation and acceleration | P04, P09 | A/C |
| P15 | Bare-metal supervisor and boot | P02, P06, P09 | A/C |
| P16 | Substrate-specific physical devices and firmware | P14, P15 | A/C |
| P17 | Cross-backend compatibility and recovery | P10, P13, P16 | A/B/C |
| P18 | Full scoped qualification and release readiness | P05, P17 | A/B/C |

The [machine-readable roadmap](../contracts/roadmap.toml) is authoritative for dependencies and required evidence areas; the [component inventory](../contracts/components.toml) tracks proposed paths and activation phases. Design hardware and backend interfaces early even where implementation is later. Parallel work requires dependency-ready phases and explicit reviewed scope. Never reduce required evidence to mark a phase complete. Every phase needs a bounded milestone contract before implementation, with feature scope, threat model, tests, artifact identity and independent exit criteria. Future work is retained in contracts, not empty folders.

New public versions follow qualified consumer contracts, not commits; see versioning policy.


Pure Wasm browser execution can proceed after P03 without a Linux guest or native binary translator. Native/VM interactive work does not depend on browser deployment. P13 is an aggregate cross-backend integration gate, not a prerequisite for individual backend engineering or scoped lane evidence. Browser Linux guests need both P09 and P11. P01 is memory-, allocation-, stack- and fuel-bounded from its first executable scope; P02 broadens isolation and concurrency, never retrofits basic safety. See the [capability inventory](capability-inventory.md) and [phase closure procedure](phase-closure.md).
