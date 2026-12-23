from pathlib import Path
import sys
import unittest

LAB4_SRC = Path(__file__).resolve().parents[2] / "src" / "lab4"
if str(LAB4_SRC) not in sys.path:
    sys.path.insert(0, str(LAB4_SRC))


from sokol_recommender import (
    MovieCatalog,
    RecommendationEngine,
    WatchHistoryRepository,
    parse_ids,
)


class TestSokolRecommender(unittest.TestCase):
    def setUp(self) -> None:
        self.catalog = MovieCatalog(
            {
                1: "Мстители: Финал",
                2: "Хатико",
                3: "Дюна",
                4: "Унесенные призраками",
            }
        )
        self.history = WatchHistoryRepository(
            [
                [2, 1, 3],
                [1, 4, 3],
                [2, 2, 2, 2, 2, 3],
            ]
        )

    def test_recommends_dune_for_example_input(self) -> None:
        engine = RecommendationEngine(self.catalog, self.history, weighted=False)
        self.assertEqual(engine.recommend({2, 4}), "Дюна")

    def test_weighted_mode_prefers_higher_overlap(self) -> None:
        catalog = MovieCatalog({1: "A", 2: "B", 3: "C", 4: "D", 5: "E"})
        repo = WatchHistoryRepository(
            [
                [1, 4],      # совпадение 1/2 (вес 0.5)
                [1, 2, 5],   # совпадение 2/2 (вес 1.0)
            ]
        )
        engine = RecommendationEngine(catalog, repo, weighted=True)
        self.assertEqual(engine.recommend({1, 2}), "E")

    def test_returns_none_when_all_candidates_watched(self) -> None:
        engine = RecommendationEngine(self.catalog, self.history, weighted=True)
        self.assertIsNone(engine.recommend({1, 2, 3, 4}))

    def test_returns_none_for_empty_input(self) -> None:
        engine = RecommendationEngine(self.catalog, self.history, weighted=True)
        self.assertIsNone(engine.recommend(set()))

    def test_parse_ids(self) -> None:
        self.assertEqual(parse_ids("2, 4"), {2, 4})
        self.assertEqual(parse_ids("   "), set())


if __name__ == "__main__":
    unittest.main()
