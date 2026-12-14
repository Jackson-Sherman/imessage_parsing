import datetime as dt
import json
import sqlite3
import sys
import re
import csv

con = sqlite3.connect("chat.db")
con.row_factory = sqlite3.Row
cur = con.cursor()

CONFIG = None
with open("config.json", 'r') as file:
    CONFIG = json.load(file)

DAY0 = dt.date(2026, 7, 15)
TIME_BEFORE_KRILLION = 805700000000000000
KRPATT = re.compile("^.*Krillion #(\d+) 🦐\n(\d+)\n\n([⬛🫧🤡🐟🦑🏮🌟]{7}).*(?<!”)$")
MONTH_TO_NUMBER = {
    "January": 1,
    "February": 2,
    "March": 3,
    "April": 4,
    "May": 5,
    "June": 6,
    "July": 7,
    "August": 8,
    "September": 9,
    "October": 10,
    "November": 11,
    "December": 12
}
MTLINES = (
    "^.*www.maptap.gg ([A-Z][a-z]+) ([1-3]?\d)",
    " ".join(["(1?\d{1,2})."] * 5),
    "Final score: (\d{1,4}).*(?<!”)$"
)
MTPATT = re.compile("\n".join(MTLINES))

class Krillion:
    def __init__(self, row, km=None):
        self.name = row['name']
        mat = km if isinstance(km, re.Match) else KRPATT.search(row['text'])

        self.date = DAY0 + dt.timedelta(days=int(mat.group(1)))
        self.score = int(mat.group(2))
        self.breakdown = mat.group(3)

class MapTap:
    def __init__(self, row, mtm=None):
        self.name = row['name']
        mat = mtm if isinstance(mtm, re.Match) else MTPATT.search(row['text'])

        msg_date = dt.date(
            int(row['message_date'][0:4]),
            int(row['message_date'][5:7]),
            int(row['message_date'][8:10]),
        )

        self.date = dt.date(msg_date.year, MONTH_TO_NUMBER[mat.group(1)], int(mat.group(2)))
        while self.date - msg_date > dt.timedelta(days=180):
            self.date = dt.date(self.date.year - 1, self.date.month, self.date.day)
        self.score = int(mat.group(8))
        self.breakdown = tuple([int(mat.group(i)) for i in range(3, 8)])

def get_chat_id(chat_name):
    assert isinstance(cur, sqlite3.Cursor)

    possibilities = cur.execute(f"""
        SELECT chat_identifier FROM chat
        WHERE chat.display_name LIKE "{chat_name}"
    """).fetchall()

    err_message = f"You have {len(possibilities)} chats with the name {chat_name}. Must be one."
    assert len(possibilities) == 1, err_message

    return possibilities[0]['chat_identifier']

def get_names_from_chat_id(chat_id):
    assert isinstance(cur, sqlite3.Cursor)

    LABEL = "name"
    handles = cur.execute(f"""
        SELECT
            handle.name AS {LABEL}
        FROM
            chat
            JOIN chat_handle_join ON chat. "ROWID" = chat_handle_join.chat_id
            JOIN handle ON chat_handle_join.handle_id = handle. "ROWID"
        WHERE
            chat.chat_identifier = "{chat_id}"
        ORDER BY
            {LABEL} ASC
    """).fetchall()

    return tuple([h[LABEL] for h in handles])

def blob_to_text(blob):
    assert isinstance(blob, bytes) and b"NSString" in blob
    content = blob.split(b"NSString", 1)[1][5:]
    
    if content[0] == 0x81:  # 2-byte length
        length = int.from_bytes(content[1:3], "little")
        decoded = content[3:3 + length].decode("utf-8", errors="replace")
    else:
        length = content[0]
        decoded = content[1:1 + length].decode("utf-8", errors="replace")
    return decoded

def date_to_str(date):
    assert isinstance(date, dt.date)
    return "{:0>2}/{:0>2}/{:0>4}".format(date.month, date.day, date.year)

def to_csv(objs, names, file_name):
    headers = ("date",) + names
    
    mini = min({each.date for each in objs})
    maxi = max({each.date for each in objs})
    dates = {mini + dt.timedelta(days=i) for i in range(0, 1 + (maxi-mini).days)}
    spreadsheet = {d: {h: date_to_str(d) if h == "date" else "" for h in headers} for d in dates}

    for each in objs:
        spreadsheet[each.date][each.name] = each.score

    with open(f"results/{file_name}", 'w', newline='') as file:
        writer = csv.DictWriter(file, headers)
        writer.writeheader()
        for key in sorted(spreadsheet.keys()):
            writer.writerow(spreadsheet[key])

