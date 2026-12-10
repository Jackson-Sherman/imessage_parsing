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
rm chat.db
echo $now
git pull
git add ./results/
message="Refreshed and pushed on $now"
git commit -v -m "$message"
git push

echo "It ran! On $message" > temp.txt