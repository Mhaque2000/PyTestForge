
import pytest
from fastapi.testclient import TestClient

from ..app import main


# ==================================================
# CLIENT FIXTURE WITH ISOLATED TEST DATABASE
# ==================================================

@pytest.fixture
def client(tmp_path, monkeypatch):
    """
    Provide a FastAPI test client connected to an isolated
    temporary SQLite database.

    Each test receives its own database to prevent shared
    state and ensure independent test execution.
    """

    # STEP 1: Create a unique temporary database path.
    #
    # pytest provides tmp_path automatically.
    # Each test receives its own temporary directory.

    test_db_path = tmp_path / "test.db"

    # STEP 2: Replace the application database path.
    #
    # Redirect database operations from the production
    # database to this test's temporary database.
    #
    # monkeypatch automatically restores the original
    # DB_PATH value when the fixture finishes.

    monkeypatch.setattr(
        main,
        "DB_PATH",
        str(test_db_path)
    )

    # STEP 3: Initialize the test database.
    #
    # This must happen after replacing DB_PATH to ensure
    # the table is created in the temporary database.

    main.create_table()

    # STEP 4: Define a replacement database dependency.
    #
    # FastAPI normally uses main.get_db.
    # During testing, override it to provide connections
    # to the temporary test database.

    def override_get_db():
        connection = main.get_connection()

        try:
            # Provide the database connection to the API endpoint.
            yield connection

        finally:
            # Close the connection after the request completes.
            connection.close()

    # STEP 5: Preserve existing dependency overrides.
    #
    # Saving the current overrides allows us to restore
    # the original application state after this test.

    previous_overrides = main.app.dependency_overrides.copy()

    # Register the test database dependency override.
    #
    # Endpoints using Depends(main.get_db) will now receive
    # connections created by override_get_db.

    main.app.dependency_overrides[main.get_db] = override_get_db

    try:
        # STEP 6: Create the FastAPI test client.
        #
        # TestClient communicates directly with the application.
        # A separate Uvicorn server is not required.

        with TestClient(main.app) as test_client:

            # Provide the client to the test function.
            yield test_client

    finally:
        # STEP 7: Restore the application's previous state.
        #
        # Prevent dependency overrides from leaking
        # into other tests.

        main.app.dependency_overrides = previous_overrides

    # Fixture cleanup:
    # 1. TestClient context manager closes the test client.
    # 2. Previous dependency overrides are restored.
    # 3. monkeypatch restores the original DB_PATH.
    # 4. pytest manages cleanup of the temporary directory.
