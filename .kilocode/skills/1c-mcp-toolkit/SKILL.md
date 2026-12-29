---
name: 1c-mcp-toolkit
description: "Читает и меняет данные живой базы 1С мимо интерфейса: выполняет запрос, выполняет BSL-код, читает структуру метаданных, журнал регистрации, права доступа, ссылки на объект и список сеансов. Вход: доступная база и MCP `1c-mcp-toolkit` либо ключ REST. Выход: данные выборки, результат кода, текст метаданных. Граница: работает без форм; если нужно пройти по формам, заполнить документ как пользователь или проверить поведение интерфейса — это `testpilot`. Текст запроса сам не сочиняет, язык запросов — скил `composing-1c-queries`. Не применять для сборки файлов конфигурации, расширений и внешних обработок."
---

# 1C MCP Toolkit

Runtime interaction with 1C:Enterprise databases via MCP or REST API.
The toolkit runs as an HTTP server (port 6003 by default) — either embedded in a 1C processing (.epf) or as a Python proxy.

## Choosing the mode

| Mode | When to use | How it works |
|------|-------------|--------------|
| **MCP** | MCP server is configured in the current client | Call tools directly: `execute_query`, `get_metadata`, etc. |
| **REST API** | No MCP connection, but server is running | Use `curl` via Bash tool against `http://host:6003/api/*` |

If MCP tools like `execute_query` are available in the tool list, use MCP mode.
Otherwise, fall back to REST API via curl.

## Setup

### Embedded server (no Python needed)

1. Open `build/MCP_Toolkit.epf` in 1C:Enterprise
2. Select "Embedded Server" mode, click Start
3. Configure agent: `http://<1c-machine-ip>:6003/mcp`

### Proxy server (Python)

```sh
cd D:\Project\MCP\1c-mcp-toolkit
.venv\Scripts\activate
python -m onec_mcp_toolkit_proxy
```

Server starts at `http://localhost:6003`. Then open `MCP_Toolkit.epf` in 1C and connect to the proxy.

### MCP client configuration

Register the server in the configuration used by the current MCP client. For clients
that accept Streamable HTTP, use:

```json
{
  "mcpServers": {
    "1c-mcp-toolkit": {
      "url": "http://localhost:6003/mcp",
      "transport": "http"
    }
  }
}
```

Claude Desktop's `claude_desktop_config.json` accepts stdio servers, not `url`/
`transport` entries. For a local HTTP Toolkit server, connect through `mcp-remote`
using `command: "npx"`, arguments `-y mcp-remote http://127.0.0.1:6003/mcp
--allow-http --transport http-only`. See the Toolkit README for the full config.

## Current upstream: v1.9.0

The Toolkit repository has moved from our previous **v1.7.0** checkout to **v1.9.0**.
The current version supports optional Bearer-token authentication on the embedded
server, command-line startup for the 1C processing, and health monitoring with
optional session recovery. Metadata lookup can page through long lists of allowed
types for a typed field. Screen capture support includes macOS and Linux/X11 as well
as Windows.

These features require the corresponding v1.9.0 processing/proxy to be running.
For REST requests, send `Authorization: Bearer <token>` on `/api/*` calls when a
token is configured; `/health` remains unauthenticated. Do not put the token in a URL.
Use the updated REST skill for type pagination and curl examples.

## Available tools

| Tool | Description | Key params |
|------|-------------|------------|
| **execute_query** | Run 1C query language queries | `query`, `params`, `limit`, `include_schema` |
| **execute_code** | Execute arbitrary 1C code | `code`, `execution_context` ("server"/"client") |
| **get_metadata** | Explore database structure (summary/list/detail) | `filter`, `meta_type`, `name_mask`, `sections`, `attribute_mask`, `extension_name`, `limit`, `offset` |
| **get_event_log** | Read event log with filtering | `start_date`, `end_date`, `levels`, `limit`, `offset`, cursor pagination |
| **get_object_by_link** | Retrieve object data by navigation link | `link` (e1cib/data/...) |
| **get_link_of_object** | Generate navigation link from object_description | `object_description` |
| **find_references_to_object** | Find all references to an object | `target_object_description`, `search_scope` |
| **get_access_rights** | Check role permissions for metadata object | `metadata_object`, `user_name` |
| **get_bsl_syntax_help** | BSL language reference search | `keywords`, `match` |
| **get_screenshot** | Screenshot of active 1C window (Windows, macOS, Linux/X11) | `form_name`, `scale_percent`, `show_grid` |
| **submit_for_deanonymization** | De-anonymize final response (only when anonymization enabled) | `text` |
| **restart_1c_session** | Restart 1C session (picks up config changes) | none |
| **close_1c_session** | Close session for exclusive DB access | none |

For full parameter tables, response formats, and curl examples: [references/tools-reference.md](references/tools-reference.md)

For the complete task-oriented references, use the dedicated skills:

