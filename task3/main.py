import json
import os
import sys


def parse_arguments(arguments: list[str]) -> tuple[str, str, str]:
    if len(arguments) != 3:
        raise ValueError(
            "Ошибка: Ожидается ровно 3 аргумента (путь_к_tests.json путь_к_values.json путь_к_report.json)."
        )

    tests_file_path = arguments[0]
    values_file_path = arguments[1]
    report_file_path = arguments[2]

    return tests_file_path, values_file_path, report_file_path


def load_json_file(file_path: str) -> dict:
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Ошибка: Файл не найден по пути '{file_path}'.")

    try:
        with open(file_path, "r", encoding="utf-8") as file:
            return json.load(file)
    except json.JSONDecodeError as error:
        raise ValueError(f"Ошибка: Файл '{file_path}' имеет невалидный JSON формат.") from error


def extract_values_lookup(values_data: dict) -> dict[int, str]:
    if "values" not in values_data or not isinstance(values_data["values"], list):
        raise ValueError("Ошибка: Файл результатов должен содержать список 'values'.")

    values_lookup = {}
    for item in values_data["values"]:
        if not isinstance(item, dict) or "id" not in item:
            continue
        try:
            test_id = int(item["id"])
            values_lookup[test_id] = item.get("value", "")
        except (ValueError, TypeError):
            continue

    return values_lookup


def update_test_structure(current_node: any, values_lookup: dict[int, str]) -> None:
    if isinstance(current_node, dict):
        if "id" in current_node and "value" in current_node:
            try:
                test_id = int(current_node["id"])
                current_node["value"] = values_lookup.get(test_id, "")
            except (ValueError, TypeError):
                pass

        for value in current_node.values():
            update_test_structure(value, values_lookup)

    elif isinstance(current_node, list):
        for item in current_node:
            update_test_structure(item, values_lookup)


def main() -> None:
    tests_file_path, values_file_path, report_file_path = parse_arguments(sys.argv[1:])

    tests_data = load_json_file(tests_file_path)
    values_data = load_json_file(values_file_path)

    if "tests" not in tests_data or not isinstance(tests_data["tests"], list):
        raise ValueError("Ошибка: Файл структуры должен содержать список 'tests'.")

    values_lookup = extract_values_lookup(values_data)

    update_test_structure(tests_data, values_lookup)

    with open(report_file_path, "w", encoding="utf-8") as report_file:
        json.dump(tests_data, report_file, indent=2, ensure_ascii=False)


if __name__ == "__main__":
    main()
