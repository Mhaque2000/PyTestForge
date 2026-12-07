import pytest
from fastapi.testclient import TestClient
from ..app import main


@pytest.fixture
def client(tmp_path, monkeypatch):
    # tmp_path provides a unique temporary directory
    # for each test function.

    test_db_path = tmp_path / "test.db"

    # Temporarily replace the application's DB_PATH
    # with this test's isolated database file.
    monkeypatch.setattr(
        main,
        "DB_PATH",
        str(test_db_path)
    )

    # Create the users table in the temporary database.
    main.create_table()

    # TestClient sends requests directly to the FastAPI
    # application without starting a separate server.
    #
    # The context manager ensures the TestClient is closed
    # after the test finishes, including when it fails.
    with TestClient(main.app) as test_client:

        # Provide the client to the test.
        yield test_client

    # After yield:
    # 1. TestClient context manager closes the client.
    # 2. pytest restores the original DB_PATH via monkeypatch.
    # 3. pytest cleans up the temporary directory via tmp_path.
