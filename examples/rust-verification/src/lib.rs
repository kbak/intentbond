mod cursor;

// [impl->req~page-filter~1]
pub fn page(rows: &[(u64, u64)], project: u64, after: Option<u64>) -> Vec<u64> {
    rows.iter()
        .filter(|(row_project, row_id)| cursor::admitted(*row_project, project, *row_id, after))
        .map(|(_, row_id)| *row_id)
        .collect()
}

#[cfg(test)]
mod tests {
    use super::*;

    // [utest~cursor-boundaries~1->req~cursor-admission~1] ib-cargo cursor-example tests::cursor_boundaries
    #[test]
    fn cursor_boundaries() {
        assert!(cursor::admitted(7, 7, 0, None));
        assert!(!cursor::admitted(8, 7, u64::MAX, None));
        assert!(!cursor::admitted(7, 7, 0, Some(0)));
        assert!(cursor::admitted(7, 7, 1, Some(0)));
        assert!(!cursor::admitted(7, 7, 3, Some(4)));
        assert!(cursor::admitted(7, 7, u64::MAX, Some(u64::MAX - 1)));
        assert!(!cursor::admitted(7, 7, u64::MAX, Some(u64::MAX)));
        assert!(!cursor::admitted(8, 7, 9, Some(4)));
    }

    // [utest~page-filter~1->req~page-filter~1] ib-cargo cursor-example tests::page_filter
    #[test]
    fn page_filter() {
        let rows = [
            (7, 0),
            (8, 5),
            (7, 4),
            (7, 5),
            (7, 5),
            (7, 2),
            (7, u64::MAX),
        ];
        assert_eq!(page(&rows, 7, Some(4)), vec![5, 5, u64::MAX]);
        assert_eq!(page(&rows, 7, None), vec![0, 4, 5, 5, 2, u64::MAX]);
        assert_eq!(page(&rows, 7, Some(u64::MAX)), Vec::<u64>::new());
        assert_eq!(page(&[], 7, None), Vec::<u64>::new());
    }
}
