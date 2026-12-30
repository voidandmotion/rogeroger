#!/bin/bash
set -e

set -a
source .env
set +a

shopt -s extglob

find . -type d -name "__pycache__" -prune -exec rm -rf {} +

TMP=$(mktemp -d)
export TMP
trap 'rm -rf "$TMP"' EXIT

cp ./scripts/build.sh "$TMP/"
cp ./scripts/run.sh "$TMP/"
cp ./requirements.txt "$TMP/"
cp ./src/rov/!(__init__.py) "$TMP/"
cp ./src/shared/!(__init__.py) "$TMP/"
cp .env "$TMP/"

expect -c '
set timeout 10
set files [concat \
    [glob -nocomplain -types f "$env(TMP)/*"] \
    [glob -nocomplain -types {f hidden} "$env(TMP)/*"] \
]

spawn scp -o ConnectTimeout=5 {*}$files \
    "$env(HOSTNAME)@$env(HOST):~/"
expect {
    "yes/no" {
        send -- "yes\r"
        exp_continue
    }
    "password:" {
        send -- "$env(PASS)\r"
        exp_continue
    }
    timeout {
        puts "\nError: Connection timed out."
        exit 1
    }
    eof {
        catch wait result
        exit [lindex $result 3]
    }
}
'
