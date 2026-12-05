# Tarrant County CVRs, Nov. 3, 2026 general election

Cast vote records released by Tarrant County Elections under public information
request EL-2026-556, parsed from the Hart Verity XML exports into Parquet.

## data/parts

One set of tables per export: ABS (mail), EV1-EV3 (early voting), ED (Election Day).

- `*_sheets.parquet`: one row per ballot sheet (826,450 total) with vote mode,
  precinct split, sheet number and blank flag.
- `*_votes.parquet`: one row per sheet, contest and selected option. A contest
  with no selection has `option_code` -1 and its undervote count.
- `*_writeins.parquet`: write-in records.
- `cvr_dims.parquet`: contest and option names for the integer codes, which are
  shared across all five exports.

A valid vote is a row with `value == 1` and `overvotes == 0`.

Records are per sheet, not per voter. A multi-sheet ballot appears as separate
sheets that cannot be linked to each other.

## data/splitting

Ticket-splitting outputs: a sheet-by-contest party matrix and contest-level
crossover rates. Party is inferred from co-voting with the U.S. Senate race;
it is not recorded in the source data.

## data/layouts

Ballot sheet layouts rebuilt from the parts by `scripts/build_ballot_layouts.py`.
The votes tables list each sheet's contests in printed order, so a layout is the
ordered list of contest codes on one sheet number.

- `ballot_layouts.csv`: one row per layout (302: 230 on sheet 1, 69 on sheet 2,
  3 on sheet 3) with contest codes and names in printed order, sheet count and
  the precinct splits that use it.
- `sheet_layouts.parquet`: one row per sheet with its `layout` and `marks`, a
  string of 1s and 0s for whether each contest was marked, in printed order.
  Join to the parts on `source` and `sheet_id`.
