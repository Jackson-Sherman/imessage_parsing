import sqlite3
import sys

def is_valid_call():
    return len(sys.argv) > 1 \
        and len(sys.argv[1]) > 0

# This assumes that there is already a chat.db file in this folder

if __name__ == "__main__":
    assert is_valid_call(), 'You must give a chat display name as an argument'

    con = sqlite3.connect("chat.db")
    con.row_factory = sqlite3.Row
    cur = con.cursor()

    possibles = cur.execute(f"""
        SELECT
            "ROWID" as chat_id,
            display_name,
            chat_identifier
        FROM
            chat
        WHERE
            chat.display_name LIKE "{sys.argv[1]}"
            OR chat.chat_identifier LIKE "{sys.argv[1]}"
    """).fetchall()

    assert len(possibles) == 1, ("More than one" if len(possibles) else "No") + \
        f" chat named {sys.argv[1]} was found. Sorry."

    print(f'chat id: "{possibles[0]["chat_identifier"]}"')

    numbers = cur.execute(f"""
        SELECT
            handle. "ROWID" AS handle_id,
            handle.id AS phone_number
        FROM
            chat
            JOIN chat_handle_join ON chat. "ROWID" = chat_handle_join.chat_id
            JOIN handle ON chat_handle_join.handle_id = handle. "ROWID"
        WHERE
            chat.display_name LIKE "{sys.argv[1]}"
            OR chat.chat_identifier LIKE "{sys.argv[1]}"
        ORDER BY
            handle_id ASC
    """).fetchall()
    
    print("(")
    for row in numbers:
        print("    ({:>3}, {}),".format(*row))
    print(')')

    con.close()