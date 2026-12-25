import unittest

from unittest.mock import Mock, patch

from src.home.orders.board import OrderBoard
from src.home.planner import Order
from src.home.reading import HomeReadError, ratio, zero_owned_totals


class ReadingRatioTests(unittest.TestCase):
    def test_normal_ratio_is_unchanged(self):
        for text, expected in (
            ("0/60", ("0", 60)),
            ("12/60", ("12", 60)),
            ("167/167", ("167", 167)),
            ("1.5K/2000", ("1.5K", 2000)),
            ("１２／６０", ("12", 60)),
        ):
            with self.subTest(text=text):
                self.assertEqual(ratio(text), expected)

    def test_zero_owned_totals_repairs_dropped_slash(self):
        for text, expected in (
            ("060", (60,)),
            ("0800", (800,)),
            ("0100", (100,)),
            ("0160", (60, 160)),
            ("0123", (23, 123)),
            ("0I60", (60,)),
            ("0l60", (60,)),
            ("0|60", (60,)),
        ):
            with self.subTest(text=text):
                self.assertEqual(zero_owned_totals(text), expected)

    def test_ambiguous_or_invalid_text_is_not_guessed(self):
        for text in ("", "123", "160", "000", "0/0", "0/", "/60", "0/abc"):
            with self.subTest(text=text):
                self.assertEqual(zero_owned_totals(text), ())
                self.assertIsNone(ratio(text))

    def test_order_board_uses_item_icon_to_resolve_zero_owned_ocr(self):
        board = OrderBoard(Mock())
        frame = object()
        item = 353005
        for tier, text, valid_total in ((3, "0160", 60), (2, "0160", 160)):
            with self.subTest(tier=tier):
                card = Mock(tier=tier, x=1398, y=314, ready=False, quantity=Mock(return_value=object()))
                card.identify.side_effect = lambda _frame, total: item if total == valid_total else None
                with patch("src.home.orders.board.recognize", return_value=[text]):
                    self.assertEqual(list(board._orders(frame, [card])), [Order(item, valid_total)])

    def test_order_board_never_guesses_between_two_identified_totals(self):
        board = OrderBoard(Mock())
        card = Mock(tier=2, x=1398, y=314, ready=False, quantity=Mock(return_value=object()))
        card.identify.return_value = 353005
        with (
            patch("src.home.orders.board.recognize", return_value=["0160"]),
            self.assertRaisesRegex(HomeReadError, "Unknown tier 2 order"),
        ):
            list(board._orders(object(), [card]))


if __name__ == "__main__":
    unittest.main()
