import { IncompleteResultError, requireComplete } from "../src/index.js";
import type { DashboardPreviewResult, QueryResponse } from "../src/index.js";

declare const response: QueryResponse;
declare const preview: DashboardPreviewResult;

// Optional: an older server may not report any of them.
const truncated: boolean | undefined = response.meta.truncated;
const reason: string | undefined = response.meta.truncation_reason;
const total: number | undefined = response.meta.total_rows_before_truncation;
// @ts-expect-error completeness may be unknown, so it is not a plain boolean
const assumed: boolean = response.meta.truncated;

// The check keeps the type it was given.
const checked: QueryResponse = requireComplete(response);
const checkedPreview: DashboardPreviewResult = requireComplete(preview);

const error = new IncompleteResultError("partial", response);
const original: QueryResponse = error.response;

void [truncated, reason, total, assumed, checked, checkedPreview, original];
