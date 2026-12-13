#!/bin/bash

# Only run this once to create the contact db file.
# 
# Run it again if you add someone new to your contacts
#   who is also in the groupchat you share scores in.
# 
# Run only in Terminal, or alter your Contacts permissions

current_dir=$(pwd)
cd ~/Scripts/imessage_parsing

contact_vcard_fp="contacts.vcf"

echo
echo "  Importing vCards file from Contacts and creating contact.db"
echo "  Please be patient, this can take up to 10 seconds"

swift create_vcards.swift > $contact_vcard_fp

python3 contacts/processing.py $contact_vcard_fp

rm $contact_vcard_fp

echo "  contact.db is up to date"
echo

cd $current_dir
