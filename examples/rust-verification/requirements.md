# Exclusive cursor filtering

### Admit rows from the requested project after the cursor
`req~cursor-admission~1`

For any unsigned 64-bit project and row identifiers, admit a row exactly when
its project equals the requested project and either no cursor is supplied or
its row identifier is strictly greater than the cursor. Identifiers are ordered
numerically, including zero and the maximum value. Admission performs no arithmetic
that can overflow. A foreign project is always rejected.

For project 7 and cursor 4, row `(7, 5)` is permitted. Rows `(7, 4)` and `(8, 5)`
must be rejected. With no cursor, `(7, 0)` is permitted. With the maximum cursor,
every row is rejected.

The contract on `cursor::admitted` checks both acceptance and rejection for all
values in this domain. Cargo and Verus compile the same function body.
The proof trusts Verus, its solver and the Rust compilation toolchain.

Needs: impl, utest, proof

### Filter the supplied rows
`req~page-filter~1`

Return exactly the identifiers of admitted rows in the supplied sequence, retaining
their order and multiplicity. Empty input returns an empty sequence. The input
need not be sorted and duplicate identifiers are permitted.

The caller invokes `cursor::admitted` for each row. Integration tests exercise its
use of the verified decision, ordering and duplicates. The iterator pipeline has
test evidence only. Database retrieval, authorization and network delivery are
outside this example's scope.

Needs: impl, utest
