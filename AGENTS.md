# Development instructions

Read README, docs/architecture.md, docs/scope-and-ownership.md, docs/integration.md, docs/threat-model.md, docs/dependency-policy.md, docs/licensing.md, docs/qualification.md and contracts before editing. Review the pinned Linura baseline in contracts/integration.toml and the current relevant upstream contracts before integration.

- Linura is the only product and authority. Do not duplicate system planning, policy, transactions, canonical observations, orchestration, verification or ordinary Linux management.
- No arbitrary privileged host shell, guest or agent privilege, implicit grants, or unbounded resource access. Unknowns fail closed. Preserve local isolation regardless of Control availability.
- Develop original substrate mechanisms with minimal dependencies. Research references are not mandatory runtime foundations. No unsafe Rust by default; exceptions require an isolated reviewed ADR and tests, never a blanket relaxation.
- No empty implementation directories, false support claims, floating integration revisions, invented evidence or weakened gates.
- Record every future capability in the inventory and roadmap; change contracts, docs, consumers and tests together. Do not mark completion by code presence.
- Use the maintained Hetzner development environment when available; preflight toolchain, disk, memory, virtualization and required hardware. Report missing prerequisites; do not silently install mutable tools.
- Implement, review architecture/code/adversarial and regression impacts, fix, consolidate one clean commit, run exact-head gates, keep PR draft if required evidence is absent, then request final review. Never bypass protections.
- Run cargo xtask check. Runtime and physical qualification are separate from this foundation check.

- Keep the reviewed foundation baseline, file inventory, capability inventory and tests synchronized by explicit reviewed changes. Do not bypass an invariant by changing only a checksum or deleting a negative test. New phase activation must preserve inherited safety requirements.
- Do not add routine progress or review transcripts to PR timelines. Keep durable decisions in ADRs, contracts and reviewable code; report blockers and evidence to the maintainer. Do not misrepresent maintainer merge acceptance as an independent human review.
