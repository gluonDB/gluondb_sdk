import assert from "node:assert/strict";
import { test } from "node:test";
import { GluonDB, IncompleteResultError, requireComplete } from "../dist/index.js";

async function query(rows, meta) {
  const original = globalThis.fetch;
  globalThis.fetch = async () =>
    new Response(
      JSON.stringify({
        data: { columns: [{ name: "n", type_name: "INT4" }], rows, row_count: rows.length },
        meta: { api_version: "v1", datasource_id: "ds-1", execution_time_ms: 3, ...meta },
      }),
    );
  try {
    return await new GluonDB({ apiKey: "gluon_test" }).datasource("ds-1").query("SELECT n");
  } finally {
    globalThis.fetch = original;
  }
}

test("a complete result passes through unchanged", async () => {
  const response = await query([[1]], { truncated: false, total_rows_before_truncation: 1 });
  assert.equal(requireComplete(response), response);
  assert.equal(response.meta.total_rows_before_truncation, 1);
});

test("an empty result can be complete", async () => {
  const response = await query([], { truncated: false });
  assert.deepEqual(requireComplete(response).data.rows, []);
});

test("a partial result is refused and stays readable on the error", async () => {
  for (const [rows, reason] of [
    [[[1]], "max_rows"],
    [[], "max_bytes"],
  ]) {
    const response = await query(rows, { truncated: true, truncation_reason: reason });
    assert.equal(response.meta.truncated, true);
    assert.throws(
      () => requireComplete(response),
      (error) =>
        error instanceof IncompleteResultError &&
        error.name === "IncompleteResultError" &&
        error.message.includes(reason) &&
        error.response === response,
    );
  }
});

test("missing or malformed metadata is unknown, not complete", async () => {
  for (const meta of [{}, { truncated: null }, { truncated: "no" }]) {
    const response = await query([[1]], meta);
    assert.throws(() => requireComplete(response), /did not report/);
  }
});

test("unknown metadata is preserved", async () => {
  const response = await query([[1]], { truncated: false, from_the_future: [1] });
  assert.deepEqual(response.meta.from_the_future, [1]);
});
