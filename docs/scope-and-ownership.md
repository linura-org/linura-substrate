# Scope and ownership

Only additional substrate mechanisms belong here. All previously planned Linura features stay in the main repository, including generic virtualization/container management, orchestration of packages, environments, builds, processes and agents, native hardware management, desktop experience, general system policy, and canonical transactions and observations.

| Canonical responsibility | Owner in Linura |
| --- | --- |
| system policy, planning, authority and global orchestration | linura-control / linura-planner / linura-policy |
| durable managed lifecycle and settlement | linura-control / linura-transaction / linura-persistence-sqlite |
| canonical observations and freshness | linura-observation / linura-observation-control |
| provider integration and effect correlation | linura-provider-sdk |
| platform and hardware evidence | linura-hardware |
| shared semantic identities | linura-core |
| public protocol and clients | linura-protocol / linura-sdk |
| graph and provenance | linura-graph / linura-provenance |
| agent, desktop, library, package and environment orchestration | Linura main repository |
| native Linux management, containers and ordinary VM lifecycle | Linura main repository |
| independent system effect verification and support promotion | Linura main repository |

Substrate owns Wasm/WASI, local execution, translation, compiler, Linux-to-Wasm mechanisms, substrate-local scheduling and memory isolation, virtual devices, browser/hosted/VM/bare-metal mechanisms, substrate-specific hardware mediation, and checkpoint primitives only.

A local scheduler enforces a bounded execution budget; Linura decides global allocation. A checkpoint restores local state; Linura decides managed recovery and reconciles external effects. A substrate observation is mechanism evidence until adapted to Linura's canonical observation envelope. Substrate tests are not independent Linura effect verification. A hardware mediator enforces device boundaries, not general hardware management policy.

The machine-readable ownership contract is normative for this extension. Any overlap is resolved by review with the main Linura repository, not by inventing a parallel contract.
