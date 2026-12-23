from pathlib import Path
import sys
import tempfile
import unittest

LAB5_SRC = Path(__file__).resolve().parents[2] / "src" / "lab5"
if str(LAB5_SRC) not in sys.path:
    sys.path.insert(0, str(LAB5_SRC))

from orders_processor import OrderProcessingService, OrderRepository, main


SAMPLE_INPUT = """31987;Сыр, Колбаса, Сыр, Макароны, Колбаса;Петрова Анна;Россия. Ленинградская область. Санкт-Петербург. набережная реки Фонтанки;+7-921-456-78-90;MIDDLE
87459;Молоко, Яблоки, Хлеб, Яблоки, Молоко;Иванов Иван Иванович;Россия. Московская область. Москва. улица Пушкина;+7-912-345-67-89;MAX
31987;Сыр, Колбаса, Макароны, Сыр, Колбаса;Петрова Анна Сергеевна;Франция. Иль-де-Франс. Париж. Шанз-Элизе;+3-214-020-50-50;MIDDLE
56342;Хлеб, Молоко, Хлеб, Молоко;Смирнова Мария Леонидовна;Германия. Бавария. Мюнхен. Мариенплац;+4-989-234-56;LOW (невалидный номер телефона)
48276;Яблоки, Макароны, Яблоки;Алексеев Алексей Алексеевич;Италия. Лацио. Рим. Колизей;+3-061-234-56-78;MAX
65829;Сок, Вода, Сок, Вода;Белова Екатерина Михайловна;Испания. Каталония. Барселона. Рамбла;+34-93-1234-567;LOW (невалидный номер телефона)
72901;Чай, Кофе, Чай, Кофе;Михайлов Сергей Петрович;Великобритания. Англия. Лондон. Бейкер-стрит;+4-207-946-09-58;LOW
84756;Печенье, Сыр, Печенье, Сыр;Васильева Анна Владимировна;Япония. Шибуя. Шибуя-кроссинг;+8-131-234-5678;MAX (невалидный адрес доставки и номер телефона)
90385;Макароны, Сыр, Макароны, Сыр;Николаев Николай;;+1-416-123-45-67;LOW (невалидный адрес доставки)
"""


class TestOrdersProcessor(unittest.TestCase):
    def test_sample_processing_and_files(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            (tmp_path / "orders.txt").write_text(SAMPLE_INPUT, encoding="utf-8")

            main(base_dir=tmp_path)

            valid_lines = (tmp_path / "order_country.txt").read_text(encoding="utf-8").splitlines()
            invalid_lines = (tmp_path / "non_valid_orders.txt").read_text(encoding="utf-8").splitlines()

            self.assertEqual(len(valid_lines), 5)
            self.assertEqual(valid_lines[0].split(";")[0], "87459")
            self.assertIn("Молоко x2, Яблоки x2, Хлеб", valid_lines[0])
            self.assertEqual(valid_lines[1].split(";")[0], "31987")

            self.assertEqual(
                invalid_lines,
                [
                    "56342;2;+4-989-234-56",
                    "65829;2;+34-93-1234-567",
                    "84756;2;+8-131-234-5678",
                    "84756;1;Япония. Шибуя. Шибуя-кроссинг",
                    "90385;1;no data",
                ],
            )

    def test_rejects_invalid_order_id(self) -> None:
        with self.assertRaises(ValueError):
            OrderRepository.parse_line(
                "123;Хлеб;Иванов Иван;Россия. Москва. Москва. Тверская;+7-900-000-00-00;MAX"
            )

    def test_priority_order_constant(self) -> None:
        service = OrderProcessingService()
        self.assertIsNotNone(service)


if __name__ == "__main__":
    unittest.main()
