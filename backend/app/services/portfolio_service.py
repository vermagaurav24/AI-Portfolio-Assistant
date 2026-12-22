import json
from pathlib import Path

from pydantic import ValidationError
from app.models.portfolio import Portfolio

DATA_FILE = (
    Path(__file__).resolve().parent.parent
    / "data"
    / "portfolio.json"
)


def get_portfolio():
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as file:
            data = json.load(file)

        portfolio = Portfolio.model_validate(data)
        return portfolio

    except FileNotFoundError:
        raise RuntimeError("Portfolio data file not found")

    except json.JSONDecodeError:
        raise RuntimeError("Portfolio JSON contains invalid syntax")

    except ValidationError:
        raise RuntimeError("Portfolio data does not match the expected schema")
