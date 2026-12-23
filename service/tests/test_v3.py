"""Tests for address search, .env reading and the no-key fallback."""
import pytest

from app import geocode, live


class FakeResp:
    def __init__(self, data): self._d = data
    def raise_for_status(self): pass
    def json(self): return self._d


class FakeHttp:
    def __init__(self, data): self.data, self.calls = data, 0
    def get(self, url, **kw):
        self.calls += 1
        assert "User-Agent" in kw["headers"]
        return FakeResp(self.data)


def test_geocode_parses_and_caches():
    geocode._cache.clear()
    http = FakeHttp([{"display_name": "Abay Avenue 150, Almaty", "lat": "43.24", "lon": "76.91"}])
    a = geocode.search("Abay 150", "en", http=http, sleep=lambda s: None)
    b = geocode.search("abay   150", "en", http=http, sleep=lambda s: None)
    assert a == b == [{"name": "Abay Avenue 150, Almaty", "lat": 43.24, "lon": 76.91}]
    assert http.calls == 1


def test_geocode_short_query_does_not_call():
    http = FakeHttp([])
    assert geocode.search("ab", http=http) == [] and http.calls == 0


@pytest.mark.parametrize("encoding", ["utf-8", "utf-8-sig", "utf-16"])
def test_key_is_read_from_env_file_in_any_windows_encoding(tmp_path, monkeypatch, encoding):
    monkeypatch.delenv("OPENAQ_API_KEY", raising=False)
    monkeypatch.setattr(live, "PROJECT_DIR", tmp_path)
    (tmp_path / ".env").write_bytes("OPENAQ_API_KEY=abc123\r\nTYNYS_DATA_MODE=live\r\n".encode(encoding))
    assert live._load_key() == "abc123"


def test_missing_key_gives_none_not_crash(tmp_path, monkeypatch):
    monkeypatch.delenv("OPENAQ_API_KEY", raising=False)
    monkeypatch.setattr(live, "PROJECT_DIR", tmp_path)
    assert live._load_key() is None
