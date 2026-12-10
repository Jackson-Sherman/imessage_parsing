#!/bin/bash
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
today=${now:0:10}
git pull
git add ./results/
# message="Refreshed and pushed on $now"
message="The auto update for $today"
git commit -v -m "$message"
git push
