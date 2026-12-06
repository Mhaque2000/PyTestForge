import pytest
from fastapi.testclient import TestClient
from ..app import main

# Test A
# Connection A → test.db
# Inserts Amit
# Connection A closes
# Connection B → same test.db
# Test B
# Pytest creates a different temporary directory and test.db.
# Starts empty.
# Can still read Amit
# The database file remains available even after one connection closes. Other connections can open the same file.
# Pytest manages the temporary directory and cleans it up after the test's lifetime.
@pytest.fixture
# Pytest provides a unique temporary directory for each test
	# Temporarily changes an attribute or setting during a test
def client(tmp_path, monkeypatch):
    # create a separate database file for this test
    test_db_path = tmp_path / "test.db"
    # point the application to the temporary database
    monkeypatch.setattr(
        main,
        "DB_PATH",
        str(test_db_path)
    )
    main.create_table()
    # Sends requests to your FastAPI application
    # Here, exiting the with block closes the TestClient, even if the test fails.
    with TestClient(main.app) as test_client:
        # Provides the fixture to the test
        yield test_client
    # TestClient closes automatically after yield
    # pytest restores monkeypatch automatically
    # pytest cleans up tmp_path automatically