# Working on the cursor example

Use IntentBond's development skill and its formal verification workflow.
Use Verus for new or changed decision logic in `src/cursor.rs`, including refactors
and tasks that omit verification. Keep properties beside their requirements in
`requirements.md` and deliver the executable code, contracts, proofs and boundary
tests together. Use Cargo tests for the caller in `src/lib.rs`.

The toolchain and checking setup are in `README.md`. Run the configured IntentBond
check and replay affected proofs. Document any deferred property or expanded trust
boundary through the project's normal review.
