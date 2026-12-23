from __future__ import annotations

from collections import Counter
from pathlib import Path
from typing import Iterable, Set


MOVIES_PATH = Path("movies.csv")
HISTORY_PATH = Path("history.csv")


class MovieCatalog:
    def __init__(self, titles: dict[int, str]) -> None:
        self._titles = dict(titles)

    @classmethod
    def from_csv(cls, path: Path) -> MovieCatalog:
        titles: dict[int, str] = {}
        for raw_line in path.read_text(encoding="utf-8").splitlines():
            line = raw_line.strip()
            if not line:
                continue
            movie_id_str, title = line.split(",", 1)
            titles[int(movie_id_str.strip())] = title.strip()
        return cls(titles)

    def get_title(self, movie_id: int) -> str | None:
        return self._titles.get(movie_id)


class WatchHistoryRepository:
    def __init__(self, histories: list[list[int]]) -> None:
        self._histories = [list(h) for h in histories]

    @classmethod
    def from_csv(cls, path: Path) -> WatchHistoryRepository:
        histories: list[list[int]] = []
        for raw_line in path.read_text(encoding="utf-8").splitlines():
            line = raw_line.strip()
            if not line:
                continue
            ids = [int(part.strip()) for part in line.split(",") if part.strip()]
            histories.append(ids)
        return cls(histories)

    @property
    def all_histories(self) -> list[list[int]]:
        return self._histories

    def total_views_count(self) -> Counter[int]:
        counts: Counter[int] = Counter()
        for user_history in self._histories:
            counts.update(user_history)
        return counts


class RecommendationEngine:
    def __init__(
        self,
        catalog: MovieCatalog,
        history: WatchHistoryRepository,
        weighted: bool = True,
    ) -> None:
        self._catalog = catalog
        self._history = history
        self._weighted = weighted

    def recommend(self, target_watched: Set[int]) -> str | None:
        if not target_watched:
            return None

        candidate_movies: set[int] = set()
        weights_by_movie: dict[int, float] = {}
        target_size = len(target_watched)

        for user_history in self._history.all_histories:
            unique_user_movies = set(user_history)
            overlap = len(unique_user_movies & target_watched)

            # Целочисленная проверка "хотя бы половина" без погрешности float
            if overlap * 2 >= target_size:
                weight = (overlap / target_size) if self._weighted else 1.0
                for movie_id in unique_user_movies:
                    if movie_id not in target_watched:
                        candidate_movies.add(movie_id)
                        weights_by_movie[movie_id] = weights_by_movie.get(movie_id, 0.0) + weight

        if not candidate_movies:
            return None

        total_views = self._history.total_views_count()
        best_movie_id = max(
            candidate_movies,
            key=lambda movie_id: (
                total_views.get(movie_id, 0),
                weights_by_movie.get(movie_id, 0.0),
                -movie_id,
            ),
        )
        return self._catalog.get_title(best_movie_id)


def parse_ids(line: str) -> set[int]:
    if not line.strip():
        return set()
    return {int(part.strip()) for part in line.split(",") if part.strip()}


def main() -> None:
    catalog = MovieCatalog.from_csv(MOVIES_PATH)
    history = WatchHistoryRepository.from_csv(HISTORY_PATH)
    engine = RecommendationEngine(catalog, history, weighted=True)

    user_input = input().strip()
    target_watched = parse_ids(user_input)
    recommendation = engine.recommend(target_watched)
    if recommendation is not None:
        print(recommendation)


if __name__ == "__main__":
    main()
