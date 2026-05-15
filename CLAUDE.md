# tap-unleashed

Singer tap for the [Unleashed Software](https://apidocs.unleashedsoftware.com/) inventory API, built on the Meltano SDK (`singer-sdk ^0.4.4`).

## Layout

- `tap_unleashed/tap.py` — `TapUnleashed` entrypoint; declares config schema (`start_date`, `api-auth-id`, `api-auth-signature`) and registers stream classes.
- `tap_unleashed/client.py` — `UnleashedStream` base class. Owns HMAC auth, pagination, datetime coercion. All streams inherit from this.
- `tap_unleashed/streams.py` — concrete streams: `ProductsStream`, `SalesOrdersStream`, `StockOnHandStream`, `SuppliersStream`, `PurchaseOrdersStream`. Each declares schema, `path`, `primary_keys`, and `replication_key`. Inline `th.PropertiesList(...)` schemas — no JSON schema files.
- `meltano.yml` — Meltano plugin config; `target-jsonl` is the default loader for local testing.

## Unleashed API quirks (read before changing `client.py`)

**HMAC signature must match the actual query string.** Unleashed signs everything after `?` (no leading `?`, empty string when no params) with HMAC-SHA256 using `api-auth-signature` as the key, base64-encoded. **Any mismatch returns 403.** This is why `get_url_params` stashes `self._signed_query_string = urlencode(params)` and `http_headers` reads it — they MUST stay in sync.

Call order we rely on (singer-sdk 0.4.4 `prepare_request`): `get_url` → `get_url_params` → `prepare_request_payload` → `http_headers`. The stash works because `get_url_params` runs before `http_headers`. Don't reorder.

**Pagination is path-based, not query-param-based.** Unleashed uses `/Resource/Page/N` in the URL path, so page number never appears in the signed query string. `get_url_params` mutates `self.path` to append `/Page/N`. `get_next_page_token` reads `Pagination.NumberOfPages` from the response body.

**Date filter format.** `modifiedSince`, `startDate`, `endDate` all take `YYYY-MM-DD` in UTC. `modifiedSince` filters by created/edited timestamp; the other two filter by order date. We use `modifiedSince` for incremental replication.

**Unleashed datetime fields come back as `/Date(milliseconds)/`.** `to_datetime` / `get_datetime_keys` in `client.py` walks the schema, finds `date-time` fields (including nested in arrays/objects), and converts to ISO 8601. `post_process` applies this to every row.

## Running locally

Use `uv` (project preference) or poetry:

```bash
uv run tap-unleashed --config config.json --catalog catalog.json
uv run tap-unleashed --config config.json --discover > catalog.json
```

`config.json` needs `api-auth-id`, `api-auth-signature`, `start_date`.

## Common gotchas

- Adding a new query param? Make sure it flows through `params` in `get_url_params` — the stash + sign happens automatically via `urlencode(params)`. Don't add params anywhere else.
- Adding a new stream? Inherit from `UnleashedStream`, set `records_jsonpath = "$.Items[*]"` (default in base is `$[*]`, but Unleashed wraps records in `Items`), set `path`, `primary_keys`, `replication_key = "LastModifiedOn"` for incremental.
- `get_starting_time` is `@cached` per stream — returns bookmark when running incremental, otherwise the configured `start_date`.
- `replication_key = None` streams (e.g. Suppliers) won't send `modifiedSince` and will sign an empty query string — this is correct.
