---
title: rlm-tools
doc_type: skill
domain: roles
stale_after: 2026-08-07
---

Анализ кодовой базы 1С через rlm-tools-bsl (HTTP MCP, порт 9000). Аргумент: $ARGUMENTS

Формат: `/rlm-tools [workspace] <задача> [параметры]`

Примеры:
- `/rlm-tools find_module Номенклатура` — найти модули объекта
- `/rlm-tools зуп analyze_object РеализацияТоваровУслуг` — профиль объекта
- `/rlm-tools граф РассчитатьНДФЛ` — граф вызовов
- `/rlm-tools подсистемы НДФЛ` — анализ подсистемы
- `/rlm-tools движения АвансовыйОтчет` — какие регистры двигает документ
- `/rlm-tools help` — список задач

## Workspaces

| Алиас | Полный путь | Описание |
|---|---|---|
| `зуп`, `zup` | `D:\Project\EDT\Зуп` | ЗУП (по умолчанию) |
| `док`, `doc` | `D:\Project\EDT\Документооборот` | Документооборот |
| `задачи`, `tasks` | `D:\Project\EDT\byh2` | Бухгалтерия |

Если workspace не указан — используй **зуп** по умолчанию.

## Задачи и маппинг на хелперы

### Поиск и навигация
| Задача (алиас) | Хелпер(ы) | Описание |
|---|---|---|
| `find_module`, `модуль` | `find_module(name)` | Найти модули объекта по имени |
| `find_by_type`, `тип` | `find_by_type(category)` | Все объекты категории (рус/англ) |
| `search`, `поиск` | `search(query, scope, limit)` | Универсальный поиск (методы, объекты, области) |
| `search_methods` | `search_methods(query)` | Поиск методов по подстроке (FTS5) |
| `search_objects` | `search_objects(query)` | Поиск по бизнес-имени/синониму |

### Код и процедуры
| Задача (алиас) | Хелпер(ы) | Описание |
|---|---|---|
| `extract_procedures`, `процедуры` | `extract_procedures(path)` | Сигнатуры всех процедур файла |
| `find_exports`, `экспорт` | `find_exports(path)` | Только экспортные процедуры |
| `read_procedure`, `код` | `read_procedure(path, name)` | Тело конкретной процедуры |
| `extract_queries`, `запросы` | `extract_queries(path)` | Встроенные SQL-запросы из BSL |
| `code_metrics`, `метрики` | `code_metrics(path)` | Метрики модуля (строки, вложенность) |

### Граф вызовов и зависимости
| Задача (алиас) | Хелпер(ы) | Описание |
|---|---|---|
| `find_callers`, `вызовы` | `find_callers_context(name, module_hint)` | Кто вызывает процедуру (с контекстом) |
| `граф`, `graph` | `find_call_hierarchy(name, depth=2)` | Транзитивный граф вызовов 2-3 уровня |
| `find_references`, `ссылки` | `find_references_to_object(ref)` | Все ссылки на объект метаданных (18 видов) |
| `safe_grep` | `safe_grep(pattern, name_hint, max_files)` | Параллельный grep по BSL |

### Метаданные и структура
| Задача (алиас) | Хелпер(ы) | Описание |
|---|---|---|
| `analyze_object`, `объект` | `analyze_object(name)` | Полный профиль: XML + модули + процедуры |
| `full_structure`, `структура` | `get_object_full_structure(name)` | Агрегат: метаданные + ТЧ + реквизиты + предопределённые |
| `parse_form`, `форма` | `parse_form(object, form, handler)` | Парсинг формы: обработчики, команды, атрибуты |
| `find_attributes`, `реквизиты` | `find_attributes(name, object_name)` | Поиск реквизитов/измерений/ресурсов |
| `find_predefined` | `find_predefined(name, object_name)` | Предопределённые элементы |
| `find_enum_values`, `перечисление` | `find_enum_values(name)` | Значения перечисления с синонимами |
| `find_defined_types` | `find_defined_types(name)` | Раскрыть ОпределяемыйТип в реальные типы |

