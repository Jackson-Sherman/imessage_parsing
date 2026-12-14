#!/bin/bash

# Only run this once to create the contact db file.
# 
# Run it again if you add someone new to your contacts
#   who is also in the groupchat you share scores in.
# 
# Run only in Terminal, or alter your Contacts permissions

cd "$(dirname "${BASH_SOURCE[0]}")"

vcardfp="contacts.vcf"

echo
echo "  Importing vCards file from Contacts and creating contact.db"
echo "  Please be patient, this can take up to 10 seconds"

swift sources/create_vcards.swift > $vcardfp

python3 sources/import_contacts.py $vcardfp

if [[ $(grep -c . $vcardfp) -eq 0 ]]; then
    rm sources/contact.db
fi

rm $vcardfp

echo "  done"
echo
