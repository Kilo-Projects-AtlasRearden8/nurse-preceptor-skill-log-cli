"""Tests for the nurse preceptor sign-off logic."""

from __future__ import annotations

import csv
import json
from pathlib import Path

import pytest

from models import SignOffEntry, is_valid_date, is_valid_skill
from storage import DEFAULT_LOG_PATH, init_log, load_entries, save_entries


class TestDateValidation:
    def test_valid_dates(self):
        assert is_valid_date("2026-01-15")
        assert is_valid_date("2026-12-31")

    def test_invalid_dates(self):
        assert not is_valid_date("not-a-date")
        assert not is_valid_date("2026-13-01")
        assert not is_valid_date("2026-02-30")
        assert not is_valid_date("15-01-2026")
        assert not is_valid_date("")


class TestSkillValidation:
    def test_valid_skills(self):
        assert is_valid_skill("IV start")
        assert is_valid_skill("medication pass")
        assert is_valid_skill("assessment")

    def test_invalid_skills(self):
        assert not is_valid_skill("iv start")
        assert not is_valid_skill("wound care")
        assert not is_valid_skill("")


class TestEntryCreation:
    def test_create_entry(self):
        entry = SignOffEntry.create(
            nurse_name="Jane Doe",
            skill="IV start",
            date_performed="2026-01-10",
            preceptor_name="Preceptor One",
            notes="First supervised IV start",
        )
        assert entry.id
        assert entry.nurse_name == "Jane Doe"
        assert entry.skill == "IV start"
        assert entry.date_performed == "2026-01-10"
        assert entry.signed_off is False
        assert entry.date_signed_off is None

    def test_create_entry_rejects_bad_skill(self):
        with pytest.raises(ValueError):
            SignOffEntry.create(
                nurse_name="Jane Doe",
                skill="wound care",
                date_performed="2026-01-10",
            )

    def test_create_entry_rejects_bad_date(self):
        with pytest.raises(ValueError):
            SignOffEntry.create(
                nurse_name="Jane Doe",
                skill="IV start",
                date_performed="2026-13-01",
            )

    def test_create_entry_rejects_empty_nurse(self):
        with pytest.raises(ValueError):
            SignOffEntry.create(
                nurse_name="",
                skill="IV start",
                date_performed="2026-01-10",
            )

    def test_to_dict_and_from_dict_roundtrip(self):
        original = SignOffEntry.create(
            nurse_name="Jane Doe",
            skill="assessment",
            date_performed="2026-01-10",
        )
        restored = SignOffEntry.from_dict(original.to_dict())
        assert restored.id == original.id
        assert restored.nurse_name == original.nurse_name
        assert restored.skill == original.skill
        assert restored.signed_off == original.signed_off

    def test_from_dict_with_missing_keys_defaults(self):
        restored = SignOffEntry.from_dict(
            {
                "id": "abc-123",
                "nurse_name": "Jane Doe",
                "skill": "IV start",
                "date_performed": "2026-01-10",
            }
        )
        assert restored.id == "abc-123"
        assert restored.signed_off is False
        assert restored.date_signed_off is None
        assert restored.preceptor_name == ""
        assert restored.notes == ""


class TestSignOffMarking:
    def test_mark_signed_off(self):
        entry = SignOffEntry.create(
            nurse_name="Jane Doe",
            skill="medication pass",
            date_performed="2026-01-10",
        )
        entry.mark_signed_off("2026-01-12")
        assert entry.signed_off is True
        assert entry.date_signed_off == "2026-01-12"

    def test_mark_signed_off_defaults_to_today(self):
        entry = SignOffEntry.create(
            nurse_name="Jane Doe",
            skill="medication pass",
            date_performed="2026-01-10",
        )
        entry.mark_signed_off()
        assert entry.signed_off is True
        assert entry.date_signed_off is not None

    def test_mark_signed_off_twice_raises(self):
        entry = SignOffEntry.create(
            nurse_name="Jane Doe",
            skill="medication pass",
            date_performed="2026-01-10",
        )
        entry.mark_signed_off("2026-01-12")
        with pytest.raises(ValueError):
            entry.mark_signed_off("2026-01-13")

    def test_mark_signed_off_rejects_bad_date(self):
        entry = SignOffEntry.create(
            nurse_name="Jane Doe",
            skill="medication pass",
            date_performed="2026-01-10",
        )
        with pytest.raises(ValueError):
            entry.mark_signed_off("not-a-date")


class TestStorageRoundTrip:
    def test_save_and_load(self, tmp_path):
        log_path = tmp_path / "signoffs.json"
        entry = SignOffEntry.create(
            nurse_name="Jane Doe",
            skill="IV start",
            date_performed="2026-01-10",
        )
        save_entries([entry], log_path)
        loaded = load_entries(log_path)
        assert len(loaded) == 1
        assert loaded[0].id == entry.id

    def test_load_missing_file_returns_empty(self, tmp_path):
        log_path = tmp_path / "missing.json"
        assert load_entries(log_path) == []

    def test_init_log_creates_file(self, tmp_path):
        log_path = tmp_path / "fresh.json"
        init_log(log_path)
        assert log_path.exists()
        assert load_entries(log_path) == []


class TestStorageEdgeCases:
    def test_corrupt_json_raises(self, tmp_path):
        log_path = tmp_path / "bad.json"
        log_path.write_text("not valid json", encoding="utf-8")
        with pytest.raises(ValueError):
            load_entries(log_path)

    def test_non_list_json_raises(self, tmp_path):
        log_path = tmp_path / "notlist.json"
        log_path.write_text('{"key": "value"}', encoding="utf-8")
        with pytest.raises(ValueError):
            load_entries(log_path)


class TestCsvExport:
    def test_export_writes_csv(self, tmp_path):
        log_path = tmp_path / "signoffs.json"
        csv_path = tmp_path / "export.csv"
        entry = SignOffEntry.create(
            nurse_name="Jane Doe",
            skill="IV start",
            date_performed="2026-01-10",
            preceptor_name="Preceptor One",
        )
        entry.mark_signed_off("2026-01-12")
        save_entries([entry], log_path)

        entries = load_entries(log_path)
        with csv_path.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.writer(handle)
            writer.writerow(
                [
                    "id",
                    "nurse_name",
                    "skill",
                    "date_performed",
                    "signed_off",
                    "date_signed_off",
                    "preceptor_name",
                    "notes",
                ]
            )
            for e in entries:
                writer.writerow(
                    [
                        e.id,
                        e.nurse_name,
                        e.skill,
                        e.date_performed,
                        e.signed_off,
                        e.date_signed_off or "",
                        e.preceptor_name,
                        e.notes,
                    ]
                )

        with csv_path.open("r", encoding="utf-8") as handle:
            reader = csv.DictReader(handle)
            rows = list(reader)
        assert len(rows) == 1
        assert rows[0]["nurse_name"] == "Jane Doe"
        assert rows[0]["skill"] == "IV start"
        assert rows[0]["signed_off"] == "True"
        assert rows[0]["date_signed_off"] == "2026-01-12"