### Подсистемы, роли, документооборот
| Задача (алиас) | Хелпер(ы) | Описание |
|---|---|---|
| `analyze_subsystem`, `подсистемы` | `analyze_subsystem(name)` | Дерево подсистем и объекты |
| `find_roles`, `роли` | `find_roles(name)` | Роли с правами на объект |
| `find_functional_options`, `фо` | `find_functional_options(name)` | Функциональные опции объекта |
| `движения`, `movements` | `find_register_movements(doc)` | Какие регистры двигает документ |
| `писатели`, `writers` | `find_register_writers(register)` | Какие документы пишут в регистр |
| `документооборот`, `flow` | `analyze_document_flow(doc)` | Полный жизненный цикл документа |
| `ввод_на_основании`, `based_on` | `find_based_on_documents(doc)` | Ввод на основании |
| `печать`, `print` | `find_print_forms(name)` | Печатные формы объекта |

### Подписки, задания, сервисы
| Задача (алиас) | Хелпер(ы) | Описание |
|---|---|---|
| `подписки`, `subscriptions` | `find_event_subscriptions(name)` | Подписки на события |
| `задания`, `jobs` | `find_scheduled_jobs(name)` | Регламентные задания |
| `http`, `rest` | `find_http_services(name)` | HTTP-сервисы (REST API) |
| `soap`, `ws` | `find_web_services(name)` | Веб-сервисы SOAP |
| `xdto` | `find_xdto_packages(name)` | XDTO-пакеты |
| `plan`, `обмен` | `find_exchange_plan_content(name)` | Состав плана обмена |

### Расширения (CFE)
| Задача (алиас) | Хелпер(ы) | Описание |
|---|---|---|
| `расширения`, `extensions` | `detect_extensions()` | Обнаружить расширения конфигурации |
| `перехваты`, `overrides` | `get_overrides(object, method)` | Перехваченные методы в расширениях |

### Доработки и нетиповой код
| Задача (алиас) | Хелпер(ы) | Описание |
|---|---|---|
| `доработки`, `custom` | `find_custom_modifications(name)` | Нетиповые процедуры, области, реквизиты |

### Служебные
| Задача (алиас) | Хелпер(ы) / MCP tool | Описание |
|---|---|---|
| `help`, `помощь` | `help()` | Список рецептов |
| `info`, `индекс` | `get_index_info()` | Статистика индекса |
| `projects`, `проекты` | MCP: `rlm_projects(action="list")` | Реестр проектов (add/remove/rename/update) |
| `build_index` | MCP: `rlm_index(action="build")` | Построить/обновить/удалить индекс через MCP |

## Порядок выполнения

### 1. Разбери аргументы

Из `$ARGUMENTS` определи:
- **workspace** — первое слово, если совпадает с алиасом. Иначе — `зуп`.
- **задача** — следующее слово (из таблиц выше, по алиасу или имени хелпера).
- **params** — остальное = значение для главного параметра.

Если `$ARGUMENTS` = `help` — покажи таблицы задач и заверши.
Если `$ARGUMENTS` пуст — покажи справку.

### 2. Открой сессию (rlm_start)

Кириллические пути нельзя передавать inline через bash curl — UTF-8 ломается. **Всегда** записывай JSON в файл через Python:

```python
# Шаг 1: initialize (одноразово)
python3 -c "
import json, pathlib
data = json.dumps({'jsonrpc':'2.0','method':'initialize','params':{'protocolVersion':'2025-03-26','capabilities':{},'clientInfo':{'name':'claude','version':'1.0'}},'id':1})
pathlib.Path('C:/Users/S12/AppData/Local/Temp/rlm_init.json').write_text(data, encoding='utf-8')
"
curl -s -X POST http://127.0.0.1:9000/mcp \
  -H "Content-Type: application/json" \
  -H "Accept: application/json, text/event-stream" \
  -d @/tmp/rlm_init.json
```

