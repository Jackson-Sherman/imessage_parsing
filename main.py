from crunch import run

import sqlite3
import sys
import datetime as dt

DESTINATION_DIR = "results"

def add_names(chatcon, chatcur):
    assert isinstance(chatcon, sqlite3.Connection) and isinstance(chatcur, sqlite3.Cursor)
    con = sqlite3.connect("contact.db")
    cur = con.cursor()

    contacts = cur.execute("SELECT * FROM contact c ORDER BY c.tel").fetchall()

    chatcur.execute("DROP TABLE IF EXISTS contact")
    chatcur.execute("CREATE TABLE contact(name TEXT, tel TEXT UNIQUE)")
    chatcur.executemany("INSERT INTO contact VALUES(?, ?)", contacts)

    chatcur.execute("ALTER TABLE handle ADD COLUMN name TEXT")
    chatcur.execute('DELETE FROM handle WHERE id="YOUR_PHONE_NUMBER"')
    chatcur.execute("""
    INSERT
        INTO handle
        (ROWID, id, country, service, uncanonicalized_id, person_centric_id)
        VALUES
        (0, "YOUR_PHONE_NUMBER", "US", "iMessage", NULL, NULL)
    """)
    chatcur.execute("""
    UPDATE handle
       SET name = c.name
      FROM contact c
      WHERE handle.id = c.tel;
    """)

    print(list(chatcur.execute('SELECT ROWID, id, name FROM handle h WHERE id="YOUR_PHONE_NUMBER"').fetchone()))
    
    chatcur.execute("DROP TABLE contact")
    chatcon.commit()

    con.close()

if __name__ == "__main__":
    con = sqlite3.connect("chat.db")
    con.row_factory = sqlite3.Row
    cur = con.cursor()

    add_names(con, cur)

    # cur.execute("DROP TABLE IF EXISTS name")
    # cur.execute("CREATE TABLE name(handle_id INTEGER, id TEXT)")
    # cur.executemany("INSERT INTO name VALUES(?, ?)", (
    #     (  0, 'Jackson'),
    #     ( 73, 'Sal'    ),
    #     (284, 'Michael'),
    #     (285, 'Jordan' ),
    #     (290, 'Cooper' ),
    #     (294, 'Lauren' ),
    #     (327, 'Leo'    ),
    #     (328, 'Hannah' ),
    #     (342, 'Seth'   )
    # ))
    # con.commit()

    # run(con, cur, DESTINATION_DIR)

    con.close()

    if len(sys.argv) > 1 and sys.argv[1] == '--timestamp':
        print(str(dt.datetime.now())[:-7])