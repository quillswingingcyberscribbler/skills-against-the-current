#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Matthias Muhlert
# SPDX-License-Identifier: MIT
"""Remember whether a rejected option has rung. Python 3.9+, no network calls."""
import argparse
import hashlib
import json
import sqlite3
import sys
from datetime import date
from pathlib import Path


def read_card(path):
    data = json.loads(path.read_text(encoding="utf-8-sig"))
    card = data.get("shadow") if isinstance(data, dict) else None
    if not isinstance(card, dict):
        raise ValueError("The case must have a shadow card.")
    for name in ("alternative", "condition", "source", "owner", "expires", "estimate_basis", "cadence"):
        if not isinstance(card.get(name), str) or not card[name].strip():
            raise ValueError("Missing shadow field " + name)
    if type(card.get("hours")) not in (int, float) or not 0 <= card["hours"] < float("inf"):
        raise ValueError("Return cost must be a finite nonnegative number of hours.")
    date.fromisoformat(card["expires"])
    return card


def record(db, key, card, today, observation=None, observed=None, evidence=None, person=None):
    terms = [card[k] for k in ("alternative", "condition", "source")]
    signature = hashlib.sha256(json.dumps(terms).encode()).hexdigest()
    db.execute("CREATE TABLE IF NOT EXISTS card (key TEXT PRIMARY KEY, signature TEXT NOT NULL, latched INTEGER NOT NULL)")
    db.execute("""CREATE TABLE IF NOT EXISTS observation
        (seq INTEGER PRIMARY KEY, key TEXT NOT NULL, day TEXT NOT NULL, evidence TEXT NOT NULL,
         person TEXT NOT NULL, value TEXT NOT NULL, rang INTEGER NOT NULL,
         UNIQUE(key,day,evidence))""")
    with db:
        db.execute("BEGIN IMMEDIATE")
        state = db.execute("SELECT signature,latched FROM card WHERE key=?", (key,)).fetchone()
        if state and state[0] != signature:
            raise ValueError("The alternative, condition or source changed. Give the revised condition a fresh ID.")
        if today >= date.fromisoformat(card["expires"]):
            return "ARCHIVED · expiry reached. A renewal needs an explicit new expiry."
        if not state:
            db.execute("INSERT INTO card VALUES(?,?,0)", (key, signature))
        last = db.execute("SELECT day,value FROM observation WHERE key=? ORDER BY seq DESC LIMIT 1",
                          (key,)).fetchone()
        if observation is None:
            if not last:
                return "QUIET · no observation recorded."
            return "Last observation: " + last[1] + " on " + last[0]
        if observation not in {"true", "false", "unknown"}:
            raise ValueError("Use true, false or unknown.")
        if not evidence or not evidence.strip() or not person or not person.strip():
            raise ValueError("Record an evidence reference or source gap, and who assessed it.")
        if observed != today:
            raise ValueError("Record an assessment made today; for older evidence assess its current validity first.")
        prior = db.execute("SELECT value FROM observation WHERE key=? AND day=? AND evidence=?",
                            (key, today.isoformat(), evidence)).fetchone()
        if prior:
            if prior[0] != observation:
                raise ValueError("The same evidence has a conflicting assessment. Record the correction under a new reference.")
            return "QUIET · this observation was already recorded."
        latched = bool(state and state[1])
        ring = observation == "true" and not latched
        if observation != "unknown":
            db.execute("UPDATE card SET latched=? WHERE key=?", (int(observation == "true"), key))
        db.execute("INSERT INTO observation(key,day,evidence,person,value,rang) VALUES(?,?,?,?,?,?)",
                   (key, today.isoformat(), evidence, person, observation, int(ring)))
        if ring:
            return (f"BELL · {card['alternative']} is available for review. "
                    f"Evidence: {evidence}. Estimated return: {card['hours']} hours "
                    f"({card['estimate_basis'].strip().rstrip('.')}). Reopen the decision?")
        return f"QUIET · {observation} recorded."


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("case", type=Path, help="case JSON containing a shadow card")
    p.add_argument("--id", required=True, help="stable condition ID across case revisions")
    p.add_argument("--ledger", required=True, type=Path, help="local SQLite file on persistent storage")
    p.add_argument("--observe", choices=["true", "false", "unknown"])
    p.add_argument("--observed-on", type=date.fromisoformat, help="date evidence was assessed for current validity")
    p.add_argument("--evidence", help="reference to evidence or a description of the gap")
    p.add_argument("--by", help="observer who assessed the evidence")
    args = p.parse_args()
    if not args.id.strip():
        p.error("Supply a stable condition ID")
    if args.observe is None and any((args.observed_on, args.evidence, args.by)):
        p.error("Select --observe to record evidence")
    card = read_card(args.case)
    db = sqlite3.connect(args.ledger, timeout=10)
    try:
        print(record(db, args.id, card, date.today(), args.observe, args.observed_on,
                     args.evidence, args.by))
    finally:
        db.close()


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, sqlite3.Error) as error:
        print(str(error), file=sys.stderr)
        sys.exit(1)
