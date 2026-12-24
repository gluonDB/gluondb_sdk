from __future__ import annotations

import asyncio
import json
import warnings
from typing import Any, Dict, List, Optional

import httpx
import pytest

from gluondb import (
    AsyncGluonDB,
    GluonDB,
    IncompleteResultError,
    PartialResultWarning,
    QueryResult,
)


def body(
    rows: List[List[Any]], meta: Optional[Dict[str, Any]] = None
) -> Dict[str, Any]:
    response: Dict[str, Any] = {
        "data": {
            "columns": [{"name": "n", "type_name": "INT4"}],
            "rows": rows,
            "row_count": len(rows),
        }
    }
    if meta is not None:
        response["meta"] = {"api_version": "v1", "execution_time_ms": 3, **meta}
    return response


def run_query(mode: str, response: Dict[str, Any]) -> QueryResult:
    """Run one query through the public sync or async client over a mock transport."""

    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.path == "/v1/query"
        assert json.loads(request.content) == {
            "datasource_id": "ds-1",
            "query": "SELECT n",
        }
        return httpx.Response(200, json=response)

    transport = httpx.MockTransport(handler)
    if mode == "sync":
        gluon = GluonDB(api_key="gluon_test")
        gluon._client._client = httpx.Client(
            transport=transport, base_url=gluon._client._base_url
        )
        return gluon.datasource("ds-1").query("SELECT n")

    async def run() -> QueryResult:
        gluon = AsyncGluonDB(api_key="gluon_test")
        gluon._client._client = httpx.AsyncClient(
            transport=transport, base_url=gluon._client._base_url
        )
        return await gluon.datasource("ds-1").query("SELECT n")

    return asyncio.run(run())


both = pytest.mark.parametrize("mode", ["sync", "async"])


@both
def test_a_partial_result_warns_and_can_be_refused(mode: str) -> None:
    response = body([[1]], {"truncated": True, "truncation_reason": "max_rows"})
    with pytest.warns(PartialResultWarning, match="returned 1 rows.*max_rows") as seen:
        result = run_query(mode, response)

    # The warning has to lead to the caller's code, not to the SDK's.
    assert [warning.filename for warning in seen] == [__file__]
    assert result.truncated is True
    assert result.truncation_reason == "max_rows"
    assert result.total_rows_before_truncation is None
    assert result.rows == [[1]]
    with pytest.raises(IncompleteResultError, match="max_rows") as raised:
        result.require_complete()
    assert raised.value.result is result


@both
def test_a_complete_result_passes_through_without_a_warning(mode: str) -> None:
    response = body([[1], [2]], {"truncated": False, "total_rows_before_truncation": 2})
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        result = run_query(mode, response)

    assert result.truncated is False
    assert result.total_rows_before_truncation == 2
    assert result.require_complete() is result


@both
def test_an_empty_result_can_be_complete(mode: str) -> None:
    result = run_query(mode, body([], {"truncated": False}))
    assert result.require_complete().rows == []


@both
def test_a_first_row_over_the_byte_limit_is_not_an_empty_result(mode: str) -> None:
    response = body([], {"truncated": True, "truncation_reason": "max_bytes"})
    with pytest.warns(PartialResultWarning, match="returned 0 rows.*max_bytes"):
        result = run_query(mode, response)
    with pytest.raises(IncompleteResultError):
        result.require_complete()


@both
@pytest.mark.parametrize("meta", [None, {}, {"truncated": None}, {"truncated": "no"}])
def test_missing_or_malformed_metadata_is_unknown_not_complete(
    mode: str, meta: Optional[Dict[str, Any]]
) -> None:
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        result = run_query(mode, body([[1]], meta))
    assert result.truncated is None
    with pytest.raises(IncompleteResultError, match="did not report"):
        result.require_complete()


@both
def test_unknown_metadata_is_preserved(mode: str) -> None:
    result = run_query(mode, body([[1]], {"truncated": False, "from_the_future": [1]}))
    assert result.meta["from_the_future"] == [1]


def test_results_built_without_the_new_fields_still_work() -> None:
    result = QueryResult(
        columns=[],
        rows=[],
        row_count=0,
        datasource_id="ds-1",
        execution_time_ms=1,
        api_version="v1",
    )
    assert result.truncated is None
    assert result.meta == {}
