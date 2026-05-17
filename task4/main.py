import os
import sys


def parse_arguments(arguments: list[str]) -> str:
    if len(arguments) != 1:
        raise ValueError("Ошибка: Ожидается ровно 1 аргумент (путь_к_файлу).")
    return arguments[0]


def load_numbers_file(file_path: str) -> list[int]:
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Ошибка: Файл не найден по пути '{file_path}'.")

    numbers = []
    with open(file_path, "r", encoding="utf-8") as file:
        for line in file:
            line_content = line.strip()
            if not line_content:
                continue
            try:
                numbers.append(int(line_content))
            except ValueError as error:
                raise ValueError(
                    f"Ошибка: Все строки в файле должны содержать целые числа. Найдено: '{line_content}'."
                ) from error

    if not numbers:
        raise ValueError("Ошибка: Файл пуст или не содержит чисел.")

    return numbers


def calculate_minimum_moves(numbers: list[int]) -> int:
    sorted_numbers = sorted(numbers)
    median = sorted_numbers[len(sorted_numbers) // 2]
    return sum(abs(num - median) for num in numbers)


def main() -> None:
    file_path = parse_arguments(sys.argv[1:])
    numbers = load_numbers_file(file_path)
    total_moves = calculate_minimum_moves(numbers)

    if total_moves > 20:
        print("20 ходов недостаточно для приведения всех элементов массива к одному числу")
    else:
        print(total_moves)


if __name__ == "__main__":
    main()
