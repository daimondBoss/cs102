import pathlib
import unittest

from src.lab3 import sudoku


class SudokuTestCase(unittest.TestCase):
    def test_group(self) -> None:
        self.assertEqual(sudoku.group([1, 2, 3, 4], 2), [[1, 2], [3, 4]])
        self.assertEqual(
            sudoku.group([1, 2, 3, 4, 5, 6, 7, 8, 9], 3),
            [[1, 2, 3], [4, 5, 6], [7, 8, 9]],
        )

    def test_solve_puzzles(self) -> None:
        base = pathlib.Path(__file__).resolve().parents[2] / "src" / "lab3"
        for name in ("puzzle1.txt", "puzzle2.txt", "puzzle3.txt"):
            grid = sudoku.read_sudoku(base / name)
            solution = sudoku.solve(grid)
            self.assertIsNotNone(solution)
            self.assertTrue(sudoku.check_solution(solution))

    def test_generate_sudoku(self) -> None:
        for clues, empty_expected in ((40, 41), (0, 81), (1000, 0)):
            grid = sudoku.generate_sudoku(clues)
            empty_count = sum(1 for row in grid for cell in row if cell == ".")
            self.assertEqual(empty_count, empty_expected)
            solution = sudoku.solve([row[:] for row in grid])
            self.assertIsNotNone(solution)
            self.assertTrue(sudoku.check_solution(solution))


if __name__ == "__main__":
    unittest.main()
