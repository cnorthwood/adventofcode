#!/bin/bash

set -eo pipefail

CMD="python3 -S challenge.py"

YEAR="${1}"
DAY="${2}"
DIR="/code/${YEAR}/$(printf %02d "${DAY}")"

if [ ! -f "${DIR}/challenge.py" ]; then
    echo "nothing to run in ${DIR}"
    exit 1
fi

cd "${DIR}"
# hyperfine swallows output, so run once to show the answers
${CMD}
# same defaults AoCBench uses
hyperfine -N -w 1 -m 5 -M 20 "${CMD}"
