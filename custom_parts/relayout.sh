#!/bin/sh
# Copies the updated design without the wearer and harness, for exact checks. usage: relayout.sh NEW_PROJECT TARGET
mkdir -p "$2/project" && cp "$1"/* "$2/project/" && sed -i '' -E '/^  (use (harness|person) =|joint body =|frame body_place)/d' "$2/project/main.asm.txt"
