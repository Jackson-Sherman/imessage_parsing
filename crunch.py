import sqlite3
import datetime as dt
import re
import csv
import json

def get_chat_id(cur, chat_name):
    assert isinstance(cur, sqlite3.Cursor)

    possibilities = cur.execute(f"""
        SELECT chat_identifier FROM chat
        WHERE chat.display_name LIKE "{chat_name}"
    """).fetchall()

    err_message = f"You have {len(possibilities)} chats with the name {chat_name}. Must be one."
    assert len(possibilities) == 1, err_message

    return possibilities[0]['chat_identifier']

def get_names_from_chat_id(cur, chat_id):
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

def get_handles_from_chat_id(cur, chat_id):
    assert isinstance(cur, sqlite3.Cursor)

    LABEL = "handle_id"
    handles = cur.execute(f"""
        SELECT
            handle.ROWID AS {LABEL}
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

def get_names_from_handles(cur, handles):
    assert isinstance(cur, sqlite3.Cursor)

    names = [cur.execute(f"""
        SELECT name FROM handle
        WHERE handle.ROWID = {h}
    """).fetchone()['name'] for h in handles]

    return tuple(sorted(names))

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

    # if not blob or b"NSString" not in blob:
    #     return None

    # after = blob.split(b"NSString", 1)[1][5:]
    # start = 3 if after[0] == 0x81 else (5 if after[0] == 0x82 else 1)
    # payload = after[start:]

    # # Stop at the typedstream attribute dictionary marker (\x86\x84 or \x86\x92)
    # raw_text = re.split(b"\x86[\x84\x92]", payload, maxsplit=1)[0]
    # return raw_text.decode("utf-8", errors="replace")

    # after = blob.split(b"NSString", 1)[1][5:]
    # start = 3 if after[0] == 0x81 else (5 if after[0] == 0x82 else 1)
    # # Slice up to the attribute dictionary marker instead of trusting UTF-16 length
    # raw = after[start:].split(b"\x86\x84", 1)[0]
    # return raw.rstrip(b"\x00\x01\x02").decode("utf-8", errors="replace")

def run(cur, chat_display_name, output_dir="."):
    assert isinstance(cur, sqlite3.Cursor)
    
    DAY0 = dt.date(2026, 7, 15)
    TIME_BEFORE_KRILLION = 805700000000000000
    KRPATT = re.compile("^.*Krillion #(\d+) 🦐\n(\d+)\n\n([⬛🫧🤡🐟🦑🏮🌟]{7}).*(?<!”)$")
    CHAT_ID = get_chat_id(cur, chat_display_name)
    NAMES = get_names_from_chat_id(cur, CHAT_ID)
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

    def date_to_str(date):
        assert isinstance(date, dt.date)
        return "{:0>2}/{:0>2}/{:0>4}".format(date.month, date.day, date.year)

    def to_csv(objs, file_name):
        headers = ("date",) + NAMES
        
        mini = min({each.date for each in objs})
        maxi = max({each.date for each in objs})
        dates = {mini + dt.timedelta(days=i) for i in range(0, 1 + (maxi-mini).days)}
        spreadsheet = {d: {h: date_to_str(d) if h == "date" else "" for h in headers} for d in dates}

        for each in objs:
            spreadsheet[each.date][each.name] = each.score

        with open(f"{output_dir}/{file_name}", 'w', newline='') as file:
            writer = csv.DictWriter(file, headers)
            writer.writeheader()
            for key in sorted(spreadsheet.keys()):
                writer.writerow(spreadsheet[key])

    def cat_csv(krills, file_name="krillion_cat.csv"):
        headers = ("name",) + tuple("🌟🏮🦑🐟🤡🫧⬛")

        spreadsheet = {n: {h: n if h == "name" else 0 for h in headers} for n in NAMES}

        for k in krills:
            assert isinstance(k, Krillion)
            for emoji in k.breakdown:
                spreadsheet[k.name][emoji] += 1
        
        with open(f"{output_dir}/{file_name}", 'w', newline='') as file:
                writer = csv.DictWriter(file, headers)
                writer.writeheader()
                for key in sorted(spreadsheet.keys()):
                    writer.writerow(spreadsheet[key])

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
                    chat.chat_identifier = "{CHAT_ID}"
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

    to_csv(krillions, "krillion.csv")
    to_csv(maptaps, "maptap.csv")
    cat_csv(krillions, "krillion_cat.csv")