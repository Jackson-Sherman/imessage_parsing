#!/bin/bash

# This is the file you run to refresh the sheets
# include argument -n or --nogit to make it not update the github

cd "$(dirname "${BASH_SOURCE[0]}")"

# if you forgot to run ./initialize.sh first, we will do it now
sfp="sources/contact.db"
if [[ ! -f $sfp || $(stat -f "%z" $sfp) -eq 0 ]]; then
    echo " Initializing!"
    ./initialize.sh
fi

# copy over my chat.db file
[[ -f chat.db ]] && rm chat.db
sqlite3 $HOME/Library/Messages/chat.db ".backup chat.db"

# make the results directiory if it doesn't already exist
isthere=$(find . -name results)
if [ "${#isthere}" -eq 0 ]; then
    mkdir results
fi

# actually run the processing file
now=$(python3 sources/refresh.py --timestamp)
rm chat.*
echo "The time now is $now"
today=${now:0:10}
message="Auto update at $now"

# all of the git
if [[ $# -eq 0 || ($1 != "--nogit" && $1 != "-n") ]]; then
    git pull
    git add ./results/
    git commit -v -m "$message"
    git push
fi
