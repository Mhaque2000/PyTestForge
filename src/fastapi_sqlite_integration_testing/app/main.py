import sqlite3
from fastapi import FastAPI, HTTPException

DB_PATH = "user.db"

app = FastAPI()

def get_connection():
    connection = sqlite3.connect(DB_PATH)
    # Normally, when you fetch a record from SQLite, you get a tuple.
    # SQLite returns rows that you can access using column names as well as indexes.
    # row_factory changes how SQLite represents the rows returned by queries.
    # It does not change the database table itself.
    connection.row_factory = sqlite3.Row
    return connection

def create_table():
    connection = get_connection()
    # connection.execute() internally creates and returns a cursor for you.
    connection.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL
        )
    """)
# - execute() sends SQL to SQLite and executes it. For example, it can create a table, insert a row, or retrieve data.
# - commit() permanently saves pending database changes in the current transaction.
    connection.commit()
    connection.close()

# Important: Remove this line from the bottom of main.py:
# Why? We want pytest to decide when and where the database is created,
# rather than creating a database automatically when the application is imported.
# create_table()

@app.post("/users", status_code=201)
# The user: dict parameter tells FastAPI to expect a JSON request body.
@app.post("/users", status_code=201)
def create_user(user: dict):
    connection = get_connection()
    try:
        cursor = connection.execute(
            "INSERT INTO users (name, email) VALUES (?, ?)",
            (user["name"], user["email"])
        )
        connection.commit()
        user_id = cursor.lastrowid
        result = connection.execute(
            "SELECT * FROM users WHERE id = ?",
            (user_id,)
        ).fetchone()
        return dict(result)
    finally:
        connection.close()

# FastAPI receives the URL /users/101 and automatically assigns 101 to user_id
@app.get("/users/{user_id}")
def get_user(user_id: int):
    connection = get_connection()
    try:
        result = connection.execute(
            "SELECT * FROM users WHERE id = ?",
            (user_id,)
        ).fetchone()
    finally:
        connection.close()
    if result is None:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )
    return dict(result)

