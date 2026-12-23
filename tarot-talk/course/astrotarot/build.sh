cd "$(dirname "$0")"; export NODE_PATH=$(npm root -g); cat book.css quick.css > $1/book.css; case $1 in *quick) ;; *) cp book.css $1/;; esac; node gen.js $1 && node ../kit/make.js $1