- [calling-1c-rest-api-via-curl](../calling-1c-rest-api-via-curl/SKILL.md) — REST endpoints, pagination,
  object descriptions, extensions, errors, and reproducible curl workflows.
- [composing-1c-queries](../composing-1c-queries/SKILL.md) — query syntax, functions, virtual tables,
  temporary tables, parameters, joins, and performance pitfalls.

The aggregate skill remains the routing and safety entry point; the dedicated skills contain the
larger reference tables so they can be loaded only for REST or query work.

## Core concepts

### object_description

A JSON structure identifying a 1C object reference. Flows between tools — appears in query results, used as input for other tools.

```json
{
  "_objectRef": true,
  "УникальныйИдентификатор": "ba7e5a3d-1234-5678-9abc-def012345678",
  "ТипОбъекта": "СправочникСсылка.Контрагенты",
  "Представление": "ООО Рога и Копыта"
}
```

- **Output from**: `execute_query` results, `find_references_to_object` hits
- **Input for**: `get_link_of_object`, `find_references_to_object`, `get_event_log`

Typical flow: query → extract object_description from result → pass to another tool.

### Channel routing

Isolate commands across multiple 1C databases using channel IDs.
- MCP: `http://host:6003/mcp?channel=dev`
- REST: `http://host:6003/api/execute_query?channel=dev`
- Regex: `^[a-zA-Z0-9_-]{1,64}$`, default: `default`

### Response format

```json
{"success": true, "data": <result>}
{"success": false, "error": "description"}
```

When `RESPONSE_FORMAT=toon` (default), `data` is a TOON-encoded string (saves 30-60% tokens).

## Workflow patterns

### 1. Explore an unfamiliar database

```
get_metadata()                              → root summary (types + counts)
get_metadata(meta_type="Документ")          → list all documents
get_metadata(filter="Документ.РеализацияТоваровУслуг", sections=["properties"])  → detailed structure
execute_query(query="ВЫБРАТЬ ПЕРВЫЕ 5 * ИЗ Документ.РеализацияТоваровУслуг")    → sample data
```

### 2. Find and investigate an object

```
execute_query(query="... ГДЕ Наименование ПОДОБНО &М", params={"М": "%рога%"})
  → extract object_description from result
find_references_to_object(target_object_description=..., search_scope=["documents"])
get_event_log(object_description=..., levels=["Error"])
```

### 3. Diagnose errors

```
get_event_log(start_date="2024-01-01T00:00:00", levels=["Error","Warning"], limit=100)
  → paginate: use last_date + next_same_second_offset until has_more=false
```

### 4. Check structure before querying

Always verify metadata names before composing queries — 1C configurations vary, and wrong names cause runtime errors.

```
get_metadata(meta_type="Справочник", name_mask="контраг")  → find exact name
get_metadata(attribute_mask="инн")                          → find attributes by name
execute_query(query="ВЫБРАТЬ ПЕРВЫЕ 0 * ИЗ ...", include_schema=true)  → inspect columns
```

For detailed multi-step workflows with full examples: [references/workflow-examples.md](references/workflow-examples.md)

## Query language essentials

1C uses its own query language (not SQL). Key differences:
- Keywords in Russian: `ВЫБРАТЬ` (SELECT), `ИЗ` (FROM), `ГДЕ` (WHERE)
- No `LIMIT` — use `ПЕРВЫЕ N` after `ВЫБРАТЬ`
- Table names follow pattern: `Справочник.Name`, `Документ.Name`, `РегистрНакопления.Name`
- Virtual tables for registers: `.Остатки()`, `.Обороты()`, `.СрезПоследних()`
- Parameters: `&ParamName` — always use parameters for external values
- Enum values: `ЗНАЧЕНИЕ(Перечисление.Type.Value)`

### Quick examples

```
-- Find by name (fuzzy)
ВЫБРАТЬ Ссылка, Наименование ИЗ Справочник.Контрагенты ГДЕ Наименование ПОДОБНО &Маска

-- Latest 10 documents
ВЫБРАТЬ ПЕРВЫЕ 10 Ссылка, Дата, Номер ИЗ Документ.РеализацияТоваровУслуг УПОРЯДОЧИТЬ ПО Дата УБЫВ

-- Current balances
ВЫБРАТЬ Номенклатура, КоличествоОстаток ИЗ РегистрНакопления.ОстаткиТоваров.Остатки(, Номенклатура = &Ном)

-- Latest register slice
ВЫБРАТЬ Валюта, Курс ИЗ РегистрСведений.КурсыВалют.СрезПоследних(&Дата,)
```

### Critical rules

1. **Verify metadata first** — never guess object/attribute names
2. **Write queries in a single line** — no line breaks in query text
3. **Use parameters** for values, not string concatenation
4. **Use ВЫРАЗИТЬ** for compound-type fields to avoid implicit JOINs to all possible tables
5. **Pass filters as virtual table parameters**, not in WHERE — critical for performance
6. **Avoid ИЛИ (OR)** in main WHERE conditions — degrades index usage; use `В (...)` or `ОБЪЕДИНИТЬ ВСЕ`

