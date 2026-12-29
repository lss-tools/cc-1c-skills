---
name: 1c-roles-subsystems
description: "Обзор семейства ролей и подсистем: подсказывает, какой атомарный скил взять — `role-compile` собрать роль из JSON-DSL, `role-edit` правка прав, `role-info` чтение прав, `role-validate` проверка, `rlm-tools` для RLS, `subsystem-compile`, `subsystem-edit`, `subsystem-info`, `subsystem-validate`. Агрегат нужен только для выбора, работу делает атомарный скил. Вход: пункт плана про права, RLS или состав подсистем. Выход: имя атомарного скила и порядок шагов. Граница: это файлы конфигурации, а не живая база. Администрирование пользователей, профилей и групп доступа ни один скил не делает — задача исполнителя. Не применять, когда операция названа."
---

# Роли и подсистемы 1С

## Decision tree

```
РОЛИ:
  Создать роль с нуля:
    → /role-compile — JSON DSL → Roles/Имя.xml + Rights.xml
    → Автоматически регистрирует в Configuration.xml

  Проверить существующую роль:
    → /role-info <ConfigPath> <RoleName>

  Валидация:
    → /role-validate <ConfigPath>

ПОДСИСТЕМЫ:
  Создать подсистему:
    → /subsystem-compile — JSON → Subsystems/Имя.xml
    → Автоматически регистрирует в Configuration.xml

  Изменить состав подсистемы:
    → /subsystem-edit — add/remove объекты

  Информация:
    → /subsystem-info <ConfigPath> <SubsystemName>

  Валидация:
    → /subsystem-validate <ConfigPath>
```

## Роли — JSON DSL

```json
{
  "name": "ЧтениеДокументов",
  "synonym": "Чтение документов",
  "objects": [
    "Catalog.Номенклатура: @view",
    "Document.Реализация: @view",
    "InformationRegister.Цены: Read"
  ]
}
```

### Пресеты

| Пресет | Права |
|--------|-------|
| `@view` | Read, View (+InputByString для справочников; Use+View для обработок) |
| `@edit` | CRUD + Interactive* + Posting (для документов) |

### Shorthand-формат objects

```
"Catalog.X: @view"                    — пресет
"Document.X: Read, Update"            — явные права
"InformationRegister.X: Read, Update" — регистр
```

### Объектная форма (продвинутая)

```json
{
  "name": "Document.Продажа",
  "preset": "view",
  "rights": { "Delete": false },
  "rls": { "Read": "#Шаблон(\"\")" }
}
```

## Подсистемы — JSON DSL

```json
{
  "name": "Продажи",
  "synonym": "Продажи",
  "includeInCommandInterface": true,
  "content": [
    "Catalog.Контрагенты",
    "Document.Реализация",
    "Report.ОтчетПоПродажам"
  ]
}
```

### Операции subsystem-edit

| Операция | Value | Описание |
|----------|-------|----------|
| `add` | `Type.Name` (batch `;;`) | Добавить объект в состав |
| `remove` | `Type.Name` (batch `;;`) | Убрать объект из состава |

## Подводные камни

- Роли: для WebService/HTTPService пресеты не определены — используй явные: `"WebService.X: Use"`
- `setForNewObjects: true` — автоматически даёт права на новые объекты (осторожно!)
- Подсистема: объект должен существовать в Configuration.xml (сначала meta-compile)
- Вложенные подсистемы: `parent` в JSON DSL подсистемы

## References (Read при необходимости)

- `references/role-compile.md` — компиляция роли, JSON DSL, пресеты
- `references/role-dsl-spec.md` — полная спецификация DSL прав
- `references/role-info.md` — анализ существующей роли
- `references/role-validate.md` — валидация ролей
- `references/subsystem-compile.md` — компиляция подсистемы
- `references/subsystem-edit.md` — добавление/удаление объектов
- `references/subsystem-info.md` — анализ подсистемы
- `references/subsystem-validate.md` — валидация подсистем