```python
# Шаг 2: rlm_start (query ОБЯЗАТЕЛЕН)
python3 -c "
import json, pathlib
data = json.dumps({
    'jsonrpc':'2.0','method':'tools/call',
    'params':{'name':'rlm_start','arguments':{
        'query':'<ЗАДАЧА_ПОЛЬЗОВАТЕЛЯ>',
        'path':'D:/Project/EDT/Зуп',
        'effort':'medium'
    }},
    'id':2
}, ensure_ascii=False)
pathlib.Path('C:/Users/S12/AppData/Local/Temp/rlm_start.json').write_text(data, encoding='utf-8')
"
curl -s -X POST http://127.0.0.1:9000/mcp \
  -H "Content-Type: application/json" \
  -H "Accept: application/json, text/event-stream" \
  -d @/tmp/rlm_start.json
```

Из ответа извлеки `session_id`. Ответ также содержит `available_functions` (полный список хелперов) и `strategy` (workflow-инструкции).

### 3. Выполни код (rlm_execute)

Собери Python-код с вызовами нужных хелперов. **КРИТИЧНО:** результат должен быть через `print()` — только stdout возвращается в контекст.

```bash
curl -s -X POST http://127.0.0.1:9000/mcp \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","method":"tools/call","params":{"name":"rlm_execute","arguments":{"session_id":"<SID>","code":"<PYTHON_CODE>"}},"id":3}'
```

Примеры Python-кода для типовых задач:

**find_module:**
```python
modules = find_module("Номенклатура")
for m in modules:
    print(f"{m['module_type']:20s} {m['path']}")
```

**analyze_object:**
```python
result = analyze_object("РеализацияТоваровУслуг")
print(f"Объект: {result['object_name']} ({result['category']})")
for attr in result.get('attributes', []):
    print(f"  Реквизит: {attr['name']} — {attr.get('type','')}")
for ts in result.get('tabular_sections', []):
    print(f"  ТЧ: {ts['name']}")
for mod in result.get('modules', []):
    print(f"  Модуль: {mod['module_type']} — {mod['path']}")
    for proc in mod.get('procedures', [])[:10]:
        exp = " Экспорт" if proc.get('is_export') else ""
        print(f"    {proc['type']} {proc['name']}{exp}")
```

**find_callers_context (с индексом module_hint НЕ обязателен — мгновенно):**
```python
result = find_callers_context("РассчитатьНДФЛ")
print(f"Всего вызовов: {result['_meta']['total_callers']}")
for c in result['callers'][:15]:
    print(f"{c['object_name']}.{c['caller_name']} → строка {c['line']}")
if result.get('_meta', {}).get('has_more'):
    print(f"Ещё результаты: offset={result['_meta']['returned']}")
```

**find_call_hierarchy (граф 2-3 уровня):**
```python
result = find_call_hierarchy("РассчитатьНДФЛ", depth=2)
for node in result['tree']:
    print(f"\n{node['name']}:")
    for c in node['callers']:
        indent = "  " * c['level']
        print(f"{indent}← {c['object_name']}.{c['caller_name']}")
```

**analyze_subsystem:**
```python
result = analyze_subsystem("НДФЛ")
for sub in result if isinstance(result, list) else [result]:
    print(f"Подсистема: {sub['name']} ({sub.get('object_count', '?')} объектов)")
    for obj in sub.get('objects', [])[:20]:
        print(f"  {obj}")
```

**find_register_movements:**
```python
result = find_register_movements("АвансовыйОтчет")
for r in result:
    print(f"  {r['register_name']} ({r.get('register_type','')})")
```

