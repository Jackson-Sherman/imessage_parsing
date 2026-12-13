#!/bin/bash

# This is the file you run to refresh the sheets
# include argument -n or --nogit to make it not update the github

current_dir=$(pwd)
cd ~/Scripts/imessage_parsing

# copy over my chat.db file
find . -name "chat.db" -delete
sqlite3 ~/Library/Messages/chat.db ".backup chat.db"

# make the results directiory if it doesn't already exist
isthere=$(find . -name results)
if [ "${#isthere}" -eq 0 ]; then
    mkdir results
fi

# actually run the processing file
now=$(python3 main.py --timestamp)
rm chat.*
echo "The time now is $now"
today=${now:0:10}
message="Manual update for $now"

# all of the git
if [[ $# -eq 0 || ($1 != "--nogit" && $1 != "-n") ]]; then
    git pull
    git add ./results/
    git commit -v -m "$message"
    git push
fi
cd $current_dir
