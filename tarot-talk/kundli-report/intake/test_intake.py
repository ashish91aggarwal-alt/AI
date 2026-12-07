"""Intake converter checks (Batch A2: money worry reaches the right area; debt=no drops Debt).
Fictional rows only. Run: python3 intake/test_intake.py"""
import os
import sys
from datetime import date

HERE = os.path.dirname(__file__)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "..", "astro-engine", "engine"))
import intake_to_args as IA                                          # noqa: E402
import problem_reading as PR                                         # noqa: E402

BASE = {"Consent": "Yes", "Full name": "Test Person", "Date of birth": "1990-01-01", "Time of birth": "10:00",
        "Where does this birth time come from?": "Birth certificate", "Place of birth (city, state, country)": "Jaipur, Rajasthan, India",
        "Where do you live now (city, country)": "Jaipur, India", "Gender": "Female", "Relationship": "Married", "Work": "Job",
        "Loans": "None", "Main money worry": "Saving", "Worry 1": "income stuck", "Remedy style": "Both", "Faith": "Hindu"}


def arg(args, k):
    return args[args.index(k) + 1] if k in args else None


def test_saving_worry_reaches_savings():
    args, _ = IA.convert(dict(BASE), date(2026, 12, 8))
    assert arg(args, "--debt") == "no"
    keys = PR.resolve(arg(args, "--problems"), "married", arg(args, "--debt"))
    assert "savings_retention" in keys and "debt_loans" not in keys, keys


def test_debt_worry_without_loan_is_asked_not_read():
    args, prof = IA.convert(dict(BASE, **{"Main money worry": "Debt"}), date(2026, 12, 8))
    assert "debt" not in arg(args, "--problems").lower()
    assert prof.get("ask_first")


def test_debt_with_loan():
    args, _ = IA.convert(dict(BASE, **{"Main money worry": "Debt", "Loans": "Personal loan"}), date(2026, 12, 8))
    assert arg(args, "--debt") == "yes"
    assert "debt_loans" in PR.resolve(arg(args, "--problems"), "married", "yes")


if __name__ == "__main__":
    for n, f in list(globals().items()):
        if n.startswith("test_"):
            f()
            print("ok", n)
