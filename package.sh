#!/bin/bash

set -e

export PATH="$(pwd)/../venv/bin:$PATH"

set -x

mypy
pylint --recursive y worlds/battletech

python Launcher.py "Build APWorlds" -- "BATTLETECH"
explorer.exe `wslpath -aw "build/apworlds"`;
