# Derived maintenance proposal

Base commit: `4e5fe56670c61a0d8906770b03033658c3087c3a`.

This patch changes the published R3 registry, not the frozen Geodome v1.0.0
runtime or any archived evidence. The `src/registry.py` staged hash in
`REFERENCES.md` remains the historical publication hash, not the hash of this
derived revision. The registry requires fresh qualification before any new
scientific claim. The frozen Geodome public manifest does not list this file.

Changes: canonical integer relation IDs, address digits and lookup keys;
bounded iteration before materialization; validated prefix error handling;
complete identity-index comparison; regression tests; hosted CI for native,
full Python/coupling, and pinned Geodome consumer smoke. Runtime isolation,
source verification, swap requirements and resource ceilings are unchanged.

Verification of proposal: original Git blobs reconstructed and matched their
Git object IDs; changed Python files passed static parsing. Local Landlock ABI
query returned ENOSYS, so no runtime qualification was attempted. Run the
hosted CI matrix before merging. Passing consumer replay is not full C1–C7
requalification. No historical receipt or digest was rewritten.

Derived registry SHA-256: `3b240153665f5e53d2b67f551927a0a0d384f14db4f8436c8803ad6a7a4eb22e`.
