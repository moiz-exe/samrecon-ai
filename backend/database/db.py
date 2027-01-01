"""Stores each scan so past reports can be looked up later."""
import json
import sqlite3
from contextlib import closing
from datetime import datetime


def _connect(path):
    con = sqlite3.connect(path, timeout=10)
    con.row_factory = sqlite3.Row
    con.execute("""CREATE TABLE IF NOT EXISTS scans(
        id INTEGER PRIMARY KEY AUTOINCREMENT, time TEXT, target TEXT, type TEXT,
        risk_score INTEGER, report_json TEXT)""")
    return con


def save(path, report):
    with closing(_connect(path)) as con, con:
        cur = con.execute(
            "INSERT INTO scans(time, target, type, risk_score, report_json) VALUES(?,?,?,?,?)",
            (datetime.now().isoformat(" "), report["target"], report["type"],
             report["risk_score"], json.dumps(report)))
        return cur.lastrowid


def get(path, scan_id):
    with closing(_connect(path)) as con:
        row = con.execute("SELECT report_json FROM scans WHERE id=?", (scan_id,)).fetchone()
        return json.loads(row["report_json"]) if row else None


def recent(path, limit=10):
    with closing(_connect(path)) as con:
        rows = con.execute(
            "SELECT id, time, target, type, risk_score FROM scans ORDER BY id DESC LIMIT ?",
            (limit,)).fetchall()
        return [dict(r) for r in rows]
