#!/bin/bash
set -e

set -a
source .env
set +a

expect -c '
set timeout 10
spawn scp -o ConnectTimeout=5 -r \
    ./scripts/build.sh \
    ./scripts/run.sh \
    ./requirements.txt \
    ./src/rov \
    ./src/shared \
    .env \
    "$env(HOSTNAME)@$env(HOST):~/"
expect {
    "yes/no" { send "yes\r"; exp_continue }
    "password:" { send "$env(PASS)\r" }
    timeout { puts "\nError: Connection timed out."; exit 1 }
    eof { puts "\nError: Failed to connect."; exit 1 }
}
set timeout -1
expect eof
'
