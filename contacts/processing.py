import sqlite3

def generate(fp):
    def get_data(file):
        card = {}
        k = 0
        line = file.readline()
        while line != "END:VCARD\n":
            if line[:2] == 'N:':
                card['name'] = line.split(';', 2)[1]
            if line[:4] == "TEL;":
                i = line.find(";type=pref:") + 11
                card['tel'] = ""
                while line[i] not in '\n;':
                    if line[i] in "+1234567890":
                        card['tel'] += line[i]
                    i += 1
            line = file.readline()
        if 'tel' in card:
            if len(card['tel']) == 11 and card['tel'][0] != '+':
                card['tel'] = '+' + card['tel']
            if card['tel'] and card['tel'][0] != '+':
                card['tel'] = '+1' + card['tel']
            if not card['tel'] or card['tel'] and len(card['tel']) != 12:
                del card['tel']
        return card

    output = []
    with open(fp, 'r') as file:
        while file.readline() == "BEGIN:VCARD\n":
            card = get_data(file)
            if 'name' in card and 'tel' in card:
                output.append((card['name'], card['tel']))

    return output

def save(rows, fp):
    con = sqlite3.connect(fp)
    cur = con.cursor()

    cur.execute("DROP TABLE IF EXISTS contact")
    cur.execute("CREATE TABLE contact(name TEXT, tel TEXT UNIQUE)")
    cur.execute('INSERT INTO contact VALUES("Jackson", "YOUR_PHONE_NUMBER")')
    cur.executemany("INSERT INTO contact VALUES(?, ?)", rows)

    con.commit()
    con.close()

if __name__ == "__main__":
    obj = generate("contacts/contacts.vcf")

    for i in range(1,len(obj)):
        for j in range(i):
            if obj[i][1] == obj[j][1]:
                print(obj[i][1], obj[i][0], obj[j][0])
    save(obj, "contact.db")