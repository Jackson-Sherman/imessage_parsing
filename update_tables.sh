git pull
git add results/
find . -name "chat.db" -delete
cp ~/Library/Messages/chat.db chat.db
find . -name results | read isthere
if [ "${#isthere}" -eq 0 ]; then
    mkdir results
fi
python3 main.py --timestamp | read now
message="Refreshed and pushed on $now"
rm chat.db
git commit -v -m $message
git push
echo $message