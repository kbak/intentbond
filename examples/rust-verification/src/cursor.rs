#![cfg_attr(verus_keep_ghost, feature(proc_macro_hygiene))]

#[cfg(verus_keep_ghost)]
use vstd::prelude::*;

// [impl->req~cursor-admission~1]
// [proof~cursor-admission~1->req~cursor-admission~1] ib-verus cursor::admitted
#[cfg_attr(verus_keep_ghost, verus_spec(allowed => ensures
    allowed == (row_project == requested_project && match after {
        None => true,
        Some(cursor) => row_id > cursor,
    })
))]
pub fn admitted(row_project: u64, requested_project: u64, row_id: u64, after: Option<u64>) -> bool {
    if row_project != requested_project {
        return false;
    }
    match after {
        None => true,
        Some(cursor) => cursor < row_id,
    }
}
