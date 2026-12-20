import unittest
from service import RiskEngine
from models import ServiceError


class EvaluateInvalidInput(unittest.TestCase):
    """evaluate must reject bad input with ServiceError(400, "invalid_input")."""

    VALID = {"rating": 3, "value_cents": 500, "account_age_days": 60}

    CASES = [
        ("boolean rating", {"rating": True}),
        ("boolean value", {"value_cents": False}),
        ("boolean age", {"account_age_days": True}),
        ("float rating", {"rating": 3.0}),
        ("float value", {"value_cents": 500.0}),
        ("float age", {"account_age_days": 60.5}),
        ("string rating", {"rating": "3"}),
        ("string value", {"value_cents": "500"}),
        ("string age", {"account_age_days": "60"}),
        ("None rating", {"rating": None}),
        ("None value", {"value_cents": None}),
        ("None age", {"account_age_days": None}),
        ("rating below range", {"rating": 0}),
        ("rating above range", {"rating": 6}),
        ("negative value", {"value_cents": -1}),
        ("negative age", {"account_age_days": -1}),
    ]

    def test_invalid_input_raises_400(self):
        for label, override in self.CASES:
            with self.subTest(label):
                args = {**self.VALID, **override}
                with self.assertRaises(ServiceError) as ctx:
                    RiskEngine().evaluate(**args)
                self.assertEqual(ctx.exception.status, 400)
                self.assertEqual(ctx.exception.code, "invalid_input")


class EvaluateHappyPath(unittest.TestCase):
    """evaluate returns the documented decision and result shape for valid input."""

    DECISIONS = [
        ("score 60 rejects", (2, 50000, 180), 60, "reject"),
        ("score 30 needs manual review", (3, 500, 60), 30, "manual_review"),
        ("score 20 approves", (3, 500, 180), 20, "approve"),
    ]

    def test_decision_for_score(self):
        for label, args, score, decision in self.DECISIONS:
            with self.subTest(label):
                result = RiskEngine().evaluate(*args)
                self.assertEqual(result["score"], score)
                self.assertEqual(result["decision"], decision)

    def test_result_shape(self):
        result = RiskEngine().evaluate(2, 50000, 180)
        self.assertEqual(
            result,
            {
                "score": 60,
                "decision": "reject",
                "components": {"rating": 30, "value": 30, "age": 0},
            },
        )


class ComponentPoints(unittest.TestCase):
    """Each component follows the policy bands in the README's Component points section."""

    BASE = {"rating": 3, "value_cents": 0, "account_age_days": 365}

    RATING_CASES = [(1, 40), (2, 30), (3, 20), (4, 10), (5, 0)]

    VALUE_CASES = [
        (0, 0),
        (1, 0),
        (5000, 0),
        (9999, 0),
        (10000, 15),
        (25000, 15),
        (49999, 15),
        (50000, 30),
        (100000, 30),
        (10**9, 30),
    ]

    AGE_CASES = [
        (0, 25),
        (1, 25),
        (15, 25),
        (29, 25),
        (30, 10),
        (100, 10),
        (179, 10),
        (180, 0),
        (365, 0),
        (10000, 0),
    ]

    def test_rating_points(self):
        for rating, expected in self.RATING_CASES:
            with self.subTest(rating=rating):
                args = {**self.BASE, "rating": rating}
                result = RiskEngine().evaluate(**args)
                self.assertEqual(result["components"]["rating"], expected)

    def test_value_points(self):
        for value_cents, expected in self.VALUE_CASES:
            with self.subTest(value_cents=value_cents):
                args = {**self.BASE, "value_cents": value_cents}
                result = RiskEngine().evaluate(**args)
                self.assertEqual(result["components"]["value"], expected)

    def test_age_points(self):
        for account_age_days, expected in self.AGE_CASES:
            with self.subTest(account_age_days=account_age_days):
                args = {**self.BASE, "account_age_days": account_age_days}
                result = RiskEngine().evaluate(**args)
                self.assertEqual(result["components"]["age"], expected)


class ComponentPointsHappyPath(unittest.TestCase):
    """Happy-path component points, using the values you listed."""

    BASE = {"rating": 3, "value_cents": 0, "account_age_days": 365}

    def test_rating_points_match_input(self):
        cases = [(1, 40), (2, 30), (3, 20), (4, 10), (5, 0)]
        for rating, expected in cases:
            with self.subTest(rating=rating):
                result = RiskEngine().evaluate(**{**self.BASE, "rating": rating})
                self.assertEqual(result["components"]["rating"], expected)

    def test_value_points(self):
        cases = [(0, 0), (9999, 0), (10000, 15), (49999, 15), (50000, 30)]
        for value_cents, expected in cases:
            with self.subTest(value_cents=value_cents):
                result = RiskEngine().evaluate(
                    **{**self.BASE, "value_cents": value_cents}
                )
                self.assertEqual(result["components"]["value"], expected)

    def test_age_points(self):
        cases = [(0, 25), (29, 25), (30, 10), (179, 10), (180, 0), (365, 0)]
        for account_age_days, expected in cases:
            with self.subTest(account_age_days=account_age_days):
                result = RiskEngine().evaluate(
                    **{**self.BASE, "account_age_days": account_age_days}
                )
                self.assertEqual(result["components"]["age"], expected)


class EvaluateManyOrder(unittest.TestCase):
    """evaluate_many returns one result per item, in input order."""

    def test_mixed_batch_keeps_order(self):
        valid_first = {"rating": 5, "value_cents": 500, "account_age_days": 365}
        valid_second = {"rating": 1, "value_cents": 50000, "account_age_days": 10}
        records = [
            {"rating": 0, "value_cents": 100, "account_age_days": 30},
            valid_first,
            valid_second,
        ]
        results = RiskEngine().evaluate_many(records)
        self.assertEqual(
            results,
            [
                {"result": None, "error": "invalid_input"},
                {"result": RiskEngine().evaluate(**valid_first), "error": None},
                {"result": RiskEngine().evaluate(**valid_second), "error": None},
            ],
        )

    def test_iterator_exception_is_not_caught(self):
        valid = {"rating": 5, "value_cents": 500, "account_age_days": 365}

        def failing_records():
            yield valid
            raise RuntimeError("iterator failed")

        with self.assertRaises(RuntimeError):
            RiskEngine().evaluate_many(failing_records())


if __name__ == "__main__":
    unittest.main()
