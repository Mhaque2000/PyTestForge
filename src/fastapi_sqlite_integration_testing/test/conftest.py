
import pytest
from fastapi.testclient import TestClient

from ..app import main


# ==================================================
# 1. DATABASE PATH FIXTURE
# ==================================================

@pytest.fixture
def database_path(tmp_path, monkeypatch):
    """
    Create and initialize an isolated temporary SQLite database
    for each test.

    Returns:
        Path: Location of the temporary database file.
    """

    # STEP 1: Create a unique temporary database path.
    #
    # pytest creates a separate temporary directory
    # for every test function.

    test_db_path = tmp_path / "test.db"

    # STEP 2: Redirect application database operations
    # to the temporary database.
    #
    # monkeypatch automatically restores DB_PATH
    # after the test finishes.

    monkeypatch.setattr(
        main,
        "DB_PATH",
        str(test_db_path)
    )

    # STEP 3: Initialize the database table.
    #
    # This must happen after changing DB_PATH
    # to avoid modifying the production database.

    main.create_table()

    # STEP 4: Provide the database file path.
    #
    # Dependent fixtures can now use the initialized
    # temporary database.

    yield test_db_path

    # CLEANUP:
    # monkeypatch restores DB_PATH automatically.
    # pytest removes the temporary directory automatically.


# ==================================================
# 2. API CLIENT FIXTURE
# ==================================================

@pytest.fixture
def client(database_path):
    """
    Create a FastAPI test client connected to the
    isolated temporary database.

    Depends on database_path, so database initialization
    happens before API client setup.
    """

    # STEP 1: Define a replacement database dependency.
    #
    # FastAPI normally uses main.get_db.
    # During testing, override it to use the temporary database.

    def override_get_db():
        connection = main.get_connection()

        try:
            # Provide the database connection to the endpoint.
            yield connection

        finally:
            # Close the connection after the API request.
            connection.close()

    # STEP 2: Save the application's existing dependency overrides.

    previous_overrides = main.app.dependency_overrides.copy()

    # STEP 3: Register the temporary database dependency.

    main.app.dependency_overrides[main.get_db] = override_get_db

    try:
        # STEP 4: Create the FastAPI test client.
        #
        # TestClient communicates directly with the application.
        # No separate Uvicorn server is required.

        with TestClient(main.app) as test_client:
            yield test_client

    finally:
        # STEP 5: Restore the original dependency overrides.
        #
        # This prevents test configuration from leaking
        # into subsequent tests.

        main.app.dependency_overrides = previous_overrides

    # CLEANUP ORDER:
    # 1. TestClient closes.
    # 2. Dependency overrides are restored.
    # 3. database_path fixture finishes.
    # 4. monkeypatch restores the original DB_PATH.
    # 5. pytest cleans up tmp_path.
