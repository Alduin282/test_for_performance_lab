import os
import sys
from decimal import Decimal


def parse_arguments(arguments: list[str]) -> tuple[str, str]:
    if len(arguments) != 2:
        raise ValueError("Ошибка: Ожидается ровно 2 аргумента (путь_к_файлу_1 путь_к_файлу_2).")
    return arguments[0], arguments[1]


def parse_ellipse_file(file_path: str) -> tuple[Decimal, Decimal, Decimal, Decimal]:
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Ошибка: Файл эллипса не найден по пути '{file_path}'.")

    with open(file_path, "r", encoding="utf-8") as file:
        lines = [line.strip() for line in file if line.strip()]

    if len(lines) != 2:
        raise ValueError("Ошибка: Файл эллипса должен содержать ровно 2 строки с координатами.")

    try:
        center_x, center_y = map(Decimal, lines[0].split())
        radius_x, radius_y = map(Decimal, lines[1].split())
    except Exception as error:
        raise ValueError("Ошибка: Координаты эллипса должны быть рациональными числами.") from error

    if radius_x <= 0 or radius_y <= 0:
        raise ValueError("Ошибка: Радиусы эллипса должны быть строго больше нуля.")

    return center_x, center_y, radius_x, radius_y


def parse_points_file(file_path: str) -> list[tuple[Decimal, Decimal]]:
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Ошибка: Файл точек не найден по пути '{file_path}'.")

    with open(file_path, "r", encoding="utf-8") as file:
        lines = [line.strip() for line in file if line.strip()]

    if not lines:
        raise ValueError("Ошибка: Файл точек пуст.")

    if len(lines) > 100:
        raise ValueError("Ошибка: Количество точек должно быть в диапазоне от 1 до 100.")

    points = []
    for line in lines:
        try:
            point_x, point_y = map(Decimal, line.split())
            points.append((point_x, point_y))
        except Exception as error:
            raise ValueError("Ошибка: Координаты точек должны быть рациональными числами.") from error

    return points


def determine_point_position(
    point_x: Decimal,
    point_y: Decimal,
    center_x: Decimal,
    center_y: Decimal,
    radius_x: Decimal,
    radius_y: Decimal,
) -> int:
    left_hand_side = (point_x - center_x) ** 2 * radius_y**2 + (point_y - center_y) ** 2 * radius_x**2
    right_hand_side = radius_x**2 * radius_y**2

    if left_hand_side == right_hand_side:
        return 0
    elif left_hand_side < right_hand_side:
        return 1
    else:
        return 2


def main() -> None:
    ellipse_file_path, points_file_path = parse_arguments(sys.argv[1:])
    center_x, center_y, radius_x, radius_y = parse_ellipse_file(ellipse_file_path)
    points = parse_points_file(points_file_path)

    for point_x, point_y in points:
        position = determine_point_position(point_x, point_y, center_x, center_y, radius_x, radius_y)
        print(position)


if __name__ == "__main__":
    main()
