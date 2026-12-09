import shutil
import os
import sqlite3

def copy_chat_db():
    source_file_path = os.path.expanduser("~/Library/Messages/chat.db")
    new_path = 'chat.db'
    destination_dir = '.'
    """
    Copy a file to destination directory and rename it

    Args:
        source_file (str): Path to the source file
        destination_dir (str): Destination directory path
        new_name (str): New name for the file
    """
    try:
        if os.path.exists(new_path):
            os.remove(new_path)
        shutil.copy(source_file_path, destination_dir)
        return new_path
    except FileNotFoundError:
        print(f"Error: Source file {source_file_path} not found")
    except PermissionError:
        print(f"Error: Permission denied when copying {source_file_path}")
    except Exception as e:
        print(f"Unexpected error: {e}")
    return None

def make_name_table(con, cur):
    assert isinstance(con, sqlite3.Connection) and \
        isinstance(cur, sqlite3.Cursor)

    cur.execute("DROP TABLE IF EXISTS name")
    cur.execute("CREATE TABLE name(handle_id INTEGER, id TEXT)")
    cur.executemany("INSERT INTO name VALUES(?, ?)", (
        (  0, 'Jackson'),
        ( 73, 'Sal'    ),
        (284, 'Michael'),
        (285, 'Jordan' ),
        (290, 'Cooper' ),
        (294, 'Lauren' ),
        (327, 'Leo'    ),
        (328, 'Hannah' )
    ))
    con.commit()