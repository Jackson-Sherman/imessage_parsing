from crunch import run

import os
import sqlite3
import sys
import datetime as dt

DESTINATION_DIR = "results"

if __name__ == "__main__":
    con = sqlite3.connect("chat.db")
    con.row_factory = sqlite3.Row
    cur = con.cursor()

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

    run(con, cur, DESTINATION_DIR)

    con.close()

    if len(sys.argv) > 1 and sys.argv[1] == '--timestamp':
        print(str(dt.datetime.now())[:-7].replace(' ', ' at '))