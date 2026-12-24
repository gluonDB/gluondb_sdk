# GluonDB Python SDK

Official Python SDK for the GluonDB public API.

## Install

```bash
pip install gluondb
```

## Dashboard authoring

Give the API key **Dashboard drafter** permissions in GluonDB and explicitly
select its dashboard projects and datasource/schema access. Selected projects
permit reading saved SQL and text. Query execution remains separately scoped;
removing query capability also disables previews. API keys cannot publish,
share, archive, restore or delete dashboards: open `dashboard.editor_url` to
review and publish as a signed-in user.

```python
dashboard = gluon.dashboards.create(project_id=project_id, name="Revenue")

dashboard.operations.put(
    "revenue_by_day",
    {
        "datasource_id": datasource_id,
        "sql": "SELECT order_date AS day, SUM(total) AS revenue FROM orders GROUP BY 1",
        "parameters": {},
        "result_schema": {
            "columns": [
                {"name": "day", "type": "date"},
                {"name": "revenue", "type": "numeric"},
            ]
        },
    },
)
dashboard.blocks.add(
    {
        "id": "revenue",
        "type": "line_chart",
        "operation": "revenue_by_day",
        "position": {"x": 0, "y": 0, "w": 8, "h": 5},
        "mapping": {"x": "day", "y": ["revenue"]},
    }
)
print("Open draft in GluonDB:", dashboard.editor_url)
```

`gluon.dashboards.list(project_id=None)` returns the dashboards the key can
reach, and `gluon.dashboards.get_draft(id)` reopens one. `AsyncGluonDB` exposes
the same action set with awaitable methods.

The handle sends its current draft hash (`If-Match`) and draft version
(`If-Draft-Version`) with every mutation and updates both only after success.
Every document or operation edit advances the version. On a 412,
`DashboardConflictError` carries `current_hash` or `current_draft_version`; the
SDK never retries a mutation automatically. Call `dashboard.refresh()` and
explicitly rebase your intended change. Saving an operation neither executes
its SQL nor certifies access. Generated `TypedDict` models provide editor
and type-checker guidance while validation and authorization remain
server-owned.

## Quick Start

```python
from gluondb import GluonDB

gluon = GluonDB(api_key="gluon_...")
pg = gluon.datasource("your-datasource-id")

result = pg.query("SELECT * FROM users LIMIT 10")
print(result.rows)
```

## Partial results

Not in the published 0.1.0; available from the next release.

The server returns at most 5,000 rows or 5 MiB per query. A cut result emits
`PartialResultWarning`. In a job that must not save partial data, require a complete
result:

```python
rows = pg.query("SELECT * FROM daily_sales").require_complete().rows
```

`require_complete()` returns the result, or raises `IncompleteResultError` (with the
result on `.result`) when rows are missing or the server did not say.

`result.truncated` is `True`, `False`, or `None` when the server did not report it, and
`result.truncation_reason` is `max_rows` or `max_bytes`. `result.row_count`
is the number of rows returned, not the number the query matched. The total is
normally **absent** when a result was cut, because the server stops reading at its
limit; run a separate `COUNT(*)` when you need it.
`result.meta` holds the full response metadata.

## Optional pandas integration

```bash
pip install "gluondb[pandas]"
```

## Configuration

- `api_key` (required): GluonDB API key.
- `base_url` (default: `https://api.gluondb.com`): API base URL.
- `api_version` (default: `v1`): API version segment.
- `timeout` (default: `30.0`): HTTP timeout in seconds.

## License

Apache-2.0
