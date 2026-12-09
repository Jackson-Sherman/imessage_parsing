git pull
git add results/
python3 main.py --timestamp | read now
message="Refreshed and pushed on $now"
git commit -v -m $message
git push
echo $message