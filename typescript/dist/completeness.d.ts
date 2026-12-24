/** Any response whose metadata can say that rows were left out. */
export interface CompletenessReport {
    meta: {
        truncated?: boolean;
        truncation_reason?: string;
    };
}
/** A response required to be complete is partial, or cannot be shown to be complete. */
export declare class IncompleteResultError<T extends CompletenessReport = CompletenessReport> extends Error {
    readonly response: T;
    constructor(message: string, response: T);
}
/**
 * Return `response`, or throw `IncompleteResultError` if rows are missing or the server
 * did not say.
 *
 * @example
 * const { data } = requireComplete(await pg.query("SELECT ..."));
 */
export declare function requireComplete<T extends CompletenessReport>(response: T): T;
//# sourceMappingURL=completeness.d.ts.map