# ADR 0003: portable execution model

Status: proposed foundation decision; subject to PR review.

Browser is optional. Use safe Rust interpretation first, then qualified compiler/translation and backend-specific mechanisms. Plan hosted, VM, browser and bare metal; no compatibility claims before evidence.

Consequences: update contracts and tests together; deviations require explicit review. No implemented runtime or support claim.
