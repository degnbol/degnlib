pip install --upgrade pip
./clean_homebrew.sh
./clean_conda.sh
find . -name default.profraw | while read line; do rm $line; done
