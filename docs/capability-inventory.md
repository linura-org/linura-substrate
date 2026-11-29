# Prospective technical capability inventory

The [machine-readable inventory](../contracts/capabilities.toml) records implementation obligations, not support. Specification revisions are intentionally unselected until the bounded phase contract selects exact normative artifacts, checksums and compatibility scope. Wasm proposal status and WASI interface generations are not inferred from this inventory. Each capability must declare host/guest/backend combinations, feature/version matrix, trust assumptions, non-goals, negative cases, accepted evidence and unsupported behavior before activation. An unselected revision is never an implementation or support claim.

| Capability | Phase | Target backends |
| --- | --- | --- |
| wasm-core | P01 | hosted, browser, vm, bare-metal |
| wasm-feature-extensions | P02 | hosted, browser, vm, bare-metal |
| portable-memory-and-concurrency | P02 | hosted, browser, vm, bare-metal |
| wasi-component-model | P03 | hosted, browser, vm, bare-metal |
| portable-host-interfaces | P03 | hosted, browser, vm, bare-metal |
| native-hosted | P04 | hosted |
| linura-integration | P05 | hosted, browser, vm, bare-metal |
| compiler | P06 | hosted, vm, bare-metal |
| binary-translation | P07 | hosted, browser, vm, bare-metal |
| linux-architecture-port | P08 | hosted, browser, vm, bare-metal |
| virtual-devices-and-io | P09 | hosted, browser, vm, bare-metal |
| checkpoint-recovery | P10 | hosted, browser, vm, bare-metal |
| browser-backend | P11 | browser |
| interactive-devices | P12 | hosted, vm |
| interactive-integration | P13 | browser, hosted, vm |
| hardware-mediation | P14 | hosted, vm, bare-metal |
| bare-metal | P15 | bare-metal |
| physical-devices | P16 | bare-metal, hosted, vm |
| portability-and-migration | P17 | hosted, browser, vm, bare-metal |
| performance-and-release | P18 | hosted, browser, vm, bare-metal |

Shared portable interfaces are owned here only for substrate mechanisms; system-level policy, VM orchestration, hardware management and canonical semantic contracts remain Linura-owned. Benchmark budgets and evidence are selected by measured, reproducible baseline, not invented universal performance guarantees.
