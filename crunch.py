import sqlite3
import datetime as dt
import re
import csv

def run(con, cur, output_dir="."):
    assert isinstance(con, sqlite3.Connection) and \
        isinstance(cur, sqlite3.Cursor)
    
    DAY0 = dt.date(2026, 7, 15)
    TIME_BEFORE_KRILLION = 805700000000000000
    KRPATT = re.compile(".*Krillion #(\d+) 🦐\n(\d+)\n\n([⬛🫧🤡🐟🦑🏮🌟]{7}).*")
    NAMES = ("Cooper", "Hannah", "Jackson", "Jordan", "Lauren", "Leo", "Michael", "Sal", "Seth")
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
        ".*www.maptap.gg ([A-Z][a-z]+) ([1-3]?\d)",
        " ".join(["(1?\d{1,2})."] * 5),
        "Final score: (\d{1,4}).*"
    )
    MTPATT = re.compile("\n".join(MTLINES))

    class Krillion:
        def __init__(self, row, km=None):
            self.name = row['id']
            mat = km if isinstance(km, re.Match) else KRPATT.search(row['text'])

            self.date = DAY0 + dt.timedelta(days=int(mat.group(1)))
            self.score = int(mat.group(2))
            self.breakdown = mat.group(3)

    class MapTap:
        def __init__(self, row):
            self.name = row['id']
            mat = MTPATT.search(row['text'])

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

    rows = cur.execute(f"""
        SELECT
            datetime (message.date / 1000000000 + strftime ("%s", "2001-01-01"), "unixepoch", "localtime") AS message_date,
            message.text,
            name.id
        FROM
            chat
            JOIN chat_message_join ON chat. "ROWID" = chat_message_join.chat_id
            JOIN message ON chat_message_join.message_id = message. "ROWID"
            JOIN name ON message.handle_id = name.handle_id
        WHERE
            message.date > {TIME_BEFORE_KRILLION}
            AND chat.chat_identifier LIKE "chat%"
            AND NOT (message.text LIKE "%“%”")
            AND (
                (message.text LIKE "%www.maptap.gg %\nFinal score: %")
                OR (message.text LIKE "%Krillion #%")
            )
        ORDER BY
            message_date ASC;
    """).fetchall()

    krillions = ()
    maptaps = ()
    for row in rows:
        km = KRPATT.search(row['text'])
        if km is not None: krillions += (Krillion(row, km),)
        else: maptaps += (MapTap(row),)

    to_csv(krillions, "krillion.csv")
    to_csv(maptaps, "maptap.csv")
    cat_csv(krillions, "krillion_cat.csv")