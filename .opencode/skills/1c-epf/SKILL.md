---
name: 1c-epf
description: "Обзор семейства внешних обработок `.epf` и внешних отчётов `.erf`: подсказывает, какой атомарный скил взять — `epf-init`, `epf-build`, `epf-dump`, `epf-validate`, `epf-bsp-init`, `epf-bsp-add-command`, `erf-init`, `erf-build`, `erf-dump`, `erf-validate`. Агрегат нужен только для выбора, работу делает атомарный скил. Вход: пункт плана, в котором операция не названа. Выход: имя атомарного скила и порядок шагов. Граница: расширения конфигурации — `1c-extensions`, сама конфигурация — `1c-config`. Не применять, когда операция уже названа: вызывай атомарный скил напрямую."
---

# Внешние обработки и отчёты 1С (EPF/ERF)

## Decision tree

```
Создать новую обработку с нуля:
  → /epf-init <Name> — scaffold XML-исходников
  → Затем: /form-add, /skd-compile, /epf-build

Создать внешний отчёт:
  → /erf-init <Name> — scaffold ERF
  → Затем: /skd-compile (СКД), /erf-build

Собрать EPF из исходников:
  → /epf-build <Name> [SrcDir] [OutDir]
  → Подключение к базе: из .v8-project.json или временная база

Разобрать существующий EPF:
  → /epf-dump <EPF-файл> [OutputDir]

Интеграция с БСП (подключаемая обработка):
  → /epf-bsp-init — добавить СведенияОВнешнейОбработке()
  → /epf-bsp-add-command — добавить команду

Валидация:
  → /epf-validate или /erf-validate
```

## Ключевые правила

1. **Workflow EPF:** init → (form-add + skd-compile) → bsp-init → build → validate
2. **Workflow ERF:** erf-init → skd-compile → erf-build → erf-validate
3. **БСП-интеграция:** без `СведенияОВнешнейОбработке()` обработка не регистрируется в базе
4. **Ссылочные типы:** если в коде есть `CatalogRef.X` — сборка требует базу с конфигурацией (не временную)
5. **v8-project.json:** читай для определения v8path и параметров базы перед build

## EPF vs ERF

| | EPF (обработка) | ERF (отчёт) |
|---|---|---|
| Корневой XML | `<ExternalDataProcessor>` | `<ExternalReport>` |
| Может иметь СКД | Да (макет) | Да (основная схема) |
| Расширение файла | `.epf` | `.erf` |
| БСП-тип | `ДополнительнаяОбработка` | `ДополнительныйОтчет` |

## БСП-команды — типы назначений

| Тип | Описание |
|-----|----------|
| `ОткрытиеФормы` | Открытие формы обработки |
| `ВызовСерверногоМетода` | Серверное действие |
| `ЗаполнениеФормы` | Заполнение реквизитов документа |
| `ПечатнаяФорма` | Генерация печатной формы |
| `СозданиеСвязанныхОбъектов` | Ввод на основании |

## References (Read при необходимости)

- `references/epf-init.md` — scaffold, параметры
- `references/epf-build.md` — сборка, подключение к базе
- `references/epf-dump.md` — декомпиляция EPF в XML
- `references/epf-bsp-init.md` — добавление СведенияОВнешнейОбработке
- `references/epf-bsp-add-command.md` — добавление команд
- `references/epf-validate.md` — валидация EPF
- `references/erf-init.md` — scaffold внешнего отчёта
- `references/erf-build.md` — сборка ERF
- `references/erf-dump.md` — декомпиляция ERF
- `references/erf-validate.md` — валидация ERF
