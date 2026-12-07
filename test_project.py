"""Проверки на временной SQLite-базе; рабочие данные не меняются."""
import sqlite3
import tempfile
from datetime import date
from pathlib import Path
from sqlmodel import Session

from database import engine
from requests import available_rooms, current_stays, guest_bookings, payments_for_booking, services_for_stay


def numbers(rows):
    return [room.room_number for room, _ in rows]


with Session(engine) as session:
    assert numbers(available_rooms(session, date(2026, 12, 11), date(2026, 12, 12))) == ["201"]
    assert numbers(available_rooms(session, date(2026, 12, 13), date(2026, 12, 14))) == ["101", "201"]
    assert len(guest_bookings(session, 1)) == 1
    assert len(current_stays(session)) == 1
    assert len(services_for_stay(session, 1)) == 1
    assert len(payments_for_booking(session, 1)) == 2
    try:
        available_rooms(session, date(2026, 12, 11), date(2026, 12, 11))
        raise AssertionError("Expected invalid date error")
    except ValueError:
        pass

with tempfile.TemporaryDirectory() as temporary:
    restored = sqlite3.connect(Path(temporary) / "restored.db")
    restored.execute("PRAGMA foreign_keys=ON")
    restored.executescript(Path(__file__).with_name("hotel_dump.sql").read_text(encoding="utf-8"))
    assert restored.execute("PRAGMA integrity_check").fetchone()[0] == "ok"
    assert restored.execute("PRAGMA foreign_key_check").fetchall() == []
    assert restored.execute("SELECT COUNT(*) FROM booking").fetchone()[0] == 2
    try:
        restored.execute("INSERT INTO payment (booking_id, paid_at, amount, method) VALUES (999, '2026-12-10', 100, 'card')")
        raise AssertionError("Expected foreign key error")
    except sqlite3.IntegrityError:
        pass
    restored.close()
print("Проверки запросов, границ дат и дампа пройдены.")
