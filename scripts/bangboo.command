#!/bin/bash
# Double-click launcher — otomatis menemukan lokasi repo, tanpa path hardcoded.
DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$DIR" || exit 1
exec python3 main.py
