import os
import subprocess
import sys
import pytest


@pytest.fixture
def script_path():
    current_directory = os.path.dirname(os.path.abspath(__file__))
    return os.path.abspath(os.path.join(current_directory, "..", "main.py"))


def test__example_one_inputs__executing_script__returns_expected_path(
    script_path,
):
    # Arrange
    first_array_size = "6"
    first_interval_length = "3"
    second_array_size = "5"
    second_interval_length = "4"

    arguments = [
        first_array_size,
        first_interval_length,
        second_array_size,
        second_interval_length,
    ]
    expected_output = "13514253"

    # Act
    result = subprocess.run(
        [sys.executable, script_path] + arguments,
        capture_output=True,
        text=True,
        check=True,
    )

    # Assert
    assert result.stdout.strip() == expected_output


def test__example_two_inputs__executing_script__returns_expected_path(
    script_path,
):
    # Arrange
    first_array_size = "4"
    first_interval_length = "2"
    second_array_size = "6"
    second_interval_length = "4"

    arguments = [
        first_array_size,
        first_interval_length,
        second_array_size,
        second_interval_length,
    ]
    expected_output = "123414"

    # Act
    result = subprocess.run(
        [sys.executable, script_path] + arguments,
        capture_output=True,
        text=True,
        check=True,
    )

    # Assert
    assert result.stdout.strip() == expected_output


def test__single_element_array_and_interval__executing_script__returns_one_for_both(
    script_path,
):
    # Arrange
    first_array_size = "1"
    first_interval_length = "1"
    second_array_size = "1"
    second_interval_length = "1"

    arguments = [
        first_array_size,
        first_interval_length,
        second_array_size,
        second_interval_length,
    ]
    expected_output = "11"

    # Act
    result = subprocess.run(
        [sys.executable, script_path] + arguments,
        capture_output=True,
        text=True,
        check=True,
    )

    # Assert
    assert result.stdout.strip() == expected_output


def test__array_size_five_and_interval_one__executing_script__returns_one_for_both(
    script_path,
):
    # Arrange
    first_array_size = "5"
    first_interval_length = "1"
    second_array_size = "5"
    second_interval_length = "1"

    arguments = [
        first_array_size,
        first_interval_length,
        second_array_size,
        second_interval_length,
    ]
    expected_output = "11"

    # Act
    result = subprocess.run(
        [sys.executable, script_path] + arguments,
        capture_output=True,
        text=True,
        check=True,
    )

    # Assert
    assert result.stdout.strip() == expected_output


def test__prime_sizes_with_coprime_intervals__executing_script__returns_correct_path(
    script_path,
):
    # Arrange
    first_array_size = "3"
    first_interval_length = "3"
    second_array_size = "5"
    second_interval_length = "3"

    arguments = [
        first_array_size,
        first_interval_length,
        second_array_size,
        second_interval_length,
    ]
    expected_output = "13213524"

    # Act
    result = subprocess.run(
        [sys.executable, script_path] + arguments,
        capture_output=True,
        text=True,
        check=True,
    )

    # Assert
    assert result.stdout.strip() == expected_output


def test__interval_larger_than_array_size__executing_script__returns_one_for_both(
    script_path,
):
    # Arrange
    first_array_size = "3"
    first_interval_length = "4"
    second_array_size = "5"
    second_interval_length = "6"

    arguments = [
        first_array_size,
        first_interval_length,
        second_array_size,
        second_interval_length,
    ]
    expected_output = "11"

    # Act
    result = subprocess.run(
        [sys.executable, script_path] + arguments,
        capture_output=True,
        text=True,
        check=True,
    )

    # Assert
    assert result.stdout.strip() == expected_output


def test__interval_equal_to_array_size__executing_script__returns_correct_path(
    script_path,
):
    # Arrange
    first_array_size = "3"
    first_interval_length = "3"
    second_array_size = "4"
    second_interval_length = "4"

    arguments = [
        first_array_size,
        first_interval_length,
        second_array_size,
        second_interval_length,
    ]
    expected_output = "1321432"

    # Act
    result = subprocess.run(
        [sys.executable, script_path] + arguments,
        capture_output=True,
        text=True,
        check=True,
    )

    # Assert
    assert result.stdout.strip() == expected_output


def test__less_arguments_than_required__executing_script__fails_with_error(
    script_path,
):
    # Arrange
    arguments = ["6", "3", "5"]

    # Act
    result = subprocess.run(
        [sys.executable, script_path] + arguments,
        capture_output=True,
        text=True,
        check=False,
    )

    # Assert
    assert result.returncode != 0


def test__more_arguments_than_required__executing_script__fails_with_error(
    script_path,
):
    # Arrange
    arguments = ["6", "3", "5", "4", "2"]

    # Act
    result = subprocess.run(
        [sys.executable, script_path] + arguments,
        capture_output=True,
        text=True,
        check=False,
    )

    # Assert
    assert result.returncode != 0


def test__non_integer_arguments__executing_script__fails_with_error(
    script_path,
):
    # Arrange
    arguments = ["6", "three", "5", "4"]

    # Act
    result = subprocess.run(
        [sys.executable, script_path] + arguments,
        capture_output=True,
        text=True,
        check=False,
    )

    # Assert
    assert result.returncode != 0


def test__zero_or_negative_arguments__executing_script__fails_with_error(
    script_path,
):
    # Arrange
    arguments = ["6", "3", "-5", "4"]

    # Act
    result = subprocess.run(
        [sys.executable, script_path] + arguments,
        capture_output=True,
        text=True,
        check=False,
    )

    # Assert
    assert result.returncode != 0
