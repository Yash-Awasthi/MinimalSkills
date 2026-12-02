# pipelines

Load for ingestion, cleaning, dbt and SQL transformations, backfills, quality checks and notebooks.

## ingest and inspect

```python
df = pd.read_parquet("raw/invoices.parquet")
df = df.convert_dtypes()                      # nullable ints and strings instead of float with NaN
print(df.shape, df.dtypes.to_dict())
print(df.isna().mean().sort_values(ascending=False).head(10))
print(df["invoice_id"].is_unique, df["created_at"].min(), df["created_at"].max())
print(df.sample(10, random_state=0))
```

- Check the pandas major version before trusting remembered behavior. Verified on pandas 3.0.6: text columns default to a dedicated `str` dtype instead of `object` (missing values still display as `nan`); copy-on-write is the rule, so writing to a derived object never changes its parent; and chained assignment such as `df[df.a > 1]["b"] = 0` **silently does nothing** to `df` (only a `ChainedAssignmentError` warning is emitted), whereas `df.loc[df.a > 1, "b"] = 0` works. Code written for older pandas that relied on chained assignment fails without raising, so treat that warning as an error in tests (`-W error::pandas.errors.ChainedAssignmentError` or `warnings.simplefilter("error")`).
- Prefer columnar formats (Parquet) over CSV past a few MB; types survive. Specify dtypes and parse dates explicitly when reading CSV.
- Watch silent coercions: integers promoted to floats by missing values (a key changes), IDs read as numbers (leading zeros lost), timezone-naive timestamps, mixed encodings.
- Record row count and checksum of the raw file, source and pull date, before any transform.
- Right tool for the size: pandas is fine for data that fits comfortably in memory; DuckDB or Polars (lazy) for larger-than-comfortable or SQL-shaped work on files; a warehouse or Spark when the data lives there or is truly large. Do not move data you can query in place.
- Warehouse cost matters: select only needed columns, filter on partition columns, dry-run or `EXPLAIN` large queries, and avoid `select *` on wide tables.

## transformation hygiene

- One step, one table or function, typed, testable. Name the grain of every table in its docs.
- Join discipline: know the cardinality (one-to-one, one-to-many) before joining and say so in the code (`merge(..., validate="many_to_one")` raises `MergeError` when the right side is not unique; measured in worked-example.md, where one duplicated address row turned 3 orders into 5 and inflated revenue by 57%); assert row counts afterward. Never join on floats; beware many-to-many fan-out and NULL keys (NULL does not equal NULL).
- Prefer vectorized or set-based operations to row-wise `apply`. Use window functions for "latest per key" and running aggregates.
- Time: store UTC, keep the original timezone if it matters, define "day" explicitly, and watch daylight-saving and late-arriving data.
- Money as integer minor units or decimal types, never float.
- Deduplicate on an explicit rule (latest by updated_at per key), documented, never "drop_duplicates and hope".

## dbt

```sql
{{ config(materialized='incremental', unique_key='invoice_id', on_schema_change='append_new_columns') }}

select invoice_id, owner_id, amount_cents, updated_at
from {{ ref('stg_invoices') }}
{% if is_incremental() %}
where updated_at > (select coalesce(max(updated_at), '1970-01-01') from {{ this }}) - interval '3 days'
{% endif %}
```

- An incremental model needs a lookback window for late-arriving rows and a merge key; periodically full-refresh or reconcile, because incrementals drift.
- Layers: staging (rename, cast, one source), intermediate (joins and logic), marts (business entities and facts). Reference upstream with `ref`/`source`, never hard-coded names.
- Tests in `schema.yml` (the key is `data_tests` in recent versions, `tests` in older): `unique` and `not_null` on keys, `relationships` for foreign keys, `accepted_values` for enums, source `freshness`, plus custom tests for business rules (balances, totals reconcile).
- Use model contracts or constraints for public marts so a breaking schema change fails the build.

```bash
dbt build --select +fct_invoice     # run and test the model and its parents
dbt test --select fct_invoice
```

## backfills

Same code path as the daily run; a separate backfill script drifts within a month. Make runs idempotent (delete-and-insert by partition, or merge on the key). Run in batches with checkpoints and a cost estimate; one huge transaction locks tables and a full-table scan costs real money. Validate the backfilled output against the source before swapping.

## quality checks

Validate at ingest: schema (names, types), ranges and allowed values, key uniqueness, referential integrity, null rates on critical fields, freshness, and volume against expectations. Tools: dbt tests, Great Expectations, Pandera, or plain assertions.

| signal | how to set the threshold |
| --- | --- |
| volume change | from history (percent change against the same weekday); alert first, block once calibrated |
| null rate in a key | zero tolerance for keys; for other fields, the historical band |
| duplicate rate on a unique key | zero |
| freshness lag | a multiple of the schedule |
| schema change (dropped or retyped column) | block the deploy |

Fixed thresholds copied from a blog post are guesses; derive them from the data and revisit. A failed check names the column, the count and the first bad value so someone can act. Every dataset has an owner.

## lineage and contracts

Know what depends on what. A column rename is a breaking change for every downstream model, dashboard and export. Version public tables; downstream reads a version or a contract, not "latest".

## notebooks

For exploration. Restart and run all before sharing; no hidden state; no secrets or tokens in cells or outputs; clear outputs containing personal data. Extract reusable logic into a module with a test once a notebook is long, shared or scheduled. Parameterize and schedule notebooks only through a tool built for it.

## visualization

One message per chart. Label axes with units, start bars at zero, avoid dual axes and 3D, order categories meaningfully, show uncertainty (intervals, sample size), and do not truncate or smooth to create a story. A chart that needs a paragraph to be understood is a table.

## sources

- Behavior of pandas 3.0.6 (string dtype, copy-on-write, chained assignment) was tested directly for this skill; re-test on the version you use.
