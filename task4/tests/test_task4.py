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


def test__example_one__executing_script__returns_expected_steps(script_path, tmp_path):
    # Arrange
    numbers_file = tmp_path / "numbers.txt"
    numbers_file.write_text("3\n6\n8\n9\n", encoding="utf-8")

    expected_output = "8"

    # Act
    returncode, stdout, stderr = run_command_with_robust_encoding([sys.executable, script_path, str(numbers_file)])

    # Assert
    assert returncode == 0
    assert stdout.strip().replace("\r\n", "\n") == expected_output


def test__example_two__executing_script__returns_insufficient_moves_message(script_path, tmp_path):
    # Arrange
    numbers_file = tmp_path / "numbers.txt"
    numbers_file.write_text("1\n16\n3\n20\n", encoding="utf-8")

    expected_output = "20 ходов недостаточно для приведения всех элементов массива к одному числу"

    # Act
    returncode, stdout, stderr = run_command_with_robust_encoding([sys.executable, script_path, str(numbers_file)])

    # Assert
    assert returncode == 0
    assert stdout.strip().replace("\r\n", "\n") == expected_output


def test__single_element__executing_script__returns_zero_moves(script_path, tmp_path):
    # Arrange
    numbers_file = tmp_path / "numbers.txt"
    numbers_file.write_text("10\n", encoding="utf-8")

    expected_output = "0"

    # Act
    returncode, stdout, stderr = run_command_with_robust_encoding([sys.executable, script_path, str(numbers_file)])

    # Assert
    assert returncode == 0
    assert stdout.strip().replace("\r\n", "\n") == expected_output


def test__all_equal__executing_script__returns_zero_moves(script_path, tmp_path):
    # Arrange
    numbers_file = tmp_path / "numbers.txt"
    numbers_file.write_text("5\n5\n5\n5\n5\n", encoding="utf-8")

    expected_output = "0"

    # Act
    returncode, stdout, stderr = run_command_with_robust_encoding([sys.executable, script_path, str(numbers_file)])

    # Assert
    assert returncode == 0
    assert stdout.strip().replace("\r\n", "\n") == expected_output


def test__missing_arguments__executing_script__fails_with_value_error(script_path):
    # Arrange
    arguments = []

    # Act
    returncode, stdout, stderr = run_command_with_robust_encoding([sys.executable, script_path] + arguments)

    # Assert
    assert returncode != 0
    assert "ValueError" in stderr
    assert "Ожидается ровно 1 аргумент" in stderr


def test__non_existent_file__executing_script__fails_with_file_not_found_error(script_path):
    # Arrange
    numbers_file = "non_existent_numbers.txt"

    # Act
    returncode, stdout, stderr = run_command_with_robust_encoding([sys.executable, script_path, numbers_file])

    # Assert
    assert returncode != 0
    assert "FileNotFoundError" in stderr
    assert "Файл не найден" in stderr


def test__invalid_file_content__executing_script__fails_with_value_error(script_path, tmp_path):
    # Arrange
    numbers_file = tmp_path / "numbers.txt"
    numbers_file.write_text("3\n6\neight\n9\n", encoding="utf-8")

    # Act
    returncode, stdout, stderr = run_command_with_robust_encoding([sys.executable, script_path, str(numbers_file)])

    # Assert
    assert returncode != 0
    assert "ValueError" in stderr
    assert "должны содержать целые числа" in stderr


def test__empty_file__executing_script__fails_with_value_error(script_path, tmp_path):
    # Arrange
    numbers_file = tmp_path / "numbers.txt"
    numbers_file.write_text("\n\n  \n", encoding="utf-8")

    # Act
    returncode, stdout, stderr = run_command_with_robust_encoding([sys.executable, script_path, str(numbers_file)])

    # Assert
    assert returncode != 0
    assert "ValueError" in stderr
    assert "Файл пуст или не содержит чисел" in stderr


def test__exactly_twenty_moves__executing_script__returns_twenty(script_path, tmp_path):
    # Arrange
    numbers_file = tmp_path / "numbers.txt"
    numbers_file.write_text("0\n20\n", encoding="utf-8")

    expected_output = "20"

    # Act
    returncode, stdout, stderr = run_command_with_robust_encoding([sys.executable, script_path, str(numbers_file)])

    # Assert
    assert returncode == 0
    assert stdout.strip().replace("\r\n", "\n") == expected_output


def test__negative_numbers__executing_script__returns_expected_steps(script_path, tmp_path):
    # Arrange
    numbers_file = tmp_path / "numbers.txt"
    numbers_file.write_text("-5\n-3\n-1\n1\n", encoding="utf-8")

    expected_output = "8"

    # Act
    returncode, stdout, stderr = run_command_with_robust_encoding([sys.executable, script_path, str(numbers_file)])

    # Assert
    assert returncode == 0
    assert stdout.strip().replace("\r\n", "\n") == expected_output
