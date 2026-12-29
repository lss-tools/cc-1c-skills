# -*- coding: utf-8 -*-
"""
Пакетное создание тестового документа со всеми заполненными реквизитами.

Назначение: создаёт тестовый документ указанного типа, предварительно заполняя
пустые справочники тестовыми данными. Полезно для тестирования форм, отчётов,
проверки прав и отладки.

Алгоритм:
  1. Получить метаданные документа (все реквизиты, типы, табличные части)
  2. Проверить каждый ссылочный справочник — есть ли в нём элементы
  3. В пустых справочниках — создать по одному тестовому элементу
  4. Создать документ, заполнив все реквизиты (кроме табличных частей)

Использование:
  python create_test_document.py [--base-url URL] [--doc-type ИМЯ] [--dry-run] [--step STEP]

Примеры:
  python create_test_document.py                          # Документ.ВСО на localhost:6003
  python create_test_document.py --doc-type Анкета        # другой документ
  python create_test_document.py --base-url http://host:6003 --doc-type ВСО
  python create_test_document.py --step catalogs          # только справочники
  python create_test_document.py --step document          # только документ (справочники уже есть)
  python create_test_document.py --dry-run                # показать план без записи

Требования:
  - 1C MCP Toolkit запущен и доступен по указанному URL
  - Опасные операции (Записать) разрешены в настройках Toolkit
  - Python 3.7+ (используется только stdlib)

Ограничения:
  - Табличные части не заполняются (только реквизиты шапки)
  - Для справочников с обработчиками ПередЗаписью применяется ОбменДанными.Загрузка = Истина
  - Тестовые значения — условные, не привязаны к реальным данным
"""

import argparse
import json
import re
import sys
import urllib.request

DEFAULT_BASE_URL = "http://localhost:6003"
DEFAULT_DOC_TYPE = "ВСО"

CATALOG_TEST_NAMES = {
    "АктуальныеПроизводственныеОбъединения": ("Тестовое ПО", "Тестовое производственное объединение"),
    "Ведомства": ("Газпром газнадзор", "Газпром газнадзор"),
    "ВидыВозмещенияУщерба": ("Полное возмещение", "Полное возмещение ущерба"),
    "ВидыИзоляции": ("Битумная", "Битумная изоляция"),
    "ВидыОчага": ("Коррозионный", "Коррозионный очаг"),
    "ВидыПригрузки": ("Грунтовая", "Грунтовая пригрузка"),
    "ВидыПроисшествий": ("Разрыв", "Разрыв трубопровода"),
    "ВидыЭХЗ": ("Катодная защита", "Катодная электрохимическая защита"),
    "ГОСТ": ("ГОСТ 8731-74", "ГОСТ 8731-74 Трубы стальные бесшовные"),
    "Грунт": ("Пучинистый", "Пучинистый грунт"),
    "Должности": ("Инженер", None),
    "ЗащитаТрубопровода": ("Изоляционное покрытие", "Изоляционное покрытие трубопровода"),
    "ЗоныКоррозийнойОпасности": ("Высокая опасность", "Зона высокой коррозионной опасности"),
    "Изготовители": ("ТМК", "ТМК Трубная Металлургическая Компания"),
    "ИсточникиОтказов": ("Труба", "Труба линейной части"),
    "КатегорииУчастков": ("Категория В", "Категория В участка"),
    "КонструкцияИзоляции": ("Двухслойная", "Двухслойная конструкция изоляции"),
    "КонфигурацияКонструкции": ("Стандартная", "Стандартная конфигурация"),
    "МаркаСтали": ("17Г1С", "17Г1С по ГОСТ 19281"),
    "МетодыИспытаний": ("Гидравлический", "Гидравлическое испытание"),
    "МетодыУкладки": ("Подземная", "Подземная укладка"),
    "МетодыУстранения": ("Врезка катушки", "Врезка катушки"),
    "Организации": ("ООО ГазСтрой", "ООО ГазСтрой Сервис"),
    "ПоложенияУчасткаТрубопровода": ("Подземное", "Подземное положение"),
    "ПриродаПроисшествия": ("Коррозия", "Коррозионное разрушение"),
    "СостояниеИзоляции": ("Удовлетворительное", "Удовлетворительное состояние изоляции"),
    "Сотрудники": ("Иванов И.И.", None),
    "Телемеханика": ("СКАДА", "Система СКАДА телемеханики"),
    "ТерУпрРостехнадзор": ("Северо-Западное УТН", "Северо-Западное управление Ростехнадзора"),
    "ТехническиеПричины": ("Коррозионный износ", "Коррозионный износ стенки трубы"),
    "ТипыИзоляции": ("Мастичная", "Мастичная изоляция"),
    "ТипыОчага": ("Наружный", "Наружный очаг коррозии"),
    "ХарактерИзлома": ("Хрупкий", "Хрупкий излом"),
    "ХарактерПроисшествия": ("Разрушение", "Разрушение с выходом продукта"),
    "ЭлементыОборудования": ("Катушка", "Катушка трубопровода"),
}

