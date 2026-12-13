from crunch import run

import datetime as dt
import json
import sqlite3
import sys

with open("variables.json", 'r') as file:
    VARIABLES = json.load(file)

def add_names(chatcon, chatcur):
    assert isinstance(chatcon, sqlite3.Connection) and isinstance(chatcur, sqlite3.Cursor)
    con = sqlite3.connect("contact.db")
    cur = con.cursor()

    contacts = cur.execute("SELECT * FROM contact c ORDER BY c.tel").fetchall()

    chatcur.execute("DROP TABLE IF EXISTS contact")
    chatcur.execute("CREATE TABLE contact(name TEXT, tel TEXT UNIQUE)")
    chatcur.executemany("INSERT INTO contact VALUES(?, ?)", contacts)

    chatcur.execute("ALTER TABLE handle ADD COLUMN name TEXT")
    chatcur.execute(f'DELETE FROM handle WHERE id="{VARIABLES["my_phone_number"]}"')
    chatcur.execute(f"""
    INSERT
        INTO handle
        (ROWID, id, country, service, uncanonicalized_id, person_centric_id)
        VALUES
        (0, "{VARIABLES["my_phone_number"]}", "US", "iMessage", NULL, NULL)
    """)
    chatcur.execute("""
    UPDATE handle
       SET name = c.name
      FROM contact c
      WHERE handle.id = c.tel;
    """)

    chatcur.execute("""
    INSERT INTO chat_handle_join
    SELECT c.ROWID, 0
    FROM chat c
    ORDER BY c.ROWID ASC
    """)
    
    chatcur.execute("DROP TABLE contact")
    chatcon.commit()

    con.close()

if __name__ == "__main__":
    con = sqlite3.connect("chat.db")
    con.row_factory = sqlite3.Row
    cur = con.cursor()

    add_names(con, cur)

    run(cur, VARIABLES["our_groupchat_display_name"], "results")

    con.close()

    if len(sys.argv) > 1 and sys.argv[1] == '--timestamp':
        print(str(dt.datetime.now())[:-7])