#!/usr/bin/env bash
set -eu
cp -R "$(dirname "$0")/files/." .
bash fixture/make-repo.sh billing-web > /dev/null