SOTRUDNIKI_FIO = {"Фамилия": "Иванов", "Имя": "Иван", "Отчество": "Иванович"}


def api_call(base_url, endpoint, payload):
    url = f"{base_url}/api/{endpoint}"
    data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(
        url, data=data, headers={"Content-Type": "application/json"}
    )
    try:
        with urllib.request.urlopen(req, timeout=180) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except Exception as e:
        return {"success": False, "error": str(e)}


def get_document_metadata(base_url, doc_type):
    """Получить структуру документа: реквизиты и их типы."""
    result = api_call(base_url, "get_metadata", {
        "filter": f"Документ.{doc_type}",
        "sections": ["properties"]
    })
    if not result["success"]:
        print(f"  ОШИБКА получения метаданных: {result['error']}")
        sys.exit(1)
    return result["data"]


def parse_attributes(metadata_text):
    """Разобрать текст метаданных в структурированный список реквизитов."""
    attrs = []
    in_attrs = False
    in_tabular = False

    for line in metadata_text.split("\n"):
        line = line.strip()
        if '"Реквизиты"' in line and '"Стандартный"' in line:
            in_attrs = True
            continue
        if '"ТабличныеЧасти"' in line:
            in_attrs = False
            in_tabular = True
            continue
        if in_tabular:
            continue

        if in_attrs and line.startswith("  "):
            parts = line.strip().split(",")
            if len(parts) >= 4:
                name = parts[0].strip()
                attr_type = ",".join(parts[2:-1]).strip().strip('"')
                is_standard = parts[-1].strip() == "true"
                if not is_standard:
                    attrs.append({"name": name, "type": attr_type})
    return attrs


def classify_type(type_str):
    """Классифицировать тип реквизита."""
    if "СправочникСсылка." in type_str:
        catalog = type_str.split("СправочникСсылка.")[-1]
        return ("catalog_ref", catalog)
    if "ПеречислениеСсылка." in type_str:
        enum = type_str.split("ПеречислениеСсылка.")[-1]
        return ("enum_ref", enum)
    if type_str == "Булево":
        return ("bool", None)
    if type_str.startswith("Дата(ДатаВремя)"):
        return ("datetime", None)
    if type_str.startswith("Дата(Дата)"):
        return ("date", None)
    if type_str.startswith("Число"):
        return ("number", type_str)
    if type_str.startswith("Строка"):
        return ("string", type_str)
    return ("unknown", type_str)


def check_catalog_has_elements(base_url, catalog_name):
    """Проверить, есть ли элементы в справочнике."""
    result = api_call(base_url, "execute_code", {
        "code": f'Запрос = Новый Запрос("ВЫБРАТЬ ПЕРВЫЕ 1 Ссылка ИЗ Справочник.{catalog_name}"); Результат = XMLСтрока(Запрос.Выполнить().Выбрать().Количество() > 0)'
    })
    if result["success"]:
        return "true" in str(result["data"]).lower()
    return False


def get_enum_values(base_url, enum_name):
    """Получить значения перечисления."""
    result = api_call(base_url, "get_metadata", {
        "filter": f"Перечисление.{enum_name}",
        "sections": ["predefined"]
    })
    if result["success"]:
        values = []
        for line in str(result["data"]).split("\n"):
            if '"ЗначенияПеречисления"' in line:
                continue
            match = re.match(r'\s+(\w+),', line)
            if match and line.strip().count(",") >= 1:
                val = line.strip().split(",")[0].strip()
                if val and val not in ('"Имя"', '"Синоним"'):
                    values.append(val)
        return values
    return []


