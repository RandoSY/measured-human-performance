#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
python3 -m platformio run -e m5stack-sticks3
python3 -m platformio run -e m5stack-sticks3 -t upload
