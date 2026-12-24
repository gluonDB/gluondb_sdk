/** A response required to be complete is partial, or cannot be shown to be complete. */
export class IncompleteResultError extends Error {
    response;
    constructor(message, response) {
        super(message);
        this.name = "IncompleteResultError";
        this.response = response;
    }
}
/**
 * Return `response`, or throw `IncompleteResultError` if rows are missing or the server
 * did not say.
 *
 * @example
 * const { data } = requireComplete(await pg.query("SELECT ..."));
 */
export function requireComplete(response) {
    const { truncated, truncation_reason: reason } = response.meta;
    if (truncated === false)
        return response;
    throw new IncompleteResultError(truncated === true
        ? `The result is partial: the server stopped at ${reason ? `its ${reason} limit` : "a server limit"}. Aggregate, filter or page the query to read the rest.`
        : "The server did not report whether this result is complete.", response);
}
//# sourceMappingURL=completeness.js.map