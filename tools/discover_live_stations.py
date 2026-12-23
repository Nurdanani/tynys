"""Manually refresh TYNYS's dynamic Almaty PM2.5 catalog (optional).

The application now discovers stations automatically in the background when
TYNYS_DATA_MODE=live. This utility lets you force one discovery for debugging.
Run from the project root with the Python interpreter in your .venv folder.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'service'))

from app.live import LiveProvider  # noqa: E402


def main():
    provider = LiveProvider()
    if not provider.has_key:
        print('OpenAQ API key not found in .env. No files changed.')
        return 1
    try:
        catalog = provider._discover_catalog(provider._now())
    except Exception as exc:
        print(f'Discovery did not succeed: {type(exc).__name__}: {str(exc)[:160]}')
        return 2
    print(f'Discovered {len(catalog)} candidate PM2.5 stations for Almaty.')
    print('Cached in data/live/stations_live.csv; live freshness is checked separately.')
    print('No historical training files were modified.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
