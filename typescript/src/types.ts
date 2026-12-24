// ---- Configuration ----

export interface GluonDBConfig {
  apiKey: string;
  baseUrl?: string;
  apiVersion?: string;
}

// ---- API response envelope ----

export interface ApiMeta {
  api_version: string;
  [key: string]: unknown;
}

export interface ApiErrorBody {
  code: string;
  message: string;
  [key: string]: unknown;
}

export interface ApiResponse<T> {
  data: T;
  meta: ApiMeta;
}

export interface ApiErrorResponse {
  error: ApiErrorBody;
}

// ---- Query ----

export interface Column {
  name: string;
  type: string;
}

export interface QueryData {
  columns: Column[];
  rows: any[][];
  /** Rows returned, not rows the query matched. See `QueryMeta.truncated`. */
  row_count: number;
}

export interface QueryMeta extends ApiMeta {
  datasource_id: string;
  execution_time_ms: number;
  /** Whether rows were left out. Absent when the server did not report it. */
  truncated?: boolean;
  /** Which limit cut the result: `max_rows` or `max_bytes`. */
  truncation_reason?: string;
  /**
   * Normally absent when `truncated` is true, because the server stops reading at its
   * limit. Run a `COUNT(*)` when you need the total.
   */
  total_rows_before_truncation?: number;
}

export type QueryResponse = {
  data: QueryData;
  meta: QueryMeta;
};

// ---- Projects ----

export interface Project {
  id: string;
  name: string;
  created_at: string;
}

// ---- Datasources ----

export interface Datasource {
  id: string;
  name: string;
  db_type: string;
  created_at: string;
}
