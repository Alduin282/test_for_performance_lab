import os
import subprocess
import sys
import pytest


@pytest.fixture
def script_path():
    current_directory = os.path.dirname(os.path.abspath(__file__))
    return os.path.abspath(os.path.join(current_directory, "..", "main.py"))


def run_command_with_robust_encoding(command_args: list[str]) -> tuple[int, str, str]:
    """Запускает команду и декодирует вывод, поддерживая UTF-8, CP1251 и CP866."""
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


def test__example_inputs__executing_script__returns_expected_positions(script_path, tmp_path):
    # Arrange
    ellipse_file = tmp_path / "ellipse.txt"
    points_file = tmp_path / "points.txt"

    ellipse_file.write_text("0 0\n5 3\n", encoding="utf-8")
    points_file.write_text("0 3\n0 0\n6 0\n", encoding="utf-8")

    expected_output = "0\n1\n2"

    # Act
    returncode, stdout, stderr = run_command_with_robust_encoding(
        [sys.executable, script_path, str(ellipse_file), str(points_file)]
    )

    # Assert
    assert returncode == 0
    assert stdout.strip().replace("\r\n", "\n") == expected_output


def test__non_zero_center__executing_script__returns_expected_positions(script_path, tmp_path):
    # Arrange
    ellipse_file = tmp_path / "ellipse.txt"
    points_file = tmp_path / "points.txt"

    ellipse_file.write_text("1.0 1.0\n2.0 3.0\n", encoding="utf-8")
    points_file.write_text("3.0 1.0\n1.0 1.0\n3.1 1.0\n", encoding="utf-8")

    expected_output = "0\n1\n2"

    # Act
    returncode, stdout, stderr = run_command_with_robust_encoding(
        [sys.executable, script_path, str(ellipse_file), str(points_file)]
    )

    # Assert
    assert returncode == 0
    assert stdout.strip().replace("\r\n", "\n") == expected_output


def test__scientific_notation_exponents__executing_script__returns_expected_positions(script_path, tmp_path):
    # Arrange
    ellipse_file = tmp_path / "ellipse.txt"
    points_file = tmp_path / "points.txt"

    ellipse_file.write_text("0 0\n1e38 1e38\n", encoding="utf-8")
    points_file.write_text("1e38 0\n1e37 0\n1.1e38 0\n", encoding="utf-8")

    expected_output = "0\n1\n2"

    # Act
    returncode, stdout, stderr = run_command_with_robust_encoding(
        [sys.executable, script_path, str(ellipse_file), str(points_file)]
    )

    # Assert
    assert returncode == 0
    assert stdout.strip().replace("\r\n", "\n") == expected_output


def test__missing_arguments__executing_script__fails_with_value_error(
    script_path,
):
    # Arrange
    arguments = ["some_file.txt"]

    # Act
    returncode, stdout, stderr = run_command_with_robust_encoding(
        [sys.executable, script_path] + arguments
    )

    # Assert
    assert returncode != 0
    assert "ValueError" in stderr
    assert "Ошибка: Ожидается ровно 2 аргумента" in stderr


def test__non_existent_files__executing_script__fails_with_file_not_found_error(
    script_path,
):
    # Arrange
    ellipse_file = "non_existent_ellipse.txt"
    points_file = "non_existent_points.txt"

    # Act
    returncode, stdout, stderr = run_command_with_robust_encoding(
        [sys.executable, script_path, ellipse_file, points_file]
    )

    # Assert
    assert returncode != 0
    assert "FileNotFoundError" in stderr
    assert "Файл эллипса не найден" in stderr


def test__invalid_radii__executing_script__fails_with_value_error(script_path, tmp_path):
    # Arrange
    ellipse_file = tmp_path / "ellipse.txt"
    points_file = tmp_path / "points.txt"

    ellipse_file.write_text("0 0\n5.0 -3.0\n", encoding="utf-8")
    points_file.write_text("0 0\n", encoding="utf-8")

    # Act
    returncode, stdout, stderr = run_command_with_robust_encoding(
        [sys.executable, script_path, str(ellipse_file), str(points_file)]
    )

    # Assert
    assert returncode != 0
    assert "ValueError" in stderr
    assert "Радиусы эллипса должны быть строго больше нуля" in stderr


