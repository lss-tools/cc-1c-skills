# Tools Full Reference

Complete parameter tables and response structures for all 13 tools.
Applies to both MCP (direct tool calls) and REST API (curl to `/api/<tool_name>`).

## Contents

- [get_metadata](#get_metadata)
- [execute_query](#execute_query)
- [execute_code](#execute_code)
- [get_event_log](#get_event_log)
- [get_object_by_link](#get_object_by_link)
- [get_link_of_object](#get_link_of_object)
- [find_references_to_object](#find_references_to_object)
- [get_access_rights](#get_access_rights)
- [get_bsl_syntax_help](#get_bsl_syntax_help)
- [get_screenshot](#get_screenshot)
- [submit_for_deanonymization](#submit_for_deanonymization)
- [restart_1c_session](#restart_1c_session)
- [close_1c_session](#close_1c_session)

---

## get_metadata

Explore database structure. Three modes based on parameters.

### Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `filter` | string | null | Object name for detail, or path to collection element |
| `meta_type` | string/string[] | null | Root type(s). Use `"*"` for all types |
| `name_mask` | string | null | Case-insensitive name/synonym search |
| `limit` | int | 100 | Max items (1-1000) |
| `offset` | int | 0 | Pagination offset |
| `sections` | string[] | null | Detail sections: `properties`, `forms`, `commands`, `layouts`, `predefined`, `movements`, `characteristics` |
| `extension_name` | string | null | null=main config, ""=list extensions, "Name"=extension objects |
| `attribute_mask` | string | null | Search attributes by name/synonym substring. Incompatible with `sections` |
| `types_limit` | int | 100 for a typed field | Page size for the full allowed-types list (1-200) |
| `types_offset` | int | 0 for a typed field | Pagination offset for one typed field (0-1000000) |

### Mode 1: Summary (no params)

Returns root types with counts + `configuration` info.

### Mode 2: List (meta_type and/or name_mask)

Returns `data: [{ПолноеИмя, Синоним}, ...]` with pagination fields: `truncated`, `limit`, `returned`, `count`, `offset`, `has_more`, `next_offset`.

### Mode 3: Detail (filter)

Returns full object structure: attributes, dimensions, resources, tabular sections. Add `sections` to control what's included.

`filter` supports collection element paths (singular segment names):
- `Справочник.Контрагенты.Реквизит.ИНН`
- `Документ.Реализация.ТабличнаяЧасть.Товары.Реквизит.Номенклатура`

On Toolkit v1.9.0, querying one typed field also returns `data.types` with a page
of its allowed type representations. The default page is 100. Continue with
`types_offset=data.types.next_offset` while `data.types.has_more=true`; use
`types_limit` to set a page size up to 200. Object and tabular-section structures
show at most 20 types per field; see [the REST reference](../../calling-1c-rest-api-via-curl/references/tools-full-reference.md#mode-6-paginated-types-of-one-typed-field)
for the complete contract and examples.

### Mode 4: Attribute search (attribute_mask)

Returns same list contract as Mode 2. ПолноеИмя uses singular format (Реквизит, Измерение, Ресурс) — can be passed directly to `filter` for details.

### REST API examples

```sh
# Summary
curl -sS -G --noproxy $BASE_HOST "$BASE_URL/api/get_metadata?channel=$CHANNEL"

# List documents matching mask
curl -sS -G --noproxy $BASE_HOST "$BASE_URL/api/get_metadata?channel=$CHANNEL" \
  --data-urlencode "meta_type=Документ" --data-urlencode "name_mask=реализ"

# Detail with sections
curl -sS --noproxy $BASE_HOST "$BASE_URL/api/get_metadata?channel=$CHANNEL" $J \
  -d '{"filter":"Справочник.Номенклатура","sections":["properties"]}'

# Attribute search
curl -sS --noproxy $BASE_HOST "$BASE_URL/api/get_metadata?channel=$CHANNEL" $J \
  -d '{"attribute_mask":"контраг"}'
```

---

## execute_query

Execute 1C query language queries.

### Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `query` | string | **required** | 1C query text |
| `params` | object | null | Query parameters as key-value pairs |
| `limit` | int | 100 | Max rows (1-1000) |
| `include_schema` | bool | false | Add column type schema to response |

### Response

```json
{
  "success": true,
  "data": [{"Ссылка": {"_objectRef": true, ...}, "Наименование": "..."}],
  "count": 1
}
```

Reference columns return `object_description` objects (with `_objectRef: true`).

### Explore table structure (zero rows)

```
ВЫБРАТЬ ПЕРВЫЕ 0 * ИЗ Справочник.Контрагенты
```
With `include_schema: true` — returns column types without loading data.

---

## execute_code

Execute arbitrary 1C code.

### Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `code` | string | **required** | 1C code to execute |
| `execution_context` | string | "server" | `"server"` (DB access) or `"client"` (UI functions) |

### Rules

- Assign result to `Результат` variable
- Cannot use `Процедура`/`Функция` or `Возврат`
- Query text inside code must be single line
- Dangerous keywords blocked: `Удалить`, `Delete`, `Записать`, `Write`, `УстановитьПривилегированныйРежим`, `SetPrivilegedMode`, `COMОбъект`, `COMObject`, `УдалитьФайлы`, `DeleteFiles`

### REST example

```sh
curl -sS --noproxy $BASE_HOST "$BASE_URL/api/execute_code?channel=$CHANNEL" $J \
  -d '{"code":"Результат = ТекущаяДата();"}'
```

---

## get_event_log

Read event log entries with cursor-based pagination.

### Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `start_date` | string | null | ISO 8601: `YYYY-MM-DDTHH:MM:SS` |
| `end_date` | string | null | ISO 8601 |
| `levels` | string[] | null | `Information`, `Warning`, `Error`, `Note` |
| `events` | string[] | null | Event type filter |
| `limit` | int | 100 | Max records (1-1000) |
| `same_second_offset` | int | 0 | Skip N records at same second (pagination) |
| `object_description` | object | null | Filter by object |
| `link` | string | null | Navigation link `e1cib/data/...` |
| `metadata_type` | string[] | null | Metadata object type filter |
| `user` | string[] | null | User name filter |
| `application` | string[] | null | App type: `ThinClient`, `WebClient`, etc. |
| `computer` | string | null | Computer name |
| `comment_contains` | string | null | Substring in comment |
| `transaction_status` | string | null | `Committed`, `RolledBack`, `NotApplicable`, `Unfinished` |

### Pagination

Response includes `last_date`, `next_same_second_offset`, `has_more`.
Next page: `start_date=last_date`, `same_second_offset=next_same_second_offset`.
Stop when `has_more=false`.

---

## get_object_by_link

Retrieve complete object data by navigation link.

| Parameter | Type | Description |
|-----------|------|-------------|
| `link` | string | `e1cib/data/Type.Name?ref=<32 hex chars>` |

External data sources: `e1cib/data/ВнешнийИсточникДанных.Source.Таблица.TableName?ref=Value`

---

## get_link_of_object

Generate navigation link from object_description.

| Parameter | Type | Description |
|-----------|------|-------------|
| `object_description` | object | `{_objectRef: true, УникальныйИдентификатор, ТипОбъекта}` |

Returns string: `e1cib/data/Type.Name?ref=...`

---

## find_references_to_object

Find all references to an object across the database.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `target_object_description` | object | **required** | Object to search for |
| `search_scope` | string[] | **required** | Areas: `documents`, `catalogs`, `information_registers`, `accumulation_registers`, `accounting_registers`, `calculation_registers` |
| `meta_filter` | object | null | `{names?: string[], name_mask?: string}` |
| `limit_hits` | int | 200 | Max total hits (1-10000) |
| `limit_per_meta` | int | 20 | Max hits per metadata object (1-1000) |
| `timeout_budget_sec` | int | 30 | Time budget (5-300) |

Quick existence check: `limit_hits: 1`.

Response includes `hits`, `total_hits`, `candidates_checked`, `timeout_exceeded`, `skipped_names`.

---

## get_access_rights

Get role permissions for a metadata object.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `metadata_object` | string | **required** | Format: `Type.Name` |
| `user_name` | string | null | User name for effective rights (case-insensitive) |
| `rights_filter` | string[] | null | Show only these rights |
| `roles_filter` | string[] | null | Show only these roles |

Limitations: effective_rights = sum of roles. RLS and contextual restrictions NOT considered. Requires admin rights.

---

## get_bsl_syntax_help

Search the built-in BSL language reference.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `keywords` | string[] | **required** | Search terms or exact path |
| `match` | string | "all" | `"all"` or `"any"` |
| `limit` | int | 100 | Max candidates (1-300) |
| `offset` | int | 0 | Candidate pagination |
| `content_page` | int | 1 | Content pagination |

Returns `candidates` (breadcrumb paths) and `content` (Markdown) when exactly one matches.
Follow links in content: `[Title](topic:Path)` — pass full string including `topic:` as keyword.

---

## get_screenshot

Screenshot of active 1C window. Supported on Windows, macOS, and Linux/X11.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `form_name` | string | null | Open form before capture (auto-closed after) |
| `scale_percent` | int | 100 | Output scale 10-200% |
| `show_grid` | bool | false | Draw coordinate grid |
| `region` | object | null | Crop to `{x, y, width, height}` |
| `highlight_rects` | array | null | Draw numbered blue rectangles (max 20, no overlap) |

Returns base64 PNG image.

---

## submit_for_deanonymization

Submit final response for de-anonymization display. Only available when anonymization is enabled.

| Parameter | Type | Description |
|-----------|------|-------------|
| `text` | string | Complete response text with anonymization tokens |

Returns `{"received": true}` (not standard envelope).
Call exactly once, immediately before the final response.

---

## restart_1c_session

Restart current 1C session. No parameters. New session starts automatically.
NEVER call autonomously — only when explicitly instructed.
Use `--max-time 200` for REST API (startup can take 120s).

---

## close_1c_session

Close current 1C session and get launcher script for new one. No parameters.
NEVER call autonomously — only when explicitly instructed.
On Windows, run returned command in PowerShell.
