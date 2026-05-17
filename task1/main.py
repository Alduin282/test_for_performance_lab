import sys


def get_circular_array_path(array_size: int, interval_length: int) -> str:
    path_elements = []
    current_index = 0

    while True:
        path_elements.append(str(current_index + 1))

        next_index = (current_index + interval_length - 1) % array_size

        if next_index == 0:
            break

        current_index = next_index

    return "".join(path_elements)


def main() -> None:
    arguments = sys.argv[1:]

    if len(arguments) != 4:
        raise ValueError("Ошибка: Ожидается ровно 4 аргумента (n1 m1 n2 m2).")

    try:
        array_sizes = [int(arguments[0]), int(arguments[2])]
        interval_lengths = [int(arguments[1]), int(arguments[3])]
    except ValueError as error:
        raise ValueError("Ошибка: Все аргументы должны быть целыми числами.") from error

    for size, length in zip(array_sizes, interval_lengths):
        if size <= 0 or length <= 0:
            raise ValueError("Ошибка: Параметры n и m должны быть строго больше нуля.")

    combined_path = ""
    for array_size, interval_length in zip(array_sizes, interval_lengths):
        combined_path += get_circular_array_path(array_size, interval_length)

    print(combined_path, end="")


if __name__ == "__main__":
    main()
