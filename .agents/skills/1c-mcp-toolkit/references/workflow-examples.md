# Workflow Examples

Step-by-step workflows with both MCP and REST API variants.

## Contents

- [Workflow 1: Explore an unfamiliar database](#workflow-1-explore-an-unfamiliar-database)
- [Workflow 2: Investigate object dependencies](#workflow-2-investigate-object-dependencies)
- [Workflow 3: Diagnose event log errors](#workflow-3-diagnose-event-log-errors)
- [Workflow 4: Check user access rights](#workflow-4-check-user-access-rights)
- [Workflow 5: Look up BSL syntax](#workflow-5-look-up-bsl-syntax)
- [Workflow 6: Capture 1C UI state](#workflow-6-capture-1c-ui-state)

---

## Workflow 1: Explore an Unfamiliar Database

**Trigger**: "what's in this database", "show me the structure", "what tables are available"

### Step 1: Get root summary

**MCP:**
```
get_metadata()
```

**REST:**
```sh
curl -sS -G --noproxy $BASE_HOST "$BASE_URL/api/get_metadata?channel=$CHANNEL"
```

Response includes `configuration` info and `data` with root types + counts.

### Step 2: List objects of a type

**MCP:**
```
get_metadata(meta_type="Документ", limit=50)
```

**REST:**
```sh
curl -sS -G --noproxy $BASE_HOST "$BASE_URL/api/get_metadata?channel=$CHANNEL" \
  --data-urlencode "meta_type=Документ" --data-urlencode "limit=50"
```

### Step 3: Get detailed structure

**MCP:**
```
get_metadata(filter="Документ.РеализацияТоваровУслуг", sections=["properties"])
```

**REST:**
```sh
curl -sS --noproxy $BASE_HOST "$BASE_URL/api/get_metadata?channel=$CHANNEL" $J \
  -d '{"filter":"Документ.РеализацияТоваровУслуг","sections":["properties"]}'
```

Returns attributes, tabular sections, types.

### Step 4: Sample real data

**MCP:**
```
execute_query(query="ВЫБРАТЬ ПЕРВЫЕ 5 Ссылка, Дата, Номер, СуммаДокумента ИЗ Документ.РеализацияТоваровУслуг УПОРЯДОЧИТЬ ПО Дата УБЫВ")
```

### Step 5: Inspect column types (zero-row query)

```
execute_query(query="ВЫБРАТЬ ПЕРВЫЕ 0 * ИЗ Документ.РеализацияТоваровУслуг", include_schema=true)
```

---

## Workflow 2: Investigate Object Dependencies

**Trigger**: "where is this object used", "can I delete this", "find references"

### Step 1: Find the object

```
execute_query(
  query="ВЫБРАТЬ Ссылка, Наименование ИЗ Справочник.Контрагенты ГДЕ Наименование ПОДОБНО &М",
  params={"М": "%рога%"}
)
```

Extract `object_description` from the result (the `Ссылка` field with `_objectRef: true`).

### Step 2: Find all references

```
find_references_to_object(
  target_object_description={"_objectRef": true, "УникальныйИдентификатор": "...", "ТипОбъекта": "СправочникСсылка.Контрагенты"},
  search_scope=["documents", "catalogs"],
  limit_hits=50
)
```

Quick yes/no check: `limit_hits=1`.

### Step 3: Check access rights

```
get_access_rights(metadata_object="Справочник.Контрагенты", user_name="Иванов")
```

### Step 4: Check recent history

```
get_event_log(
  object_description={"_objectRef": true, "УникальныйИдентификатор": "...", "ТипОбъекта": "СправочникСсылка.Контрагенты"},
  limit=50
)
```

### Step 5: Generate navigation link for user

```
get_link_of_object(
  object_description={"_objectRef": true, "УникальныйИдентификатор": "...", "ТипОбъекта": "СправочникСсылка.Контрагенты"}
)
```

Returns `e1cib/data/Справочник.Контрагенты?ref=...` — a clickable link to open in 1C.

---

## Workflow 3: Diagnose Event Log Errors

**Trigger**: "what errors happened", "investigate recent problems", "show error log"

### Step 1: Fetch errors

```
get_event_log(
  start_date="2024-01-01T00:00:00",
  levels=["Error", "Warning"],
  limit=100
)
```

### Step 2: Paginate through results

Use `last_date` and `next_same_second_offset` from the response:

```
get_event_log(
  start_date="2024-01-15T10:30:00",
  same_second_offset=3,
  levels=["Error"],
  limit=100
)
```

Repeat until `has_more=false`.

### Step 3: Examine problematic objects

Use `get_object_by_link` with the navigation link from error entries, or `execute_query` to get more context.

### Step 4: Filter by specific criteria

```
get_event_log(
  start_date="2024-01-01T00:00:00",
  metadata_type=["Документ.РеализацияТоваровУслуг"],
  user=["Иванов"],
  comment_contains="ошибка",
  levels=["Error"]
)
```

---

## Workflow 4: Check User Access Rights

**Trigger**: "does user X have access to Y", "who can edit this", "check permissions"

### Step 1: Get all roles for an object

```
get_access_rights(metadata_object="Документ.РеализацияТоваровУслуг")
```

Returns all roles with their permissions for this object.

### Step 2: Check specific user

```
get_access_rights(
  metadata_object="Документ.РеализацияТоваровУслуг",
  user_name="Иванов",
  rights_filter=["Чтение", "Изменение", "Добавление", "Удаление"]
)
```

Returns role-level and effective (sum of roles) permissions.

Note: effective_rights is sum of all user roles. RLS and contextual restrictions are NOT considered.

---

## Workflow 5: Look Up BSL Syntax

**Trigger**: "how to use Array in 1C", "what methods does Query have", "BSL syntax for..."

### Step 1: Search by keywords

```
get_bsl_syntax_help(keywords=["Массив", "Методы"])
```

Returns list of `candidates` (breadcrumb paths like "Массив/Методы/Найти").

### Step 2: Get exact content

```
get_bsl_syntax_help(keywords=["Массив/Методы/Найти"])
```

Returns Markdown content when exactly one candidate matches.

### Step 3: Follow links

Content contains links like `[Title](topic:Path)`. Pass the full target including `topic:` prefix:

```
get_bsl_syntax_help(keywords=["topic:Массив/Конструкторы"])
```

### Step 4: Paginate long content

If `content_has_more=true`:

```
get_bsl_syntax_help(keywords=["Запрос"], content_page=2)
```

---

## Workflow 6: Capture 1C UI State

**Trigger**: "show me what 1C looks like", "take a screenshot", "capture the form"

### Basic screenshot

```
get_screenshot()
```

### Open a specific form and capture

```
get_screenshot(form_name="Справочник.Номенклатура.ФормаСписка")
```

The form opens, screenshot is taken, form closes automatically.

### With grid for coordinate reference

```
get_screenshot(show_grid=true, scale_percent=150)
```

### Crop to a region

```
get_screenshot(region={"x": 100, "y": 50, "width": 400, "height": 300})
```

### Highlight specific areas

```
get_screenshot(highlight_rects=[
  {"x": 100, "y": 50, "width": 200, "height": 30},
  {"x": 100, "y": 90, "width": 200, "height": 30}
])
```

Returns base64 PNG image.
