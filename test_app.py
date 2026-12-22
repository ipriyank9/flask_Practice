
import pytest
from app import create_app, mongo
from bson.objectid import ObjectId


@pytest.fixture
def client():
    test_config = {
        "TESTING": True,
        "MONGO_URI": "mongodb://localhost:27017/test_student_db",
        "SECRET_KEY": "test-secret-key"
    }

    app = create_app(test_config)

    with app.app_context():
        mongo.db.students.delete_many({})
        mongo.db.students.insert_one({
            "_id": ObjectId("66fddff25f4b5f6a0a123456"),
            "name": "Test Student",
            "email": "test@student.com",
            "course": "Flask"
        })

    yield app.test_client()

    with app.app_context():
        mongo.cx.drop_database("test_student_db")
        mongo.cx.close()


def test_home_page(client):
    response = client.get('/')
    assert response.status_code == 200
    assert b"Test Student" in response.data


def test_add_student(client):
    data = {
        "name": "New User",
        "email": "new@user.com",
        "course": "Python"
    }
    response = client.post('/add', data=data, follow_redirects=True)
    assert response.status_code == 200
    assert b"New User" in response.data


def test_update_student(client):
    student_id = "66fddff25f4b5f6a0a123456"
    data = {
        "name": "Updated Name",
        "email": "updated@student.com",
        "course": "Updated Course"
    }
    response = client.post(
        f'/update/{student_id}',
        data=data,
        follow_redirects=True
    )
    assert response.status_code == 200
    assert b"Updated Name" in response.data


def test_delete_student(client):
    with client.application.app_context():
        student_id = mongo.db.students.insert_one({
            "name": "Temp User",
            "email": "temp@user.com",
            "course": "Temp Course"
        }).inserted_id

    response = client.get(
        f'/delete/{student_id}',
        follow_redirects=True
    )
    assert response.status_code == 200
    assert b"Temp User" not in response.data
def test_health_check(client):
    response = client.get('/health')

    assert response.status_code == 200
    assert response.json == {
        "status": "healthy",
        "mongodb": "connected"
    }

def test_update_student_invalid_id(client):
    response = client.get('/update/invalid-id')
    assert response.status_code == 400


def test_update_student_not_found(client):
    response = client.get('/update/000000000000000000000000')
    assert response.status_code == 404


def test_delete_student_invalid_id(client):
    response = client.get('/delete/invalid-id')
    assert response.status_code == 400


def test_delete_student_not_found(client):
    response = client.get('/delete/000000000000000000000000')
    assert response.status_code == 404
