dirfp="__pycache__"
find . -name $dirfp | read messy
if [ "${#messy}" -gt 0 ]; then
    rm -r $dirfp
fi