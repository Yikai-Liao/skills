# Deep modules and interfaces

## Module depth and internal organization

One boundary is externally responsible for a complete operation; internally it may be organized into stages with clear inputs, outputs, and effects. Business decisions with clear input-to-result mappings can be separated from external effects. Splitting preserves invariants, transactions, lock scope, and resource lifecycles; state reads, decisions, and commits cooperate with the atomicity they require.

## Test primitives against complete workflows

Check primitives against real use cases from creation to result, failure, and cleanup, including the relevant long tail. Judge depth by the pairing, conversion, ordering, and cleanup callers actually carry.

Organize primitives around a shared object, range, or state transition, and let the module that has the information to guarantee it complete the operation. Where read/write phase constraints exist, take back the necessary joins and failure cleanup so that writing starts only after all readers finish and the operation returns only after all writers finish.

State success, ownership, side effects, and failure boundaries from the caller's point of view, and check the guarantees for preparation, internal mutation, commit, and publication against the implementation. Plug into the project's existing conventions for errors, cancellation, parallel scheduling, and observability, with narrow adapters for necessary differences.

For complex systems or hard-to-reproduce workflows, follow the [dedicated test / agent debugging surface preference](design-behavioral-tests.md#dedicated-test--agent-debugging-surface).

## Stratifying primitives and narrow waists

One primitive stratum suffices when a single abstraction barrier cleanly bridges domain operations and their underlying mechanism (for example, portable SIMD vectors hiding target ISA instructions). Introduce multiple primitive strata (*stratified design*) only when a single leap would either mix independent axes of change or erase invariants still needed for verification, optimization, or bidirectional reuse:

- **Distinct abstraction per stratum**: Every stratum changes the abstraction and vocabulary, hiding a distinct class of decisions (*different layer, different abstraction*). Merge adjacent strata connected mainly by pass-through methods, 1-to-1 wrapper types, or re-labeled signatures unless the thin boundary exists specifically for trust, ABI, or compile-firewall isolation.
- **Acyclic `uses` and policy-free mechanism**: A lower stratum forms a self-contained virtual machine that neither names nor depends on upper-layer domain concepts, formats, or policies. Pulling upper-layer special cases or mode flags downward creates a shallow, leaky "thick waist"; strip domain nouns down to the general mathematical, structural, or resource property the lower stratum actually governs. Establish physical or pairing preconditions (alignment, lookahead margins, capacity, valid handles) through entry types or scoped combinators so lower-stratum primitives operate totally over accepted inputs without inner-loop defensive branches or caller-remembered pairing.
- **Closure of operations within a stratum**: Prefer small orthogonal primitive bases equipped with closed, law-governed means of combination—operations or combinators whose results remain in the same abstraction and compose again without hidden ambient state—over bags of single-purpose helpers or rigid configuration tables.
- **Lossless narrow waist and fused versus materialized composition**: An intermediate stratum earns its boundary when it forms a *spanning layer (narrow waist)* factoring $M$ upper variations across $N$ orthogonal targets, storage layouts, or execution modes into $M + N$ bindings without dropping required domain invariants, or when *progressive lowering* must analyze, verify, or schedule structural or ownership invariants (or decouple declarative specification from execution strategy) before lowering erases them. Connect strata through fused composition (such as monomorphized sinks, traits, or iterators) when streaming suffices; materialize an intermediate representation (such as an SSA graph, compact tape, or cache-resident tile) only when multi-pass analysis, random access, verification, or $M + N$ transcoding amortizes its residency cost.

## Assign each gap an owner

| Gap | Owner |
|---|---|
| Needed repeatedly by several callers and part of the module's knowledge | Core primitive |
| Primitives suffice; the difference is specific business logic | Composition in an upper layer |
| Device, vendor, or external protocol differences | Specialized implementation or adapter behind a shared contract |
| An important choice only the caller can make, or an object-specific capability | Narrow, typed advanced entry point |

The ordinary path uses defaults the module can reliably decide. Advanced entry points reuse the shared identity, lifecycle, permissions, errors, and observability, and their artifacts return to shared handles and resource governance.

When the same escape hatch keeps becoming a common path, re-evaluate the core primitives. For the layout and lifecycle semantics required of advanced entry points, see [design under performance constraints](design-measured-critical-paths.md#advanced-entry-points).
