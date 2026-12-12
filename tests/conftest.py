import pytest

from app import create_app


@pytest.fixture()
def client(tmp_path):
    app = create_app(
        {
            "TESTING": True,
            "DATABASE": str(tmp_path / "students.db"),
        }
    )
    with app.test_client() as test_client:
        yield test_client
