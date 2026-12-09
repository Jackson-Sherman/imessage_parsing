from prep import copy_chat_db, make_name_table
from crunch import run

import os
import sqlite3
import sys
import datetime as dt

DESTINATION_DIR = "results"

if __name__ == "__main__":
    fp = copy_chat_db()

    con = sqlite3.connect("chat.db")
    con.row_factory = sqlite3.Row
    cur = con.cursor()

    make_name_table(con, cur)

    os.makedirs(DESTINATION_DIR, exist_ok=True)

    run(con, cur, DESTINATION_DIR)

    con.close()
    if os.path.exists("chat.db"):
        os.remove("chat.db")

    if len(sys.argv) > 1 and sys.argv[1] == '--timestamp':
        print(str(dt.datetime.now())[:-7].replace(' ', ' at '))