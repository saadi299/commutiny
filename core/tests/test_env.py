from pathlib import Path

from config.env import database_settings, env_bool, env_list


def test_env_bool_reads_true_values(monkeypatch):
    monkeypatch.setenv("FLAG", "Yes")
    assert env_bool("FLAG") is True


def test_env_bool_uses_default_when_unset(monkeypatch):
    monkeypatch.delenv("FLAG", raising=False)
    assert env_bool("FLAG", default=True) is True


def test_env_list_splits_and_drops_blanks(monkeypatch):
    monkeypatch.setenv("HOSTS", " a.example.com, ,b.example.com ")
    assert env_list("HOSTS") == ["a.example.com", "b.example.com"]


def test_env_list_default_when_unset(monkeypatch):
    monkeypatch.delenv("HOSTS", raising=False)
    assert env_list("HOSTS", "localhost") == ["localhost"]
    assert env_list("HOSTS") == []


def test_database_settings_uses_sqlite_without_url():
    config = database_settings("", Path("/app"))
    assert config["ENGINE"] == "django.db.backends.sqlite3"
    assert config["NAME"] == Path("/app") / "db.sqlite3"


def test_database_settings_parses_postgres_url():
    config = database_settings("postgres://user:secret@db.example.com:5432/commutiny", Path("/app"))
    assert config["ENGINE"] == "django.db.backends.postgresql"
    assert config["HOST"] == "db.example.com"
    assert config["NAME"] == "commutiny"
    assert config["CONN_MAX_AGE"] == 600
