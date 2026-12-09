import sqlite3

def make_name_table(con, cur):
    assert isinstance(con, sqlite3.Connection) and \
        isinstance(cur, sqlite3.Cursor)

