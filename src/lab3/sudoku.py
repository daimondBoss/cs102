import multiprocessing
import pathlib
import random
import time
import typing as tp

T = tp.TypeVar("T")


def group(values: tp.List[T], n: int) -> tp.List[tp.List[T]]:
    """
    Сгруппировать значения values в список, состоящий из списков по n элементов
    >>> group([1,2,3,4], 2)
    [[1, 2], [3, 4]]
    >>> group([1,2,3,4,5,6,7,8,9], 3)
    [[1, 2, 3], [4, 5, 6], [7, 8, 9]]
    """
    return [values[i : i + n] for i in range(0, len(values), n)]


def read_sudoku(path: tp.Union[str, pathlib.Path]) -> tp.List[tp.List[str]]:
    """Прочитать Судоку из указанного файла."""
    path = pathlib.Path(path)
    with path.open(encoding="utf-8") as f:
        puzzle = f.read()
    return create_grid(puzzle)


def create_grid(puzzle: str) -> tp.List[tp.List[str]]:
    digits = [c for c in puzzle if c in "123456789."]
    return group(digits, 9)


def display(grid: tp.List[tp.List[str]]) -> None:
    """Вывод Судоку."""
    width = 2
    line = "+".join(["-" * (width * 3)] * 3)
    for row in range(9):
        print(
            "".join(
                grid[row][col].center(width) + ("|" if str(col) in "25" else "")
                for col in range(9)
            )
        )
        if str(row) in "25":
            print(line)
    print()


def get_row(grid: tp.List[tp.List[str]], pos: tp.Tuple[int, int]) -> tp.List[str]:
    """Возвращает все значения для номера строки, указанной в pos."""
    row, _ = pos
    return grid[row]


def get_col(grid: tp.List[tp.List[str]], pos: tp.Tuple[int, int]) -> tp.List[str]:
    """Возвращает все значения для номера столбца, указанного в pos."""
    _, col = pos
    return [grid[r][col] for r in range(len(grid))]


def get_block(grid: tp.List[tp.List[str]], pos: tp.Tuple[int, int]) -> tp.List[str]:
    """Возвращает все значения из квадрата, в который попадает позиция pos."""
    row, col = pos
    block_row = row // 3
    block_col = col // 3
    return [
        grid[r][c]
        for r in range(block_row * 3, (block_row + 1) * 3)
        for c in range(block_col * 3, (block_col + 1) * 3)
    ]


def find_empty_positions(
    grid: tp.List[tp.List[str]],
) -> tp.Optional[tp.Tuple[int, int]]:
    """Найти первую свободную позицию в пазле."""
    for r in range(len(grid)):
        for c in range(len(grid[r])):
            if grid[r][c] == ".":
                return (r, c)
    return None


def find_possible_values(
    grid: tp.List[tp.List[str]], pos: tp.Tuple[int, int]
) -> tp.Set[str]:
    """Вернуть множество всех возможных значений для указанной позиции."""
    all_digits = set("123456789")
    used = set(get_row(grid, pos)) | set(get_col(grid, pos)) | set(get_block(grid, pos))
    return all_digits - used


def solve(
    grid: tp.List[tp.List[str]], shuffle_candidates: bool = False
) -> tp.Optional[tp.List[tp.List[str]]]:
    """Поиск решения для указанного пазла."""
    pos = find_empty_positions(grid)
    if not pos:
        return grid

    row, col = pos
    candidates = list(find_possible_values(grid, pos))
    if shuffle_candidates:
        random.shuffle(candidates)

    for val in candidates:
        grid[row][col] = val
        solution = solve(grid, shuffle_candidates=shuffle_candidates)
        if solution is not None:
            return solution
        grid[row][col] = "."
    return None


def check_solution(solution: tp.Optional[tp.List[tp.List[str]]]) -> bool:
    """Если решение solution верно, то вернуть True, в противном случае False."""
    if not solution or len(solution) != 9:
        return False

    digits = set("123456789")
    for r in range(9):
        row = get_row(solution, (r, 0))
        if len(row) != 9 or set(row) != digits:
            return False

    for c in range(9):
        col = get_col(solution, (0, c))
        if len(col) != 9 or set(col) != digits:
            return False

    for r in (0, 3, 6):
        for c in (0, 3, 6):
            block = get_block(solution, (r, c))
            if len(block) != 9 or set(block) != digits:
                return False

    return True


def generate_sudoku(N: int) -> tp.List[tp.List[str]]:
    """Генерация судоку, заполненного на N элементов."""
    empty_grid = [["." for _ in range(9)] for _ in range(9)]
    solution = solve(empty_grid, shuffle_candidates=True)
    if solution is None:
        raise RuntimeError("Не удалось сгенерировать заполненное поле Судоку")

    grid = [row[:] for row in solution]
    cells = [(r, c) for r in range(9) for c in range(9)]
    random.shuffle(cells)

    clues = max(0, min(81, N))
    remove_count = 81 - clues
    for r, c in cells[:remove_count]:
        grid[r][c] = "."

    return grid


def run_solve(filename: str) -> None:
    grid = read_sudoku(filename)
    start = time.perf_counter()
    solution = solve(grid)
    end = time.perf_counter()
    status = "OK" if check_solution(solution) else "FAIL"
    print(f"{filename} [{status}]: {end - start:.6f}s")


if __name__ == "__main__":
    processes = []
    for filename in ("puzzle1.txt", "puzzle2.txt", "puzzle3.txt"):
        p = multiprocessing.Process(target=run_solve, args=(filename,))
        p.start()
        processes.append(p)

    for p in processes:
        p.join()