def generate_test_value(attr_type_info, attr_name, counter):
    """Сгенерировать тестовое значение для реквизита."""
    kind, detail = attr_type_info

    if kind == "number":
        if "Год" in attr_name:
            return "2020"
        if "Количество" in attr_name or "Число" in attr_name:
            return "5"
        if "Дефектов" in attr_name:
            return "2"
        if "Травмированные" in attr_name:
            return "1"
        if "Диаметр" in attr_name:
            return "1420.00"
        if "Толщина" in attr_name:
            return "18.70"
        if "Давление" in attr_name:
            return "5.50"
        if "Температура" in attr_name:
            return "10.00"
        if "Ущерб" in attr_name or "Стоимость" in attr_name:
            return "350.00"
        if "Глубина" in attr_name:
            return "1.60"
        if "Длина" in attr_name or "Протяженность" in attr_name:
            return "25.00"
        if "Время" in attr_name:
            return "24.00"
        if "Уровень" in attr_name:
            return "85.00"
        if "Скорость" in attr_name:
            return "0.12"
        if "Потенциал" in attr_name:
            return "-0.85"
        if "Зона" in attr_name or "Разлет" in attr_name:
            return "50.00"
        if "Расстояние" in attr_name:
            return "45.00"
        if "Производительность" in attr_name:
            return "100.00"
        if "км" in attr_name.lower() or "Км" in attr_name:
            return "150.50"
        return f"{counter + 1}.00"

    if kind == "string":
        if "Километр" in attr_name or "Пикет" in attr_name:
            return '"км 150+500"'
        if "Номер" in attr_name:
            return f'"ТСТ-2025-{counter:03d}"'
        if "Описание" in attr_name or "Текст" in attr_name or "Примечание" in attr_name:
            return '"Тестовое значение"'
        if "Сведения" in attr_name or "Уроки" in attr_name:
            return '"Тестовые данные"'
        if "Наименование" in attr_name:
            return '"Тестовый орган"'
        if "РегНом" in attr_name:
            return '"А01-12345-0001"'
        if "Источник" in attr_name:
            return '"АИСУ ПБ"'
        if "Устранение" in attr_name:
            return '"Устранены"'
        if "Давление" in attr_name:
            return '"5.5"'
        if "Наработка" in attr_name:
            return '"360"'
        if "Диагностика" in attr_name:
            return '"Ультразвуковая толщинометрия"'
        if "Неметаллические" in attr_name:
            return '"Не обнаружены"'
        if "ПСД" in attr_name:
            return '"Рабочий проект"'
        if "Прочие" in attr_name:
            return '"Не выявлены"'
        return f'"Тест {counter}"'

    if kind == "date":
        return "Дата(2025, 5, 1)"

    if kind == "datetime":
        return "Дата(2025, 5, 10, 8, 0, 0)"

    if kind == "bool":
        return "Ложь"

    return None


def create_catalogs(base_url, catalogs_to_create, dry_run=False):
    """Создать тестовые элементы в пустых справочниках."""
    if not catalogs_to_create:
        print("  Все справочники уже заполнены.")
        return

    print(f"  Справочников для создания: {len(catalogs_to_create)}")

    if dry_run:
        for cat, name in sorted(catalogs_to_create.items()):
            print(f"    {cat} -> \"{name}\"")
        return

    lines = ["Счётчик = 0;", 'Ошибки = "";']
    for cat, names in sorted(catalogs_to_create.items()):
        short_name, full_name = names if isinstance(names, tuple) else (names, None)
        lines.append("Попытка")
        lines.append(f"  Н = Справочники.{cat}.СоздатьЭлемент();")
        lines.append(f'  Н.Наименование = "{short_name}";')
        if cat == "Сотрудники":
            for field, val in SOTRUDNIKI_FIO.items():
                lines.append(f'  Н.{field} = "{val}";')
        if full_name:
            lines.append(f'  Н.НаименованиеПолное = "{full_name}";')
        lines.append("  Н.ОбменДанными.Загрузка = Истина;")
        lines.append("  Н.Записать();")
        lines.append("  Счётчик = Счётчик + 1;")
        lines.append("Исключение")
        lines.append(f'  Ошибки = Ошибки + "{cat}: " + ОписаниеОшибки() + Символы.ПС;')
        lines.append("КонецПопытки;")

    lines.append('Результат = "Создано: " + XMLСтрока(Счётчик) + ", Ошибки: " + ?(СтрДлина(Ошибки) = 0, "нет", Ошибки);')

    code = "\n".join(lines)
    result = api_call(base_url, "execute_code", {"code": code})
    if result["success"]:
        print(f"  {result['data']}")
    else:
        print(f"  ОШИБКА: {result['error']}")
        sys.exit(1)


