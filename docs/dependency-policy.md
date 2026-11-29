# Dependency policy

Rust-first, independent implementation, no mandatory external application runtime by default. Every new dependency requires purpose, scope, exact revision/version, license, provenance, transitive graph, maintenance and threat assessment. Separate runtime, optional backend, build, development, qualification and research dependencies. Use lockfiles and immutable inputs, offline builds after preparation where feasible. No floating Git dependencies. Prefer standard interfaces. Do not reimplement cryptography or drivers merely to reduce count without security/maintenance benefit.

Unkernel and TryNix are research references only; Wasmtime and QEMU may be separately pinned differential/qualification tools, not required execution foundations. Upstream Linux is a planned compatibility source, not imported or approved by this commit. Rust safe code is required by default; future unsafe exceptions require explicit scoped review and tests.

The P00 baseline freezes the actual workspace manifests, lockfile, toolchain, Cargo configuration, license bytes and reviewed layering/dependency contracts. A reviewed phase rebaseline must update the snapshot and tests explicitly. Git blob identities detect accidental byte changes; they are not independent authorization or a substitute for release SHA-256 artifact provenance.
