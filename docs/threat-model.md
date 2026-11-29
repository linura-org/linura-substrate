# Threat model

Future inputs, guests and agents may be malicious; host interfaces, caches, artifacts, drivers and firmware may fail or be compromised. Trust assumptions vary by backend and must be stated, not inferred from an interpreter passing tests.

| Threat | Required design and negative evidence |
| --- | --- |
| Malformed binary, integer overflow, decompression or allocation bomb | Bounded parse, validation, fuzzing and limit rejection |
| Memory escape, cross-instance leakage, races | Bounds, separation, atomics/concurrency semantics, isolation tests |
| JIT or translation bug | W^X, differential execution, code cache identity, trap and signal parity |
| Host call abuse, symlink/TOCTOU, confused deputy | Narrow handles, target/generation binding, no ambient access, denial tests |
| Unauthorized filesystem, network or secret access | Capability mediation, namespace and egress limits, redaction |
| Resource exhaustion, hung workload | Fuel/deadline/quotas, cancellation, I/O bounds, cleanup |
| Forged, replayed, stale or widened grant | Exact prepared effect binding, expiry, revocation, one-use enforcement |
| GPU/DMA/IRQ escape, hotplug, device reassignment | IOMMU where required, mediated access, generation checks, physical evidence |
| Crash, power loss, corrupted or stale checkpoint | Integrity, versioning, interruption tests, explicit indeterminate state |
| Browser origin/worker escape or compromised host | Explicit browser trust boundary, isolation and unsupported cases |
| Firmware/boot compromise | Declared boot trust assumptions, image identity, recovery and physical testing |
| Supply-chain tampering, mutable cache or forged evidence | Locked inputs, digest verification, independent evidence acceptance |

No blanket protection from malicious firmware, privileged host compromise or microarchitectural side channels is asserted. For each supported profile document trusted computing base, residual risks and fail-closed limits. No physical mutation surface is authorized by this foundation.
