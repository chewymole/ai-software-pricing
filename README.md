---
pretty_name: BestAIpacks AI Software Pricing
language:
- en
tags:
- pricing
- saas
- financial-data
- tabular
configs:
- config_name: catalog
  default: true
  data_files:
  - split: train
    path: data/catalog.parquet
- config_name: annual
  data_files:
  - split: train
    path: data/annual.parquet
- config_name: history
  data_files:
  - split: train
    path: data/history.parquet
---

# AI software pricing

Compare subscription costs, inspect the evidence for annual discounts and track changes in advertised entry prices. The [BestAIpacks pricing report](https://bestaipacks.com/ai-software-pricing-report) explains the comparisons and includes an interactive break-even calculator.

| Table | CSV | JSON | Parquet |
| --- | --- | --- | --- |
| Catalog | [CSV](data/catalog.csv) | [JSON](data/catalog.json) | [Parquet](data/catalog.parquet) |
| Published annual charges | [CSV](data/annual.csv) | [JSON](data/annual.json) | [Parquet](data/annual.parquet) |
| Monthly price edits | [CSV](data/history.csv) | [JSON](data/history.json) | [Parquet](data/history.parquet) |

Explore the [Hugging Face dataset viewer](https://huggingface.co/datasets/tgarver-gdm/ai-software-pricing) or browse the [GitHub repository](https://github.com/chewymole/ai-software-pricing). Check each host's revision date before comparing snapshots.

## How to read the data

Join on `slug`. Monetary columns ending in `_usd_cents` are integer US cents. Dates use YYYY-MM-DD. The single Hugging Face split contains all records for each table.

- **Catalog** includes the product name, pricing model, original price label, vendor link and review link. A blank listed price means no public numeric price was recorded. Never interpret blanks as zero. Labels can describe usage, seats, promotions, one-time charges or annual billing. The vendor link may lead to a homepage.
- **Annual** includes a monthly price, a published annual total, billing unit, source and check date for matching plans with positive savings. Name includes a sales channel when applicable. The report's estimates from rounded monthly equivalents are excluded. Prices can vary by region, taxes, usage and minimum seats.
- **History** includes the previous and new monthly entry prices and the date BestAIpacks recorded the edit. Both labels must be plain USD monthly amounts. Edits can reflect corrections and plan substitutions. Dates do not establish when vendors changed prices. Coverage varies over time.

## Example

Find the first whole month when paying annually costs no more than paying monthly.

```python
import json
from urllib.request import urlopen

url = "https://raw.githubusercontent.com/chewymole/ai-software-pricing/main/data/annual.json"
with urlopen(url) as f:
    for row in json.load(f):
        monthly = row["monthly_usd_cents"]
        print(row["name"], (row["annual_usd_cents"] + monthly - 1) // monthly)
```

## Updates and citation

GitHub Actions checks the [public JSON feed](https://bestaipacks.com/pricing-data.json) weekly. Refreshing the files does not reverify vendor prices. Inspect the annual check date and confirm terms before purchasing. For reproducibility, use a specific [GitHub revision](https://github.com/chewymole/ai-software-pricing/commits/main/).

Suggested citation — [BestAIpacks, AI Software Pricing](https://bestaipacks.com/ai-software-pricing-report), table name, revision and access date. Please link to the report when citing findings. Report corrections with the vendor URL and billing period in [GitHub Issues](https://github.com/chewymole/ai-software-pricing/issues).
