import os
import httpx
import pytest

BASE = os.getenv('BASE_URL', 'https://dummyjson.com')
CREDS = {'username':'emilys', 'password':'emilyspass'}  # public demo credentials

@pytest.fixture(scope='session')
def client():
    with httpx.Client(base_url=BASE, timeout=10, follow_redirects=True) as c:
        try:
            c.get('/docs/auth').raise_for_status()
        except httpx.HTTPError as e:
            pytest.skip(f'Connectivity blocked: {type(e).__name__}: {e}')
        yield c

@pytest.fixture
def tokens(client):
    r = client.post('/auth/login', json=CREDS)
    assert r.status_code == 200
    return r.json()

@pytest.mark.parametrize('path,heading', [('/docs/auth','Auth'),('/docs/users','Users'),('/docs/products','Products')], ids=['01-auth-page','02-users-page','03-products-page'])
def test_doc_pages(client,path,heading):
    r = client.get(path)
    assert r.status_code == 200
    assert 'text/html' in r.headers['content-type'] and heading in r.text

def test_04_login(client,tokens):
    assert tokens['username'] == CREDS['username']
    assert tokens['accessToken'] and tokens['refreshToken']

def test_05_wrong_password(client):
    r = client.post('/auth/login',json={**CREDS,'password':'invalid-demo-password'})
    assert r.status_code in (400,401)
    assert 'accessToken' not in r.json()

def test_06_profile(client,tokens):
    r = client.get('/auth/me',headers={'Authorization':'Bearer '+tokens['accessToken']})
    assert r.status_code == 200 and r.json()['username'] == CREDS['username']

# New clients avoid accidental authentication via cookies set by login.
def test_07_no_token(client):
    with httpx.Client(base_url=BASE,timeout=10) as c:
        assert c.get('/auth/me').status_code == 401

def test_08_invalid_token(client):
    with httpx.Client(base_url=BASE,timeout=10) as c:
        assert c.get('/auth/me',headers={'Authorization':'Bearer invalid'}).status_code == 401

def test_09_refresh(client,tokens):
    r = client.post('/auth/refresh',json={'refreshToken':tokens['refreshToken']})
    assert r.status_code == 200 and r.json()['accessToken'] and r.json()['refreshToken']

def test_10_user(client):
    r = client.get('/users/1')
    assert r.status_code == 200 and r.json()['id'] == 1 and r.json()['firstName']

def test_11_add_user(client):
    r = client.post('/users/add',json={'firstName':'QA','lastName':'Demo','age':21})
    assert r.status_code in (200,201) and r.json()['firstName'] == 'QA' and r.json()['id']

def test_12_update_user(client):
    r = client.put('/users/1',json={'lastName':'QA-Demo'})
    assert r.status_code == 200 and r.json()['lastName'] == 'QA-Demo'

def test_13_product(client):
    r = client.get('/products/1')
    assert r.status_code == 200 and r.json()['id'] == 1 and r.json()['price'] > 0

def test_14_categories(client):
    r = client.get('/products/categories')
    assert r.status_code == 200 and any(x['slug']=='beauty' for x in r.json())

def test_15_category_filter(client):
    r = client.get('/products/category/beauty')
    assert r.status_code == 200 and r.json()['products']
    assert all(x['category']=='beauty' for x in r.json()['products'])

def test_16_product_list(client):
    r = client.get('/products')
    assert r.status_code == 200 and isinstance(r.json()['products'],list)
    assert r.json()['total'] >= len(r.json()['products']) > 0
