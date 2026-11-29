from fastapi.testclient import TestClient
from main import app
from inventory import defaults

def test_health():
    assert TestClient(app).get('/healthz').json()['status']=='ok'

def test_password(monkeypatch):
    monkeypatch.setenv('MEDIOPTIMA_DEMO_PASSWORD','test-secret')
    c=TestClient(app)
    assert c.get('/healthz').status_code==200
    assert c.get('/api/release').status_code==401
    assert c.get('/api/release',auth=('demo','test-secret')).status_code==200

def test_review_persistence(monkeypatch,tmp_path):
    monkeypatch.delenv('MEDIOPTIMA_MYSQL_URL',raising=False)
    monkeypatch.setenv('MEDIOPTIMA_DB_PATH',str(tmp_path/'demo.db'))
    c=TestClient(app)
    r=c.post('/api/optimisation/review',json=defaults().model_dump(mode='json'))
    assert r.status_code==200
    assert c.get('/api/optimisation/reviews').json()[0]['id']==r.json()['id']
    assert c.get('/reviews').status_code==200

def test_headers():
    assert TestClient(app).get('/healthz').headers['x-content-type-options']=='nosniff'

def test_delete_saved_plan(monkeypatch,tmp_path):
    monkeypatch.delenv('MEDIOPTIMA_MYSQL_URL',raising=False)
    monkeypatch.setenv('MEDIOPTIMA_DB_PATH',str(tmp_path/'delete.db'))
    c=TestClient(app)
    a=c.post('/api/scenarios',json={}).json()['id']
    b=c.post('/api/scenarios',json={}).json()['id']
    assert c.delete(f'/api/scenarios/{a}').json()=={'id':a,'deleted':True}
    assert [x['id'] for x in TestClient(app).get('/api/scenarios').json()]==[b]
    assert c.delete(f'/api/scenarios/{a}').status_code==404