def create_document(base_url, doc_type, attrs, catalog_refs, enum_first_values, dry_run=False):
    """Создать документ с заполненными реквизитами."""
    lines = []

    used_catalogs = set()
    for attr in attrs:
        kind, detail = classify_type(attr["type"])
        if kind == "catalog_ref":
            used_catalogs.add(detail)

    for cat in sorted(used_catalogs):
        var = f"Рф_{cat[:30]}"
        lines.append(f'З = Новый Запрос("ВЫБРАТЬ ПЕРВЫЕ 1 Ссылка ИЗ Справочник.{cat}");')
        lines.append(f"В = З.Выполнить().Выбрать();")
        lines.append(f"Если В.Следующий() Тогда {var} = В.Ссылка; Иначе {var} = Справочники.{cat}.ПустаяСсылка(); КонецЕсли;")

    lines.append(f"Док = Документы.{doc_type}.СоздатьДокумент();")
    lines.append("Док.Дата = ТекущаяДата();")

    counter = 0
    filled = 0
    for attr in attrs:
        counter += 1
        kind, detail = classify_type(attr["type"])

        if kind == "catalog_ref":
            var = f"Рф_{detail[:30]}"
            lines.append(f"Док.{attr['name']} = {var};")
            filled += 1
        elif kind == "enum_ref":
            values = enum_first_values.get(detail, [])
            if values:
                lines.append(f"Док.{attr['name']} = Перечисления.{detail}.{values[0]};")
                filled += 1
        else:
            val = generate_test_value((kind, detail), attr["name"], counter)
            if val:
                lines.append(f"Док.{attr['name']} = {val};")
                filled += 1

    lines.append("Док.Записать();")
    lines.append(f'Результат = "Документ {doc_type} создан, номер " + Док.Номер + ", дата " + Формат(Док.Дата, "ДФ=dd.MM.yyyy") + ", реквизитов заполнено: {filled}";')

    if dry_run:
        print(f"  Реквизитов будет заполнено: {filled} из {len(attrs)}")
        print(f"  Справочников используется: {len(used_catalogs)}")
        return

    code = "\n".join(lines)
    result = api_call(base_url, "execute_code", {"code": code})
    if result["success"]:
        print(f"  {result['data']}")
    else:
        print(f"  ОШИБКА: {result['error']}")
        sys.exit(1)


def main():
    parser = argparse.ArgumentParser(
        description="Создание тестового документа 1С со всеми заполненными реквизитами"
    )
    parser.add_argument("--base-url", default=DEFAULT_BASE_URL,
                        help=f"URL MCP Toolkit (default: {DEFAULT_BASE_URL})")
    parser.add_argument("--doc-type", default=DEFAULT_DOC_TYPE,
                        help=f"Имя документа (default: {DEFAULT_DOC_TYPE})")
    parser.add_argument("--dry-run", action="store_true",
                        help="Показать план без записи в базу")
    parser.add_argument("--step", choices=["catalogs", "document", "all"], default="all",
                        help="Какой шаг выполнить (default: all)")
    args = parser.parse_args()

    print("=" * 60)
    print(f"  Создание тестового документа: Документ.{args.doc_type}")
    print(f"  Сервер: {args.base_url}")
    if args.dry_run:
        print("  РЕЖИМ: dry-run (без записи)")
    print("=" * 60)

    print("\n[1/4] Получение метаданных документа...")
    metadata = get_document_metadata(args.base_url, args.doc_type)
    attrs = parse_attributes(metadata)
    print(f"  Реквизитов (не стандартных): {len(attrs)}")

    catalogs = set()
    enums = set()
    for attr in attrs:
        kind, detail = classify_type(attr["type"])
        if kind == "catalog_ref":
            catalogs.add(detail)
        elif kind == "enum_ref":
            enums.add(detail)

    print(f"  Уникальных справочников: {len(catalogs)}")
    print(f"  Уникальных перечислений: {len(enums)}")

    print("\n[2/4] Проверка справочников...")
    empty_catalogs = {}
    for cat in sorted(catalogs):
        has = check_catalog_has_elements(args.base_url, cat)
        if not has:
            name = CATALOG_TEST_NAMES.get(cat, f"Тест {cat}")
            empty_catalogs[cat] = name
            print(f"  ПУСТ: {cat} -> создадим \"{name}\"")
        else:
            print(f"  OK:   {cat}")

    print(f"\n[3/4] Создание элементов справочников ({len(empty_catalogs)} шт.)...")
    if args.step in ("catalogs", "all"):
        create_catalogs(args.base_url, empty_catalogs, dry_run=args.dry_run)
    else:
        print("  Пропущено (--step document)")

    print("\n[4/4] Получение значений перечислений и создание документа...")
    enum_values = {}
    for enum in sorted(enums):
        vals = get_enum_values(args.base_url, enum)
        enum_values[enum] = vals
        print(f"  Перечисление {enum}: {vals[:3]}{'...' if len(vals) > 3 else ''}")

    if args.step in ("document", "all"):
        create_document(args.base_url, args.doc_type, attrs, catalogs, enum_values, dry_run=args.dry_run)
    else:
        print("  Пропущено (--step catalogs)")

    print("\n" + "=" * 60)
    print("  ГОТОВО!")
    print("=" * 60)


if __name__ == "__main__":
    main()
