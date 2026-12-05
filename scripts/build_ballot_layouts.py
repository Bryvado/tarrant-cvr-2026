"""Rebuild ballot sheet layouts from the CVR parts.

Each *_votes.parquet lists a sheet's contests in the order they were printed,
so a layout is the ordered list of contest codes on one sheet number.
Run from the repository root: python scripts/build_ballot_layouts.py
"""
import glob
import pandas as pd
import pyarrow.parquet as pq

P = "data/parts"
OUT = "data/layouts"
names = pd.read_parquet(f"{P}/cvr_dims.parquet").drop_duplicates("contest_code").set_index("contest_code").contest_name

rows = []
for f in sorted(glob.glob(f"{P}/*_votes.parquet")):
    src = f.split("/")[-1].split("_")[0]
    v = pq.read_table(f, columns=["sheet_id", "contest_code", "value"]).to_pandas()
    v["voted"] = v.value == 1
    c = v.groupby(["sheet_id", "contest_code"], sort=False).voted.max().reset_index()  # keeps file (printed) order
    g = c.groupby("sheet_id", sort=False)
    seq = g.contest_code.apply(lambda x: ",".join(map(str, x))).rename("seq")
    marks = g.voted.apply(lambda x: "".join("1" if b else "0" for b in x)).rename("marks")
    sh = pq.read_table(f.replace("_votes", "_sheets"), columns=["sheet_id", "sheet_number", "precinct_split", "precinct"]).to_pandas()
    rows.append(pd.concat([seq, marks], axis=1).reset_index().merge(sh, on="sheet_id").assign(source=src))
S = pd.concat(rows, ignore_index=True)

L = (S.groupby(["sheet_number", "seq"])
       .agg(sheets=("sheet_id", "size"),
            precinct_splits=("precinct_split", lambda x: " ".join(sorted(x.unique()))),
            precincts=("precinct", "nunique"))
       .reset_index()
       .sort_values(["sheet_number", "sheets"], ascending=[True, False]))
L.insert(0, "layout", [f"L{i:03d}" for i in range(1, len(L) + 1)])
L["n_contests"] = L.seq.str.count(",") + 1
L["contests_in_order"] = L.seq.apply(lambda s: " | ".join(names.get(int(k), k) for k in s.split(",")))
L = L.rename(columns={"seq": "contest_codes"})
L.to_csv(f"{OUT}/ballot_layouts.csv", index=False)

S = S.merge(L[["layout", "sheet_number", "contest_codes"]], left_on=["sheet_number", "seq"], right_on=["sheet_number", "contest_codes"])
S[["source", "sheet_id", "sheet_number", "layout", "marks"]].to_parquet(f"{OUT}/sheet_layouts.parquet", index=False)
print(len(L), "layouts;", len(S), "sheets")