**analyze_document_flow:**
```python
result = analyze_document_flow("РеализацияТоваровУслуг")
print(f"=== {result['document']} ===")
if result.get('movements'):
    print("Движения:")
    for m in result['movements']:
        print(f"  → {m['register_name']}")
if result.get('subscriptions'):
    print("Подписки:")
    for s in result['subscriptions']:
        print(f"  {s['name']} → {s['handler']}")
if result.get('scheduled_jobs'):
    print("Рег. задания:")
    for j in result['scheduled_jobs']:
        print(f"  {j['name']}")
```

**find_references_to_object:**
```python
result = find_references_to_object("Справочник.Номенклатура")
print(f"Всего ссылок: {result['total']}")
for kind, refs in result.get('by_kind', {}).items():
    print(f"\n{kind} ({len(refs)}):")
    for r in refs[:5]:
        print(f"  {r['used_in']} — {r.get('path','')}")
```

**find_custom_modifications:**
```python
result = find_custom_modifications("РеализацияТоваровУслуг")
print(f"Префиксы: {result.get('prefixes_used', [])}")
for mod in result.get('modifications', []):
    print(f"  {mod['type']}: {mod['name']} ({mod.get('source','')})")
```

### 4. Закрой сессию (rlm_end)

```bash
curl -s -X POST http://127.0.0.1:9000/mcp \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","method":"tools/call","params":{"name":"rlm_end","arguments":{"session_id":"<SID>"}},"id":4}'
```

### 5. Покажи результат

Из stdout `rlm_execute` покажи пользователю в читаемом виде. Таблицы — таблицей, код — в блоке ```, деревья — как дерево.

### 6. Цепочки вызовов

Если первый результат требует уточнения — вызови rlm_execute повторно (сессия жива 30 минут):
- `find_module` нашёл модуль → `extract_procedures` чтобы показать процедуры
- `find_callers_context` нашёл вызывающего → ещё один `find_callers_context` с `module_hint` для следующего уровня
- `analyze_object` показал объект → `find_register_movements` для документа, `find_roles` для прав

## Важные правила

1. **find_module ≠ search_methods:** `find_module('Имя')` ищет МОДУЛИ ОБЪЕКТОВ (справочники, документы, общие модули), НЕ процедуры. Для поиска процедур по имени → `search_methods('ИмяПроцедуры')`.
2. **module_hint:** с индексом `find_callers_context` работает мгновенно БЕЗ hint. Hint полезен только при live-парсинге (без индекса).
3. **print():** в `rlm_execute` возвращается ТОЛЬКО stdout. Без `print()` результат потеряется.
4. **Таймаут:** каждый `rlm_execute` ограничен 45 секундами (до 300с через `execution_timeout_seconds`). Если задача большая — разбей на несколько вызовов.
5. **Батчинг:** INSTANT-хелперы (из индекса) можно батчить 5-10 в одном rlm_execute. LIVE-хелперы — по одному.
6. **Auto-strip:** хелперы автоматически убирают префикс типа (`Документ.X` → `X`). Можно передавать в любом формате.
7. **Индекс:** с SQLite-индексом (v12) большинство хелперов работают мгновенно (<1мс). Без индекса — live-парсинг (медленнее, timeout на больших конфигурациях). Проверь через `get_index_info()`.
8. **analyze_subsystem:** требует ТОЧНОЕ имя подсистемы из дерева. Используй `glob_files('Subsystems/**/*.mdo')` или `tree('ЗУП1/src/Subsystems', max_depth=2)` чтобы найти правильное имя.
9. **effort уровни:** low (5 вызовов), medium (25 вызовов, default), high (глубокий трейс), max (исчерпывающий). Выбирай по сложности задачи.

## Предварительные требования

### 1. SQLite-индекс (ОБЯЗАТЕЛЬНО для больших конфигураций)

Без индекса хелперы сканируют все файлы через filesystem → **timeout 45с** на конфигурациях 20К+ файлов (ЗУП, ERP). Индекс делает большинство хелперов **мгновенными**.

```powershell
# Построить индекс (одноразово, ~2-5 минут)
rlm-bsl-index index build "D:\Project\EDT\Зуп"

