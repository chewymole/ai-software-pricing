"""Build public tables from the same static JSON used by BestAIpacks readers."""
import csv
import json
import re
import sys
from datetime import date
from pathlib import Path
from urllib.request import urlopen

import pyarrow as pa
import pyarrow.parquet as pq

URL = "https://bestaipacks.com/pricing-data.json"
FIELDS = {
    "catalog": "slug name model listed_price vendor_url review_url",
    "annual": "slug name unit monthly_usd_cents annual_usd_cents checked source",
    "history": "slug recorded previous_monthly_usd_cents new_monthly_usd_cents",
}


def validate(data):
    if data["version"] != 1:
        raise ValueError("Unexpected feed version")
    catalog = set()
    for name, fields in FIELDS.items():
        rows = data[name]
        if not rows or not isinstance(rows, list):
            raise ValueError(f"Empty or invalid {name}")
        seen = set()
        for row in rows:
            slug = row["slug"]
            if set(row) != set(fields.split()) or not re.fullmatch("[a-z0-9-]+", slug):
                raise ValueError(f"Bad schema or slug in {name}")
            if name != "history" and slug in seen:
                raise ValueError(f"Duplicate {slug}")
            seen.add(slug)
            for key, value in row.items():
                if key.endswith("_cents"):
                    if type(value) is not int or value < 0:
                        raise ValueError(f"Invalid cents for {slug}")
                elif key == "listed_price" and value is None:
                    continue
                elif not isinstance(value, str) or not value.strip() or value.strip()[0] in "=+-@":
                    raise ValueError(f"Invalid text for {slug} {key}")
                elif key in ("source", "vendor_url") and not value.startswith("https://"):
                    raise ValueError(f"Invalid URL for {slug}")
                elif key in ("checked", "recorded"):
                    date.fromisoformat(value)
            if name == "catalog":
                if row["review_url"] != f"https://bestaipacks.com/tool/{slug}-review":
                    raise ValueError("Unexpected review URL")
                catalog.add(slug)
            if name == "annual":
                if slug not in catalog or not 0 < row["annual_usd_cents"] < row["monthly_usd_cents"] * 12:
                    raise ValueError(f"Invalid comparison for {slug}")
            if name == "history" and row["previous_monthly_usd_cents"] == row["new_monthly_usd_cents"]:
                raise ValueError(f"Unchanged price for {slug}")


def export(data):
    validate(data)
    out = Path("data")
    out.mkdir(exist_ok=True)
    for name, fields in FIELDS.items():
        rows = [{k: r[k] for k in fields.split()} for r in data[name]]
        (out / f"{name}.json").write_text(json.dumps(rows, indent=2, ensure_ascii=False) + "\n",
                                            encoding="utf-8", newline="\n")
        with (out / f"{name}.csv").open("w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=fields.split(), lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)
        table = pa.Table.from_pylist(rows)
        path = out / f"{name}.parquet"
        pq.write_table(table, path)
        if pq.read_table(path).to_pylist() != rows:
            raise ValueError("Parquet mismatch")
        print(name, len(rows))


if __name__ == "__main__":
    if len(sys.argv) == 2:
        export(json.loads(Path(sys.argv[1]).read_bytes()))
    else:
        with urlopen(URL, timeout=45) as response:
            export(json.load(response))
