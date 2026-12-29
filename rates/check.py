#!/usr/bin/env python3
"""Checks cards.json. Run it before every push: python3 check.py"""
import datetime as dt
import json
import pathlib
import sys

CATEGORIES = set("dining groceries gas flights hotels travel transit streaming drugstore entertainment homeImprovement "
                 "departmentStore phone superstore warehouse online other".split())
CARD = {"id", "name", "issuer", "network", "checked", "secondHand", "source", "annualFee", "foreignFee", "baseRate", "currency", "rules", "finish"}
CARD_OPTIONAL = {"pointsNeed", "note"}
RULE = {"id", "rate"}
RULE_OPTIONAL = {"categories", "merchants", "cap", "usOnly", "onlineOnly", "needsActivation", "starts", "ends"}
STALE_DAYS = 60

problems, notes = [], []


def need(ok, message):
    if not ok:
        problems.append(message)


def number(x, low, high):
    return isinstance(x, (int, float)) and not isinstance(x, bool) and low <= x <= high


def day(text, where):
    try:
        if len(text) == 10:
            return dt.date.fromisoformat(text)
    except (TypeError, ValueError):
        pass
    problems.append(f"{where}: {text!r} is not a day like 2027-01-31")


def keys(thing, required, optional, where):
    need(not required - thing.keys(), f"{where}: missing {sorted(required - thing.keys())}")
    need(not thing.keys() - required - optional, f"{where}: unknown {sorted(thing.keys() - required - optional)}")


def main():
    data = json.loads((pathlib.Path(__file__).parent / "cards.json").read_text(encoding="utf-8"))
    today = dt.date.today()
    need(data["schema"] == 1, "schema must be 1")
    updated = day(data["updated"], "updated")
    ids, rule_ids = [], []
    for c in data["cards"]:
        cid = c.get("id", "?")
        ids.append(cid)
        keys(c, CARD, CARD_OPTIONAL, cid)
        need(c.get("network") in {"visa", "mastercard", "amex", "discover"}, f"{cid}: network")
        need(c.get("currency") in {"cash", "points"}, f"{cid}: currency")
        need(str(c.get("source", "")).startswith("https://"), f"{cid}: source must be https")
        need(isinstance(c.get("secondHand"), bool), f"{cid}: secondHand must be true or false")
        need(number(c.get("baseRate"), 0, 20), f"{cid}: baseRate")
        need(number(c.get("foreignFee"), 0, 0.1), f"{cid}: foreignFee is a fraction, 0.03 means 3%")
        need(number(c.get("annualFee"), 0, 10000), f"{cid}: annualFee")
        checked = day(c.get("checked"), cid)
        if checked:
            need(checked <= today + dt.timedelta(days=1), f"{cid}: checked is in the future")
            need(not updated or checked <= updated, f"{cid}: checked is later than updated")
            if (today - checked).days > STALE_DAYS:
                notes.append(f"{cid}: last checked {checked}")
        for r in c.get("rules", []):
            rid = r.get("id", f"{cid}/?")
            rule_ids.append(rid)
            keys(r, RULE, RULE_OPTIONAL, rid)
            need(number(r.get("rate"), 0.1, 20), f"{rid}: rate")
            need(r.get("categories") or r.get("merchants"), f"{rid}: needs categories or merchants")
            need(set(r.get("categories", [])) <= CATEGORIES, f"{rid}: unknown category")
            if cap := r.get("cap"):
                keys(cap, {"amount", "period", "group"}, set(), rid)
                need(number(cap.get("amount"), 1, 10_000_000) and cap.get("period") in {"quarter", "year"}, f"{rid}: cap")
            starts = day(r["starts"], rid) if "starts" in r else None
            ends = day(r["ends"], rid) if "ends" in r else None
            need(not (starts and ends) or starts < ends, f"{rid}: ends before it starts")
            if ends and ends <= today:
                notes.append(f"{rid}: ended {ends}")
    need(len(set(ids)) == len(ids), "two cards share an id")
    need(len(set(rule_ids)) == len(rule_ids), "two rules share an id")
    for c in data["cards"]:
        need(set(c.get("pointsNeed", [])) <= set(ids), f"{c.get('id')}: pointsNeed names a card that isn't listed")

    for n in notes:
        print("note:", n)
    for p in problems:
        print("PROBLEM:", p)
    print(f"{len(ids)} cards, {len(rule_ids)} rules, {len(problems)} problems")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
