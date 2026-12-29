"""Automated cleaning, validation and logging for the Superstore dataset.

Usage: python clean_data.py [input_csv] [output_dir]
"""
import sys
from pathlib import Path

import pandas as pd

BASE = Path(__file__).parent
TEXT_REQUIRED = ["Order ID", "Customer ID", "Customer Name", "City", "State",
                 "Product ID", "Product Name", "Sub-Category", "Country"]
ALLOWED = {
    "Ship Mode": {"Standard Class", "Second Class", "First Class", "Same Day"},
    "Segment": {"Consumer", "Corporate", "Home Office"},
    "Region": {"West", "East", "Central", "South"},
    "Category": {"Furniture", "Office Supplies", "Technology"},
}
NUMERIC = ["Row ID", "Sales", "Quantity", "Discount", "Profit"]
log = []


def note(step, count, detail=""):
    log.append({"step": step, "rows_affected": int(count), "detail": detail})


def split_tables(raw):
    """The CSV holds three tables: orders, then people, then returns."""
    first = raw["Row ID"]
    p = raw.index[first == "Person"]
    r = raw.index[first == "Returned"]
    if len(p) != 1 or len(r) != 1 or p[0] > r[0]:
        sys.exit("Unexpected file layout: 'Person'/'Returned' header rows not found.")
    orders = raw.loc[: p[0] - 1].copy()
    people = raw.loc[p[0] + 1 : r[0] - 1, ["Row ID", "Order ID"]]
    returns = raw.loc[r[0] + 1 :, ["Row ID", "Order ID"]]
    people.columns = ["Person", "Region"]
    returns.columns = ["Returned", "Order ID"]
    note("split: order rows", len(orders))
    note("split: manager rows", len(people))
    note("split: return rows", len(returns))
    note("split: embedded header rows removed", 2)
    return orders, people, returns


def to_number(series):
    """Strip currency symbols and thousands separators, then convert."""
    return pd.to_numeric(series.str.replace(r"[$,\s]", "", regex=True), errors="coerce")


def clean_orders(df):
    df = df.apply(lambda s: s.str.strip())
    for col in NUMERIC:
        df[col] = to_number(df[col])
    for col in ["Order Date", "Ship Date"]:
        df[col] = pd.to_datetime(df[col], format="%m/%d/%Y", errors="coerce")

    short = df["Postal Code"].str.len().eq(4)
    df.loc[short, "Postal Code"] = "0" + df.loc[short, "Postal Code"]
    note("postal code: leading zero restored", short.sum())
    note("postal code: missing, left blank", df["Postal Code"].eq("").sum())

    dup = df.duplicated(subset=[c for c in df.columns if c != "Row ID"])
    note("duplicate order lines removed", dup.sum(),
         "Row ID " + ", ".join(str(int(i)) for i in df.loc[dup, "Row ID"]))
    return df[~dup]


def validate(df):
    """Return (valid rows, rejected rows with reasons)."""
    checks = {f"missing {c}": df[c].eq("") for c in TEXT_REQUIRED}
    checks |= {f"bad {c}": df[c].isna() for c in NUMERIC + ["Order Date", "Ship Date"]}
    checks |= {f"unknown {c}": ~df[c].isin(v) for c, v in ALLOWED.items()}
    checks |= {
        "duplicate Row ID": df["Row ID"].duplicated(keep=False),
        "ship date before order date": df["Ship Date"] < df["Order Date"],
        "Sales not positive": df["Sales"] <= 0,
        "Quantity not a positive whole number": (df["Quantity"] <= 0) | (df["Quantity"] % 1 > 0),
        "Discount outside 0-1": ~df["Discount"].between(0, 1),
        "bad Postal Code": ~df["Postal Code"].str.fullmatch(r"\d{5}|"),
    }
    reasons = pd.Series("", index=df.index)
    for name, failed in checks.items():
        note(f"validation: {name}", failed.sum())
        reasons[failed] += name + "; "
    bad = reasons.ne("")
    return df[~bad].copy(), df[bad].assign(Reason=reasons[bad])


def main():
    source = Path(sys.argv[1]) if len(sys.argv) > 1 else BASE / "data" / "superstore_sales.csv"
    out = Path(sys.argv[2]) if len(sys.argv) > 2 else BASE / "output"
    out.mkdir(parents=True, exist_ok=True)

    raw = pd.read_csv(source, dtype=str, keep_default_na=False)
    note("input rows", len(raw))
    orders, people, returns = split_tables(raw)

    valid, rejected = validate(clean_orders(orders))
    valid[["Row ID", "Quantity"]] = valid[["Row ID", "Quantity"]].astype(int)

    returns = returns.apply(lambda s: s.str.strip())
    before = len(returns)
    returns = returns.drop_duplicates()
    note("duplicate returns removed", before - len(returns))
    note("returns without a matching order", (~returns["Order ID"].isin(valid["Order ID"])).sum())
    valid["Returned"] = valid["Order ID"].isin(returns["Order ID"]).map({True: "Yes", False: "No"})

    valid.to_csv(out / "orders_clean.csv", index=False, date_format="%Y-%m-%d")
    returns.to_csv(out / "returns_clean.csv", index=False)
    people.to_csv(out / "managers_clean.csv", index=False)
    rejected.to_csv(out / "rejected_rows.csv", index=False, date_format="%Y-%m-%d")
    note("final clean order rows", len(valid))
    note("rejected rows", len(rejected))
    pd.DataFrame(log).to_csv(out / "validation_log.csv", index=False)
    print(pd.DataFrame(log).query("rows_affected > 0").to_string(index=False))


if __name__ == "__main__":
    main()