def cat_csv(krills, names, file_name="krillion_cat.csv"):
    headers = ("name",) + tuple("🌟🏮🦑🐟🤡🫧⬛")

    spreadsheet = {n: {h: n if h == "name" else 0 for h in headers} for n in names}

    for k in krills:
        assert isinstance(k, Krillion)
        for emoji in k.breakdown:
            spreadsheet[k.name][emoji] += 1
    
    with open(f"results/{file_name}", 'w', newline='') as file:
            writer = csv.DictWriter(file, headers)
            writer.writeheader()
            for key in sorted(spreadsheet.keys()):
                writer.writerow(spreadsheet[key])

def add_names(con, cur):
    assert isinstance(con, sqlite3.Connection) and isinstance(cur, sqlite3.Cursor)

    my_phone_number = cur.execute(f"""
        SELECT
            message.destination_caller_id AS id
        FROM
            chat
            JOIN chat_message_join ON chat.ROWID = chat_message_join.chat_id
            JOIN message ON chat_message_join.message_id = message.ROWID
        WHERE
            chat.display_name = "{CONFIG['our_groupchat_display_name']}"
            AND id LIKE "+%"
        GROUP BY id
        ORDER BY COUNT(*) DESC
        LIMIT 1
    """).fetchone()[0]

    contact_con = sqlite3.connect("sources/contact.db")
    contact_cur = contact_con.cursor()

    contacts = contact_cur.execute("SELECT * FROM contact c ORDER BY c.tel").fetchall()

    contact_con.close()

    contacts.insert(0, (CONFIG['my_first_name'], my_phone_number))

    cur.execute("DROP TABLE IF EXISTS contact")
    cur.execute("CREATE TABLE contact(name TEXT, tel TEXT UNIQUE)")
    cur.executemany("INSERT OR IGNORE INTO contact VALUES(?, ?)", contacts)

    cur.execute("ALTER TABLE handle ADD COLUMN name TEXT")
    cur.execute(f'DELETE FROM handle WHERE id="{my_phone_number}"')
    cur.execute(f"""
    INSERT OR REPLACE INTO handle
        (ROWID, id, country, service, uncanonicalized_id, person_centric_id)
        VALUES
        (0, "{my_phone_number}", "US", "iMessage", NULL, NULL)
    """)
    cur.execute("""
    UPDATE handle
       SET name = c.name
      FROM contact c
      WHERE handle.id = c.tel;
    """)
    cur.execute("""
    INSERT INTO chat_handle_join
    SELECT c.ROWID, 0
    FROM chat c
    ORDER BY c.ROWID ASC
    """)
    cur.execute("DROP TABLE contact")

    con.commit()

if __name__ == "__main__":
    add_names(con, cur)
    chat_id = get_chat_id(CONFIG['our_groupchat_display_name'])
    names = get_names_from_chat_id(chat_id)

    rows = [dict(row) for row in cur.execute(f"""
        SELECT
            datetime (message.date / 1000000000 + strftime ("%s", "2001-01-01"), "unixepoch", "localtime") AS message_date,
            message.text AS text,
            message.attributedBody AS blob,
            handle.name AS name,
            message.ROWID as ROWID
        FROM
            chat
            JOIN chat_message_join ON chat.ROWID = chat_message_join.chat_id
            JOIN message ON chat_message_join.message_id = message.ROWID
            JOIN handle ON message.handle_id = handle.ROWID
        WHERE
            message.date > {TIME_BEFORE_KRILLION}
            AND chat.chat_identifier LIKE "chat%"
            AND handle.ROWID IN (
                SELECT
                    handle.ROWID
                FROM
                    chat
                    JOIN chat_handle_join ON chat.ROWID = chat_handle_join.chat_id
                    JOIN handle ON chat_handle_join.handle_id = handle.ROWID
                WHERE
                    chat.chat_identifier = "{chat_id}"
            )
            AND (
                (text IS NULL AND blob IS NOT NULL)
                OR (text LIKE "%www.maptap.gg %\nFinal score: %")
                OR (text LIKE "%Krillion #%")
            )
        ORDER BY
            message.date ASC
    """).fetchall()]

    krillions = ()
    maptaps = ()
    for row in rows:
        if row['text'] is None and row['blob'] is not None:
            row['text'] = blob_to_text(row['blob'])
            # print(json.dumps({k: v for k,v in row.items() if k != "blob"}, ensure_ascii=False, indent=4))
        if 'blob' in row:
            del row['blob']
        km = KRPATT.search(row['text'])
        mtm = MTPATT.search(row['text'])
        if km is not None: krillions += (Krillion(row, km),)
        elif mtm is not None: maptaps += (MapTap(row, mtm),)

    to_csv(krillions, names, "krillion.csv")
    to_csv(maptaps, names, "maptap.csv")
    cat_csv(krillions, names, "krillion_cat.csv")

    con.close()

    if len(sys.argv) > 1 and sys.argv[1] == '--timestamp':
        print(str(dt.datetime.now())[:-7])