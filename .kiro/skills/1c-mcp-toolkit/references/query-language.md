# 1C Query Language Reference

Complete reference for composing queries executed via `execute_query`.

## Contents

- [Query structure](#query-structure)
- [Table names](#table-names)
- [Virtual tables](#virtual-tables)
- [Field selection](#field-selection)
- [WHERE and operators](#where-and-operators)
- [Joins](#joins)
- [Grouping and totals](#grouping-and-totals)
- [Temporary tables](#temporary-tables)
- [Parameters](#parameters)
- [Functions](#functions)
- [Optimization rules](#optimization-rules)

---

## Query Structure

```
ВЫБРАТЬ [РАЗРЕШЕННЫЕ] [РАЗЛИЧНЫЕ] [ПЕРВЫЕ <N>]
    <field list>
ИЗ <data sources>
[ГДЕ <condition>]
[СГРУППИРОВАТЬ ПО <fields>]
[ИМЕЮЩИЕ <condition>]
[ОБЪЕДИНИТЬ [ВСЕ] ВЫБРАТЬ ...]
[УПОРЯДОЧИТЬ ПО <fields> [ВОЗР | УБЫВ]]
[ИТОГИ <aggregates> ПО [ОБЩИЕ] <control points>]
```

| Keyword | Meaning |
|---------|---------|
| `ВЫБРАТЬ` | SELECT |
| `РАЗРЕШЕННЫЕ` | Respect RLS (use by default) |
| `РАЗЛИЧНЫЕ` | DISTINCT |
| `ПЕРВЫЕ N` | Return first N rows (no LIMIT keyword) |
| `ИЗ` | FROM |
| `ГДЕ` | WHERE |
| `СГРУППИРОВАТЬ ПО` | GROUP BY |
| `ИМЕЮЩИЕ` | HAVING |
| `ОБЪЕДИНИТЬ [ВСЕ]` | UNION [ALL] |
| `УПОРЯДОЧИТЬ ПО` | ORDER BY. `ВОЗР`=ASC, `УБЫВ`=DESC |
| `ИТОГИ` | TOTALS |

---

## Table Names

### Real tables

| Object type | Pattern | Example |
|-------------|---------|---------|
| Catalog | `Справочник.<Name>` | `Справочник.Номенклатура` |
| Document | `Документ.<Name>` | `Документ.РеализацияТоваровУслуг` |
| Document tabular section | `Документ.<Name>.<Section>` | `Документ.РеализацияТоваровУслуг.Товары` |
| Accumulation register | `РегистрНакопления.<Name>` | `РегистрНакопления.ОстаткиТоваров` |
| Information register | `РегистрСведений.<Name>` | `РегистрСведений.КурсыВалют` |
| Accounting register | `РегистрБухгалтерии.<Name>` | `РегистрБухгалтерии.Хозрасчетный` |
| Chart of accounts | `ПланСчетов.<Name>` | `ПланСчетов.Хозрасчетный` |
| Chart of characteristic types | `ПланВидовХарактеристик.<Name>` | `ПланВидовХарактеристик.ВидыСубконто` |
| Calculation register | `РегистрРасчета.<Name>` | `РегистрРасчета.Начисления` |
| Business process | `БизнесПроцесс.<Name>` | `БизнесПроцесс.Согласование` |
| Task | `Задача.<Name>` | `Задача.ЗадачаИсполнителя` |

### Enum values and predefined items

```
ЗНАЧЕНИЕ(Перечисление.ТипыЦен.Оптовая)
ЗНАЧЕНИЕ(Справочник.Валюты.USD)
ЗНАЧЕНИЕ(Справочник.Контрагенты.ПустаяСсылка)
```

### Table aliases

```
Справочник.Номенклатура КАК Товары
```

---

## Virtual Tables

Computed on-the-fly from register data. **Always pass filter conditions as virtual table parameters, NOT in WHERE.**

### Accumulation register

```
-- Current balances:
РегистрНакопления.ОстаткиТоваров.Остатки(, Номенклатура = &Ном)

-- Balances at date:
РегистрНакопления.ОстаткиТоваров.Остатки(&Дата, Склад = &Склад)

-- Turnovers:
РегистрНакопления.ОстаткиТоваров.Обороты(&НачДата, &КонДата, , Номенклатура = &Ном)

-- Balances and turnovers:
РегистрНакопления.ОстаткиТоваров.ОстаткиИОбороты(&НачДата, &КонДата, , , Номенклатура = &Ном)
```

### Resource suffixes

| Virtual table | Suffix | Example |
|---------------|--------|---------|
| `.Остатки()` | `<Res>Остаток` | `КоличествоОстаток` |
| `.Обороты()` | `<Res>Оборот` | `КоличествоОборот` |
| `.ОстаткиИОбороты()` | `НачальныйОстаток`, `Приход`, `Расход`, `Оборот`, `КонечныйОстаток` | `КоличествоКонечныйОстаток` |

### Information register

```
-- Latest values:
РегистрСведений.КурсыВалют.СрезПоследних(&Дата, Валюта = &Валюта)

-- Earliest values:
РегистрСведений.КурсыВалют.СрезПервых(&Дата, Валюта = &Валюта)
```

---

## Field Selection

- `*` selects all real fields (not virtual)
- Aliases: `<expr> КАК <Alias>`
- Dot notation for nested: `Товары.Номенклатура.Наименование`

### Compound-type fields — use ВЫРАЗИТЬ

```
-- BAD: joins to all possible Регистратор tables
ВЫБРАТЬ Регистратор.Номер ИЗ РегистрНакопления.ОстаткиТоваров

-- GOOD: single join
ВЫБРАТЬ ВЫРАЗИТЬ(Регистратор КАК Документ.РеализацияТоваровУслуг).Номер
ИЗ РегистрНакопления.ОстаткиТоваров
ГДЕ Регистратор ССЫЛКА Документ.РеализацияТоваровУслуг
```

### NULL handling

- `ЕСТЬNULL(field, default)` for LEFT JOIN fields
- Check: `ЕСТЬ NULL` / `НЕ ЕСТЬ NULL` (not `= NULL`)

---

## WHERE and Operators

| Operator | Syntax |
|----------|--------|
| Equals | `=` |
| Not equals | `<>` |
| AND | `И` |
| OR | `ИЛИ` |
| NOT | `НЕ` |
| Range | `МЕЖДУ X И Y` |
| In list | `В (val1, val2)` |
| In subquery | `В (ВЫБРАТЬ ...)` |
| NULL check | `ЕСТЬ NULL` / `НЕ ЕСТЬ NULL` |
| Type check | `ССЫЛКА Документ.Реализация...` |
| Pattern | `ПОДОБНО "шаблон"` (`%` any, `_` one char) |
| CASE | `ВЫБОР КОГДА ... ТОГДА ... ИНАЧЕ ... КОНЕЦ` |

Precedence: `НЕ` > `И` > `ИЛИ`. Use parentheses.

### Hierarchical catalogs

```
-- Direct children:
ГДЕ Родитель = &Родитель

-- All nested levels:
ГДЕ Ссылка В ИЕРАРХИИ (&Группа)

-- Only leaf items / only groups:
ГДЕ ЭтоГруппа = ЛОЖЬ / ИСТИНА
```

---

## Joins

| Type | Syntax |
|------|--------|
| Inner | `ВНУТРЕННЕЕ СОЕДИНЕНИЕ ... ПО` |
| Left | `ЛЕВОЕ [ВНЕШНЕЕ] СОЕДИНЕНИЕ ... ПО` |
| Right | `ПРАВОЕ [ВНЕШНЕЕ] СОЕДИНЕНИЕ ... ПО` |
| Full | `ПОЛНОЕ [ВНЕШНЕЕ] СОЕДИНЕНИЕ ... ПО` |

**NEVER use nested joins** (join of subquery with joins inside). Use temporary tables instead.

---

## Grouping and Totals

### GROUP BY

```
ВЫБРАТЬ Контрагент, СУММА(СуммаДокумента) КАК Итого
ИЗ Документ.РеализацияТоваровУслуг
СГРУППИРОВАТЬ ПО Контрагент
ИМЕЮЩИЕ СУММА(СуммаДокумента) > 1000
```

Every non-aggregated field in SELECT must appear in GROUP BY.

### TOTALS

```
ИТОГИ СУММА(СуммаДокумента) ПО ОБЩИЕ, Контрагент
```

---

## Temporary Tables

```
ВЫБРАТЬ Ссылка КАК Номенклатура
ПОМЕСТИТЬ ВТ_Товары
ИЗ Справочник.Номенклатура
ГДЕ Наименование ПОДОБНО &Маска
ИНДЕКСИРОВАТЬ ПО Номенклатура
;
ВЫБРАТЬ Ост.Номенклатура, Ост.КоличествоОстаток
ИЗ РегистрНакопления.ОстаткиТоваров.Остатки(, Номенклатура В (ВЫБРАТЬ Номенклатура ИЗ ВТ_Товары)) КАК Ост
```

Rules:
- Separate queries with `;`
- `ПОМЕСТИТЬ <Name>` creates temp table
- `ИНДЕКСИРОВАТЬ ПО <field>` for tables >1000 rows used in joins
- Never create/drop temp tables in a loop

---

## Parameters

Syntax: `&ParamName`. Passed via `execute_query` params field.

```
ВЫБРАТЬ * ИЗ Справочник.Контрагенты ГДЕ Наименование ПОДОБНО &Маска
-- params: {"Маска": "%Рога%"}
```

### Reference parameters

Pass object_description from previous query results:

```
ГДЕ Контрагент = &Контрагент
-- params: {"Контрагент": {"_objectRef": true, "УникальныйИдентификатор": "...", "ТипОбъекта": "СправочникСсылка.Контрагенты"}}
```

---

## Functions

### Aggregate

`СУММА`, `СРЕДНЕЕ`, `МИНИМУМ`, `МАКСИМУМ`, `КОЛИЧЕСТВО(*)`, `КОЛИЧЕСТВО(РАЗЛИЧНЫЕ ...)`

### Date

`ГОД()`, `КВАРТАЛ()`, `МЕСЯЦ()`, `ДЕНЬ()`, `ДЕНЬНЕДЕЛИ()`, `ЧАС()`, `МИНУТА()`, `СЕКУНДА()`, `НАЧАЛОПЕРИОДА()`, `КОНЕЦПЕРИОДА()`, `ДОБАВИТЬКДАТЕ()`, `РАЗНОСТЬДАТ()`

### String

`ПОДСТРОКА(str, start, len)`, `ДЛИНАСТРОКИ(str)`

### Type

`ВЫРАЗИТЬ(expr КАК Type)` — type casting. Primitive types: `ЧИСЛО(len, prec)`, `СТРОКА(len)`, `БУЛЕВО`, `ДАТА`

### Logical

`ЕСТЬNULL(field, default)`, `ВЫБОР КОГДА ... ТОГДА ... КОНЕЦ`

---

## Optimization Rules

1. **ИЛИ (OR) breaks indexes** — replace with `В (...)` or `ОБЪЕДИНИТЬ ВСЕ`
2. **Use ВЫРАЗИТЬ for compound types** — prevents implicit JOINs to all tables
3. **Virtual table params, not WHERE** — critical for register performance
4. **No nested joins** — use temp tables instead
5. **Index temp tables** — `ИНДЕКСИРОВАТЬ ПО` for tables >1000 rows
6. **ПОДОБНО without leading wildcard** — `"%text"` prevents index use
7. **CASE only in additional conditions** — not in main indexed WHERE
