#!/bin/bash

current_dir=$(pwd)
cd ~/Scripts/imessage_parsing

# copy over my chat.db file
find . -name "chat.db" -delete
cp ~/Library/Messages/chat.db chat.db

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
message="Auto update for $today"

# all of the git
# git pull
# git add ./results/
# git commit -v -m "$message"
# git push
cd $current_dir
