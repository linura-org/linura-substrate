# Repository topology

The contract enumerates active roots with actual artifacts, and planned roots with activation phases and roles. Never create empty or README-only future implementation folders. The future inventory is mandatory: when activating a root or component, update its status, actual path, phase, dependencies, documentation, tests and contract validator together.

Active roots: .cargo, .github, contracts, docs, tests, tools. Planned: crates (runtime libraries), apps (only justified standalone test/mechanism entry points), interfaces (actual cross-repository interfaces), qualification (executable backend harnesses/evidence), packaging (qualified artifacts), upstream (separately licensed Linux source/build boundaries), hardware (sanitized physical fixtures), schemas (versioned substrate-only data contracts), scripts (operational tooling when necessary). Existing Linura owns general executors/verifiers, profiles and system authority; do not replicate those roots merely for symmetry.

The foundation checker pins the exact reviewed file inventory and regular Git file modes; unknown build/config entrypoints, symlinks and gitlinks fail closed. As each future phase activates, review the new file/contract inventory explicitly and preserve all still-applicable assertions. Do not add empty future directories.