# Проверить статус
rlm-bsl-index index info "D:\Project\EDT\Зуп"

# Инкрементальное обновление (после изменений в коде)
rlm-bsl-index index update "D:\Project\EDT\Зуп"
```

Индекс хранится в `~/.cache/rlm-tools-bsl/<hash>/bsl_index.db`.
Для ЗУП: `C:\Users\S12\.cache\rlm-tools-bsl\e8ef7e07bc99\bsl_index.db` (~922 MB).

CLI: `C:\Users\S12\AppData\Local\Programs\Python\Python314\Scripts\rlm-bsl-index.exe`

Индекс можно также строить через MCP (v1.26+): `rlm_index(action="build", path="D:/Project/EDT/Зуп")` — запускает в фоне, проверка через `rlm_index(action="info")`.

**Без индекса не работают:** `search`, `search_methods`, `search_objects`, `search_regions`, `search_module_headers`, `get_index_info`, `find_call_hierarchy`. Остальные хелперы работают через live-парсинг, но на больших конфигурациях — timeout.

### 2. Запуск сервера

Сервер по умолчанию stdio, **НЕ HTTP**. Для работы через скилл нужен HTTP-транспорт:

```powershell
# Полный путь к ПРАВИЛЬНОМУ exe (v1.26.0)
$RLM = "C:\Users\S12\AppData\Local\Programs\Python\Python314\Scripts\rlm-tools-bsl.exe"

# Запуск вручную (оставить окно открытым)
& $RLM --transport streamable-http --port 9000

# Или фоновый запуск
Start-Process $RLM -ArgumentList "--transport","streamable-http","--port","9000" -WindowStyle Hidden
```

**КРИТИЧНО — правильный exe:** `C:\Users\S12\AppData\Local\Programs\Python\Python314\Scripts\rlm-tools-bsl.exe` (v1.26.0, 60+ хелперов, индекс, FTS).
**НЕ ИСПОЛЬЗОВАТЬ:** `C:\Users\S12\.local\bin\rlm-tools-bsl.exe` — это v1.0.0 (только 21 хелпер, нет индекса, нет search/search_methods, нет FTS).

Проверка здоровья: `curl -s -D - http://127.0.0.1:9000/mcp` должен отвечать (даже если 406 — значит слушает).

## Особенности HTTP MCP (Streamable HTTP)

1. **Accept header:** обязателен `Accept: application/json, text/event-stream`, иначе 406 Not Acceptable.
2. **Ответ — SSE:** формат `event: message\ndata: {json}`. Парсить нужно строку после `data: `.
3. **Кириллица в JSON через curl:** bash на Windows ломает UTF-8 при передаче кириллицы inline. **Решение:** записать JSON-тело в файл через Python (`json.dumps(..., ensure_ascii=False)` + `pathlib.Path.write_text(encoding='utf-8')`), затем `curl -d @file.json`.
4. **Mcp-Session-Id:** в v1.26.0 **НЕ ТРЕБУЕТСЯ** — сервер не возвращает заголовок и не ожидает его. Если используете старую версию (<1.10), он может потребоваться — смотрите заголовки ответа initialize.
5. **Полная последовательность (v1.26+):**
   ```
   POST initialize → подтверждение протокола (заголовков извлекать не нужно)
   POST tools/call rlm_start (обязателен параметр query)
   POST tools/call rlm_execute × N
   POST tools/call rlm_end
   ```
6. **rlm_start в v1.26+:**
   - `query` — ОБЯЗАТЕЛЬНЫЙ параметр (описание задачи на естественном языке)
   - `path` — путь к конфигурации (или `project` для зарегистрированного проекта)
   - `effort` — глубина анализа: `low`, `medium` (default), `high`, `max`
   - `execution_timeout_seconds` — таймаут на один rlm_execute (default 45, max 300)

## Классификация хелперов по скорости (с индексом)