def test__too_many_points__executing_script__fails_with_value_error(script_path, tmp_path):
    # Arrange
    ellipse_file = tmp_path / "ellipse.txt"
    points_file = tmp_path / "points.txt"

    ellipse_file.write_text("0 0\n5 3\n", encoding="utf-8")
    point_lines = "\n".join("0 0" for _ in range(101))
    points_file.write_text(point_lines, encoding="utf-8")

    # Act
    returncode, stdout, stderr = run_command_with_robust_encoding(
        [sys.executable, script_path, str(ellipse_file), str(points_file)]
    )

    # Assert
    assert returncode != 0
    assert "ValueError" in stderr
    assert "Количество точек должно быть в диапазоне от 1 до 100" in stderr


def test__non_numeric_ellipse_file__executing_script__fails_with_value_error(script_path, tmp_path):
    # Arrange
    ellipse_file = tmp_path / "ellipse.txt"
    points_file = tmp_path / "points.txt"

    ellipse_file.write_text("0 0\n5.0 three\n", encoding="utf-8")
    points_file.write_text("0 0\n", encoding="utf-8")

    # Act
    returncode, stdout, stderr = run_command_with_robust_encoding(
        [sys.executable, script_path, str(ellipse_file), str(points_file)]
    )

    # Assert
    assert returncode != 0
    assert "ValueError" in stderr
    assert "Координаты эллипса должны быть рациональными числами" in stderr


def test__non_numeric_points_file__executing_script__fails_with_value_error(script_path, tmp_path):
    # Arrange
    ellipse_file = tmp_path / "ellipse.txt"
    points_file = tmp_path / "points.txt"

    ellipse_file.write_text("0 0\n5.0 3.0\n", encoding="utf-8")
    points_file.write_text("0 zero\n", encoding="utf-8")

    # Act
    returncode, stdout, stderr = run_command_with_robust_encoding(
        [sys.executable, script_path, str(ellipse_file), str(points_file)]
    )

    # Assert
    assert returncode != 0
    assert "ValueError" in stderr
    assert "Координаты точек должны быть рациональными числами" in stderr


def test__empty_points_file__executing_script__fails_with_value_error(script_path, tmp_path):
    # Arrange
    ellipse_file = tmp_path / "ellipse.txt"
    points_file = tmp_path / "points.txt"

    ellipse_file.write_text("0 0\n5 3\n", encoding="utf-8")
    points_file.write_text("\n", encoding="utf-8")

    # Act
    returncode, stdout, stderr = run_command_with_robust_encoding(
        [sys.executable, script_path, str(ellipse_file), str(points_file)]
    )

    # Assert
    assert returncode != 0
    assert "ValueError" in stderr
    assert "Файл точек пуст" in stderr


def test__invalid_ellipse_file_format__executing_script__fails_with_value_error(script_path, tmp_path):
    # Arrange
    ellipse_file = tmp_path / "ellipse.txt"
    points_file = tmp_path / "points.txt"

    ellipse_file.write_text("0 0\n5 3\n5 3\n", encoding="utf-8")
    points_file.write_text("0 0\n", encoding="utf-8")

    # Act
    returncode, stdout, stderr = run_command_with_robust_encoding(
        [sys.executable, script_path, str(ellipse_file), str(points_file)]
    )

    # Assert
    assert returncode != 0
    assert "ValueError" in stderr
    assert "Файл эллипса должен содержать ровно 2 строки с координатами" in stderr


def test__very_small_radius__executing_script__returns_expected_positions(script_path, tmp_path):
    # Arrange
    ellipse_file = tmp_path / "ellipse.txt"
    points_file = tmp_path / "points.txt"

    ellipse_file.write_text("0 0\n1e-38 1e-38\n", encoding="utf-8")
    points_file.write_text("1e-38 0\n0.9e-38 0\n1.1e-38 0\n", encoding="utf-8")

    expected_output = "0\n1\n2"

    # Act
    returncode, stdout, stderr = run_command_with_robust_encoding(
        [sys.executable, script_path, str(ellipse_file), str(points_file)]
    )

    # Assert
    assert returncode == 0
    assert stdout.strip().replace("\r\n", "\n") == expected_output


def test__point_almost_on_boundary__executing_script__returns_expected_classification(script_path, tmp_path):
    # Arrange
    ellipse_file = tmp_path / "ellipse.txt"
    points_file = tmp_path / "points.txt"

    ellipse_file.write_text("0 0\n5 5\n", encoding="utf-8")
    points_file.write_text("5.0000000001 0\n5 0\n4.9999999999 0\n", encoding="utf-8")

    expected_output = "2\n0\n1"

    # Act
    returncode, stdout, stderr = run_command_with_robust_encoding(
        [sys.executable, script_path, str(ellipse_file), str(points_file)]
    )

    # Assert
    assert returncode == 0
    assert stdout.strip().replace("\r\n", "\n") == expected_output
