"""New website routing and static asset smoke tests."""
from fastapi.testclient import TestClient
from app.main import app

def test_public_site_map_and_assets():
    with TestClient(app) as c:
        landing = c.get('/')
        assert landing.status_code == 200
        assert 'id="demo-iframe"' in landing.text
        assert 'src="/app"' in landing.text
        assert 'id="home"' in landing.text
        assert 'id="science"' in landing.text
        assert c.get('/app').status_code == 200
        assert 'tile.openstreetmap.org' in c.get('/app').text
        assert 'function showRisk()' in c.get('/app').text
        assert '.hero-section' in c.get('/static/css/site.css').text
        assert 'setLanguage' in c.get('/static/js/site.js').text
        assert c.get('/static/img/eco-globe.svg').status_code == 200
        for lang in ('en','ru','kk'):
            translations = c.get('/i18n/'+lang).json()
            assert translations['ui.site.hero.title1']
            assert translations['ui.site.demo.title']