**INSTANT (<1мс, можно батчить 5-10 штук):**
`find_callers_context`, `find_call_hierarchy`, `extract_procedures`, `find_exports`, `find_event_subscriptions`, `find_scheduled_jobs`, `find_roles`, `find_register_movements`, `find_register_writers`, `find_attributes`, `find_predefined`, `find_defined_types`, `find_enum_values`, `get_object_full_structure`, `search_methods`, `search_objects`, `search_regions`, `search_module_headers`, `search`, `get_index_info`, `glob_files`, `tree`, `find_files`

**HYBRID (частично индекс + live):**
`find_functional_options` — 1-2 за батч

**LIVE (чтение файлов, по одному):**
`analyze_object`, `analyze_document_flow`, `find_based_on_documents`, `find_print_forms`, `read_procedure`, `extract_queries`, `code_metrics`, `parse_object_xml`, `parse_form`

## Парсинг ответов

Ответ SSE, пример:
```
event: message
data: {"jsonrpc":"2.0","id":2,"result":{"content":[{"type":"text","text":"{...}"}]}}
```

Для извлечения текста из result:
```powershell
$raw = Get-Content result.txt -Raw
$dataLine = ($raw -split "`n" | Where-Object { $_ -match "^data:" }) -replace "^data: ",""
$json = $dataLine | ConvertFrom-Json
$text = $json.result.content[0].text
```

Поле `text` содержит JSON-строку с `stdout` и `error`:
- `{"stdout": "...", "error": ""}` — успех, вывод в stdout
- `{"stdout": "", "error": "TimeoutError..."}` — timeout

## Обработка ошибок

| Ошибка | Причина | Решение |
|---|---|---|
| connection refused | Сервер не запущен | Запусти правильный exe (см. ниже) |
| 406 Not Acceptable | Нет Accept header | Добавь `Accept: application/json, text/event-stream` |
| Missing session ID | Старая версия без session ID | v1.26+ не требует; для старых — возьми из headers initialize |
| UTF-8 decode error (`can't decode byte 0xc7`) | Кириллица в bash curl inline | Запиши JSON в файл через Python, используй `curl -d @file.json` |
| `Invalid \escape` (Parse error) | Одинарные `\` в пути JSON | Используй `/` вместо `\` в путях, или Python `json.dumps()` |
| TimeoutError 45s | Нет SQLite-индекса | `rlm-bsl-index index build "путь"` |
| `Field required: query` | v1.26+ требует `query` в rlm_start | Добавь `"query":"описание задачи"` в arguments |
| Пустой результат find_module | Ищешь процедуру, а не объект | `find_module` ищет модули ОБЪЕКТОВ; для процедур → `search_methods()` |
| Только 21 хелпер | Запущен `.local\bin\rlm-tools-bsl.exe` v1.0.0 | Запусти `Python314\Scripts\rlm-tools-bsl.exe` v1.26.0 |
| grep guard error | grep на широком пути (`.`, `CommonModules`) | Сначала `find_module()` → grep по конкретному файлу |
| BOM в JSON файле | PowerShell `WriteAllText` с UTF8Encoding по умолчанию | Используй Python или `UTF8Encoding($false)` без BOM |

### Версии exe — КРИТИЧНО

| Путь | Версия | Хелперов | Индекс | FTS |
|---|---|---|---|---|
| `C:\Users\S12\.local\bin\rlm-tools-bsl.exe` | 1.0.0 | 21 | Нет | Нет |
| `C:\Users\S12\AppData\Local\Programs\Python\Python314\Scripts\rlm-tools-bsl.exe` | **1.26.0** | **60+** | **Да** | **Да** |

Если хелперы пропадают (нет `search`, `search_methods`, `find_call_hierarchy`) — проверь какой exe запущен через `rlm-tools-bsl.exe --version` или по количеству `available_functions` в ответе `rlm_start`.

## Связи

- 1c-role-spec
- role-dsl-spec
- role-guide
