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

## notebooks

The Colab notebook holding `tarrant_cvr_build.py`, `tarrant_cvr_splitting.py`
and `tarrant_cvr_publish.py`.
