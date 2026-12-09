import sqlite3
import prep
from crunch import run
import os

DESTINATION_DIR = "results"
os.makedirs(DESTINATION_DIR, exist_ok=True)

if __name__ == "__main__":
    fp = prep.copy_chat_db()

    con = sqlite3.connect("chat.db")
    con.row_factory = sqlite3.Row
    cur = con.cursor()

    prep.make_name_table(con, cur)

    run(con, cur, DESTINATION_DIR)

    con.close()
    if os.path.exists("chat.db"):
        os.remove("chat.db")
    # if os.path.exists("__pycache__"):
    #     if os.path.exists("__pycache__/crunch.cpython-39.pyc"):
    #         os.remove("__pycache__/crunch.cpython-39.pyc")
    #     if os.path.exists("__pycache__/prep.cpython-39.pyc"):
    #         os.remove("__pycache__/prep.cpython-39.pyc")
    #     os.rmdir("__pycache__")