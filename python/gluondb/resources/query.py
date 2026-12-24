"""Query helpers shared by BoundDatasource and AsyncBoundDatasource."""

from __future__ import annotations

import warnings
from typing import Any, Dict, Optional

from ..types import (
    Column,
    PartialResultWarning,
    QueryResult,
    partial_result_message,
)


def _parse_result(data: Dict[str, Any]) -> QueryResult:
    raw_data = data["data"]
    meta = data.get("meta", {})
    columns = [
        Column(name=c.get("name", ""), type=c.get("type", c.get("type_name", "")))
        for c in raw_data.get("columns", [])
    ]
    # Anything but a real boolean leaves completeness unknown, never assumed.
    truncated = meta.get("truncated")
    result = QueryResult(
        columns=columns,
        rows=raw_data.get("rows", []),
        row_count=raw_data.get("row_count", 0),
        datasource_id=meta.get("datasource_id", ""),
        execution_time_ms=meta.get("execution_time_ms", 0),
        api_version=meta.get("api_version", ""),
        truncated=truncated if isinstance(truncated, bool) else None,
        truncation_reason=meta.get("truncation_reason"),
        total_rows_before_truncation=meta.get("total_rows_before_truncation"),
        meta=dict(meta),
    )
    if result.truncated:
        # Level 3 is whoever called `query()`, which is the only caller of this helper.
        warnings.warn(
            partial_result_message(result.row_count, result.truncation_reason),
            PartialResultWarning,
            stacklevel=3,
        )
    return result


def _build_body(
    sql: str,
    datasource_id: Optional[str],
    project_id: Optional[str],
    datasource: Optional[str],
) -> Dict[str, Any]:
    if datasource_id:
        return {"datasource_id": datasource_id, "query": sql}
    if project_id and datasource:
        return {
            "project_id": project_id,
            "datasource_name": datasource,
            "query": sql,
        }
    raise ValueError(
        "Provide datasource_id, or project_id + datasource"
    )
