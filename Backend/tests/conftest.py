import os
import pytest
from app import create_app
from app.services import db as db_service


@pytest.fixture(scope="session")
def app_instance(tmp_path_factory):
    os.environ["MONGODB_URI"] = "mongodb://localhost:27017/pashu_pechan_test"
    os.environ["MONGODB_DB"] = "pashu_pechan_test"
    os.environ["JWT_SECRET_KEY"] = "testsecret"
    app = create_app()
    yield app
    # cleanup
    if db_service.mongo_client is not None:
        db_service.mongo_client.drop_database("pashu_pechan_test")


@pytest.fixture()
def client(app_instance):
    return app_instance.test_client()
