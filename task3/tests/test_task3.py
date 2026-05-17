import json
import os
import subprocess
import sys
import pytest


@pytest.fixture
def script_path():
    current_directory = os.path.dirname(os.path.abspath(__file__))
    return os.path.abspath(os.path.join(current_directory, "..", "main.py"))


def run_command_with_robust_encoding(command_args: list[str]) -> tuple[int, str, str]:
    result = subprocess.run(command_args, capture_output=True)

    stdout_str = ""
    for encoding in ("utf-8", "cp1251", "cp866"):
        try:
            stdout_str = result.stdout.decode(encoding)
            break
        except UnicodeDecodeError:
            continue
    if not stdout_str:
        stdout_str = result.stdout.decode("utf-8", errors="ignore")

    stderr_str = ""
    for encoding in ("utf-8", "cp1251", "cp866"):
        try:
            stderr_str = result.stderr.decode(encoding)
            break
        except UnicodeDecodeError:
            continue
    if not stderr_str:
        stderr_str = result.stderr.decode("utf-8", errors="ignore")

    return result.returncode, stdout_str, stderr_str


def test__example_inputs__executing_script__generates_correct_report(script_path, tmp_path):
    # Arrange
    tests_file = tmp_path / "tests.json"
    values_file = tmp_path / "values.json"
    report_file = tmp_path / "report.json"

    tests_structure = {
        "tests": [{"id": 1, "title": "Main test", "value": "", "values": [{"id": 2, "title": "Sub test", "value": ""}]}]
    }
    values_structure = {"values": [{"id": 1, "value": "passed"}, {"id": 2, "value": "failed"}]}

    tests_file.write_text(json.dumps(tests_structure), encoding="utf-8")
    values_file.write_text(json.dumps(values_structure), encoding="utf-8")

    # Act
    returncode, stdout, stderr = run_command_with_robust_encoding(
        [sys.executable, script_path, str(tests_file), str(values_file), str(report_file)]
    )

    # Assert
    with open(report_file, "r", encoding="utf-8") as file:
        generated_report = json.load(file)

    assert returncode == 0
    assert (
        generated_report["tests"][0]["value"] == "passed"
        and generated_report["tests"][0]["values"][0]["value"] == "failed"
    )


def test__missing_arguments__executing_script__fails_with_value_error(script_path):
    # Arrange
    arguments = ["tests.json", "values.json"]

    # Act
    returncode, stdout, stderr = run_command_with_robust_encoding([sys.executable, script_path] + arguments)

    # Assert
    assert returncode != 0
    assert "ValueError" in stderr
    assert "Ожидается ровно 3 аргумента" in stderr


def test__non_existent_files__executing_script__fails_with_file_not_found_error(script_path):
    # Arrange
    tests_file = "non_existent_tests.json"
    values_file = "non_existent_values.json"
    report_file = "report.json"

    # Act
    returncode, stdout, stderr = run_command_with_robust_encoding(
        [sys.executable, script_path, tests_file, values_file, report_file]
    )

    # Assert
    assert returncode != 0
    assert "FileNotFoundError" in stderr
    assert "Файл не найден" in stderr


def test__invalid_json_format__executing_script__fails_with_value_error(script_path, tmp_path):
    # Arrange
    tests_file = tmp_path / "tests.json"
    values_file = tmp_path / "values.json"
    report_file = tmp_path / "report.json"

    tests_file.write_text("{ corrupt json...", encoding="utf-8")
    values_file.write_text('{"values": []}', encoding="utf-8")

    # Act
    returncode, stdout, stderr = run_command_with_robust_encoding(
        [sys.executable, script_path, str(tests_file), str(values_file), str(report_file)]
    )

    # Assert
    assert returncode != 0
    assert "ValueError" in stderr
    assert "невалидный JSON формат" in stderr


def test__empty_tests_list__executing_script__fails_with_value_error(script_path, tmp_path):
    # Arrange
    tests_file = tmp_path / "tests.json"
    values_file = tmp_path / "values.json"
    report_file = tmp_path / "report.json"

    tests_structure = {"invalid_key": []}
    values_structure = {"values": []}

    tests_file.write_text(json.dumps(tests_structure), encoding="utf-8")
    values_file.write_text(json.dumps(values_structure), encoding="utf-8")

    # Act
    returncode, stdout, stderr = run_command_with_robust_encoding(
        [sys.executable, script_path, str(tests_file), str(values_file), str(report_file)]
    )

    # Assert
    assert returncode != 0
    assert "ValueError" in stderr
    assert "Файл структуры должен содержать список 'tests'" in stderr


def test__missing_values_list__executing_script__fails_with_value_error(script_path, tmp_path):
    # Arrange
    tests_file = tmp_path / "tests.json"
    values_file = tmp_path / "values.json"
    report_file = tmp_path / "report.json"

    tests_structure = {"tests": []}
    values_structure = {"invalid_key": []}

    tests_file.write_text(json.dumps(tests_structure), encoding="utf-8")
    values_file.write_text(json.dumps(values_structure), encoding="utf-8")

    # Act
    returncode, stdout, stderr = run_command_with_robust_encoding(
        [sys.executable, script_path, str(tests_file), str(values_file), str(report_file)]
    )

    # Assert
    assert returncode != 0
    assert "ValueError" in stderr
    assert "Файл результатов должен содержать список 'values'" in stderr
