from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional


@dataclass
class Column:
    name: str
    type: str


class PartialResultWarning(UserWarning):
    """The server returned only part of a query's rows."""


class IncompleteResultError(Exception):
    """A result required to be complete is partial, or cannot be shown to be complete."""

    def __init__(self, message: str, result: "QueryResult") -> None:
        super().__init__(message)
        self.result = result


@dataclass
class QueryResult:
    """Result of a SQL query execution.

    ``row_count`` counts the rows returned, not the rows the query matched. ``truncated``
    says whether rows were left out; it is ``None`` when the server did not report it.
    ``total_rows_before_truncation`` is normally ``None`` for a truncated result, because
    the server stops reading at its limit; run a ``COUNT(*)`` when you need the total.
    """

    columns: List[Column]
    rows: List[List[Any]]
    row_count: int
    datasource_id: str
    execution_time_ms: int
    api_version: str
    truncated: Optional[bool] = None
    truncation_reason: Optional[str] = None
    total_rows_before_truncation: Optional[int] = None
    #: The response metadata as received, including fields this version does not know.
    meta: Dict[str, Any] = field(default_factory=dict, repr=False)

    def require_complete(self) -> "QueryResult":
        """Return this result, or raise :class:`IncompleteResultError` if it may be partial.

        Example::

            rows = ds.query(sql).require_complete().rows
        """
        if self.truncated is False:
            return self
        if self.truncated is None:
            message = "The server did not report whether this result is complete."
        else:
            message = partial_result_message(self.row_count, self.truncation_reason)
        raise IncompleteResultError(message, self)

    def to_dataframe(self) -> Any:
        """Convert the result to a pandas DataFrame.

        Requires the ``pandas`` extra: ``pip install gluondb[pandas]``
        """
        try:
            import pandas as pd  # type: ignore[import-untyped]
        except ImportError:
            raise ImportError(
                "pandas is required for to_dataframe(). "
                "Install it with: pip install gluondb[pandas]"
            )
        col_names = [c.name for c in self.columns]
        return pd.DataFrame(self.rows, columns=col_names)


def partial_result_message(row_count: int, reason: Optional[str]) -> str:
    limit = f"its {reason} limit" if reason else "a server limit"
    return (
        f"The result is partial: the server returned {row_count} rows and stopped at "
        f"{limit}. Aggregate, filter or page the query to read the rest."
    )


@dataclass
class Project:
    id: str
    name: str
    created_at: str


@dataclass
class Datasource:
    id: str
    name: str
    db_type: str
    created_at: str


@dataclass
class ApiMeta:
    api_version: str
    extra: Dict[str, Any] = field(default_factory=dict)
