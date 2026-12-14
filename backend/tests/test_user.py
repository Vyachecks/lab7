import pytest
from fastapi.testclient import TestClient

from user_backend.__main__ import app
from user_backend.db.initdb import initdb

API = "/api/v1/users"


@pytest.fixture(scope="module")
def client():
    initdb()
    with TestClient(app) as client:
        yield client


@pytest.fixture
def user_id(client):
    response = client.post(f"{API}/", json={
        "name": "Ivan",
        "age": 20,
        "male": True
    })
    assert response.status_code == 201
    user_id = response.json()

    yield user_id

    client.delete(API, params={"user_id": user_id})


def test_create_user(client, user_id):
    assert isinstance(user_id, int)


def test_get_user(client, user_id):
    response = client.get(f"{API}/{user_id}")
    assert response.status_code == 200
    assert response.json()["name"] == "Ivan"


def test_get_users(client, user_id):
    response = client.get(f"{API}/")
    assert response.status_code == 200
    assert any(u["id"] == user_id for u in response.json())


def test_update_user(client, user_id):
    response = client.put(f"{API}/{user_id}", json={
        "name": "Alex",
        "age": 25
    })
    assert response.status_code == 204

    response = client.get(f"{API}/{user_id}")
    assert response.json()["name"] == "Alex"
    assert response.json()["age"] == 25


def test_delete_user(client, user_id):
    response = client.delete(API, params={
        "user_id": user_id
    })
    assert response.status_code == 204

    response = client.get(f"{API}/{user_id}")
    assert response.status_code == 404


def test_user_not_found(client):
    response = client.get(f"{API}/-1")
    assert response.status_code == 404


def test_invalid_user(client):
    response = client.post(f"{API}/", json={})
    assert response.status_code == 422
