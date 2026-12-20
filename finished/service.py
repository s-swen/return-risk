from copy import deepcopy
from typing import Iterable

from models import ServiceError


class RiskEngine:
    def evaluate(self, rating: int, value_cents: int, account_age_days: int) -> dict:
        if (
            type(rating) is not int
            or not 0 < rating <= 5
            or type(value_cents) is not int
            or value_cents < 0
            or type(account_age_days) is not int
            or account_age_days < 0
        ):
            raise ServiceError(400, "invalid_input")
        rating_points = {1: 40, 2: 30, 3: 20, 4: 10, 5: 0}[rating]
        value_points = 30 if value_cents >= 50000 else 15 if value_cents >= 10000 else 0
        age_points = (
            25 if account_age_days < 30 else 10 if account_age_days < 180 else 0
        )
        score = rating_points + value_points + age_points
        decision = (
            "reject" if score >= 60 else "manual_review" if score >= 30 else "approve"
        )
        result = {
            "score": score,
            "decision": decision,
            "components": {
                "rating": rating_points,
                "value": value_points,
                "age": age_points,
            },
        }
        return deepcopy(result)

    def evaluate_many(self, records: Iterable[dict]) -> list[dict]:
        results = []
        for record in records:
            try:
                if not isinstance(record, dict) or set(record) != {
                    "rating",
                    "value_cents",
                    "account_age_days",
                }:
                    raise ServiceError(400, "invalid_input")
                results.append({"result": self.evaluate(**record), "error": None})
            except ServiceError as error:
                results.append({"result": None, "error": 'invalid_input'})
        return deepcopy(results)