When the task involves an extension, pass its `extension_name` to metadata and data operations where
the tool supports it. For large metadata or event-log responses, use `limit`/`offset` (or the returned
cursor fields) instead of requesting an unbounded result.

For complete query language reference: [references/query-language.md](references/query-language.md)

## REST API specifics

When using REST API via curl, follow these conventions:

```sh
BASE_HOST=localhost
BASE_URL="http://$BASE_HOST:6003"
CHANNEL="default"
J='-H Content-Type:application/json'
```

### GET vs POST

- **GET**: parameters in URL query string (use `--data-urlencode`)
- **POST**: parameters in JSON body; query string only for `?channel=`

### String escaping

- Use single quotes for `-d` payload: `-d '{"query":"ВЫБРАТЬ 1"}'`
- Pass string values as query parameters, not inline literals
- Never use `!` in string values (bash history expansion)
- In execute_code, query text must be single line; 1C strings use `""` for escaping

### curl tips

- Set `--max-time 200` (proxy timeout is 180s)
- Always use `--noproxy $BASE_HOST` for local connections
- Parse responses: `| jq -r 'if .success then .data else ("ERROR: " + .error) end'`

## execute_code rules

- Must assign result to `Результат` variable
- Cannot declare `Процедура`/`Функция` or use `Возврат`
- `execution_context`: `"server"` (default, DB access) or `"client"` (UI functions, no DB)
- Dangerous keywords blocked by default (Удалить, Записать, etc.)
- Query text inside execute_code must be a single line

## Session management

- **restart_1c_session**: Picks up configuration changes. Only call when explicitly instructed.
- **close_1c_session**: For exclusive DB access (config updates). Returns launcher script to start new session.

Both tools: NEVER call autonomously — only when the user explicitly requests it.

## Error handling

| HTTP Status | Meaning | Action |
|-------------|---------|--------|
| 200 + `success:true` | OK | Use `data` |
| 200 + `success:false` | 1C error / timeout | Read `error` string |
| 400 | Invalid JSON | Fix request body |
| 415 | Wrong Content-Type | Add `-H Content-Type:application/json` |
| 422 | Validation error | Read `error` + `details` |
| 500 | Server error | Check proxy logs |

## Anonymization

When enabled, real values are replaced with stable tokens (`[ORG-00001]`, `[PER-00001]`, `[INN-00001]`).
Tokens can be passed back in queries — the server restores real values automatically.
If your final response contains tokens, call `submit_for_deanonymization` once before the final answer.

## Scripts

### create_test_document.py

Пакетное создание тестового документа со всеми заполненными реквизитами.
Расположение: `scripts/create_test_document.py` (внутри этого скилла).

**Что делает:**
1. Получает метаданные документа (все реквизиты, типы)
2. Проверяет каждый ссылочный справочник — есть ли элементы
3. В пустых справочниках создаёт по одному тестовому элементу (с `ОбменДанными.Загрузка = Истина` для обхода обработчиков)
4. Создаёт документ, заполняя все реквизиты шапки (табличные части не заполняет)

**Использование:**
```sh
# Путь к скрипту внутри установленного представления skills текущего провайдера
SCRIPT="<skill-root>/1c-mcp-toolkit/scripts/create_test_document.py"

# Создать документ ВСО (по умолчанию) на localhost:6003
python $SCRIPT

# Другой тип документа
python $SCRIPT --doc-type Анкета

# Другой сервер
python $SCRIPT --base-url http://192.168.1.100:6003

# Только справочники (без документа)
python $SCRIPT --step catalogs

# Только документ (справочники уже созданы)
python $SCRIPT --step document

# Показать план без записи
python $SCRIPT --dry-run
```

**Параметры:**
| Параметр | По умолчанию | Описание |
|----------|-------------|----------|
| `--base-url` | `http://localhost:6003` | URL MCP Toolkit сервера |
| `--doc-type` | `ВСО` | Имя типа документа (без префикса "Документ.") |
| `--step` | `all` | `catalogs` / `document` / `all` |
| `--dry-run` | — | Показать план без записи в базу |

**Требования:**
- MCP Toolkit запущен и доступен
- Опасные операции (Записать) разрешены в настройках Toolkit
- Python 3.7+ (только stdlib, без внешних зависимостей)

**Словарь тестовых значений:** скрипт содержит `CATALOG_TEST_NAMES` — маппинг имён справочников на тестовые значения. Для неизвестных справочников генерирует `"Тест <ИмяСправочника>"`. Дополните словарь для новых конфигураций.

## Project location

```
D:\Project\MCP\1c-mcp-toolkit
├── build/MCP_Toolkit.epf          — ready-to-use 1C processing
├── onec_mcp_toolkit_proxy/        — Python proxy server
├── native_components/             — C++ native components for embedded mode
├── skills/                        — built-in skills (REST API, queries)
└── docker-compose.yml             — Docker setup for proxy
```
