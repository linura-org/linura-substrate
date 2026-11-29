# Qualification

Use Linura's existing A/B/C philosophy and evidence separation. Foundation gates are repository checks only, not A/B/C acceptance.

| Level | Required eventual evidence |
| --- | --- |
| A | Automated conformance, interpreter/compiler/translator equivalence, resource isolation, virtual devices, Linux ABI, fault injection, VM/emulated boot |
| B | Interactive browser/native/VM application, desktop/Wayland, graphics/audio/input, accessibility, display and session recovery |
| C | Maintained actual physical hardware: CPU/MMU/IOMMU, DMA/interrupts, storage/network/radios, GPU/display, firmware, boot, suspend/resume and hotplug as claimed |

| Target | A | B | C |
| --- | --- | --- | --- |
| Browser | planned | planned | only specifically qualified mediated devices |
| Hosted | planned | planned | mediated physical devices only as proven |
| VM | planned | planned | only explicit independently qualified physical assignment |
| Bare metal | emulated foundation planned | interactive planned | actual boot/direct hardware planned |

No targets are supported. Separate hosted mediation, passthrough and direct bare-metal claims. Virtual evidence never substitutes for physical evidence. Bind source commit/tree, toolchain, lockfiles, artifact digest, exact backend and profile, fixture identities, test inputs, result and verifier identity. Execution envelope is not acceptance receipt. Require independent result verification, negative cases and exact-head reruns after edits. Integration binds both repositories and actual artifacts. Preserve distinction between QualificationEnvironment, PlatformProfile and MachineProfile. No automatic promotion across architectures, devices, backends or releases. Physical lanes remain blocked until maintained hardware exists. Existing Linura qualification is not replaced.

Per-backend evidence lanes are independent. Aggregate phases do not prohibit parallel engineering or narrower qualified evidence; no lane promotes another. P00 completion is derived from externally observed GitHub merge and check evidence as described in [phase closure](phase-closure.md), not an A/B/C receipt. Future phases require phase-specific acceptance verifiers before promotion.
