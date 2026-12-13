#!/usr/bin/env bash
set -euo pipefail
sudo apt-get update
sudo apt-get install -y supertuxkart minetest xvfb xdotool ffmpeg pulseaudio espeak-ng libgl1-mesa-dri libsdl2-2.0-0 libvorbisfile3 libcurl4t64 libpng16-16t64 git curl unzip python3-venv
mkdir -p "$HOME/.minetest/games"
if [[ ! -d "$HOME/.minetest/games/minetest_game" ]]; then
 git clone --depth 1 --branch 5.6.1 https://github.com/luanti-org/minetest_game.git "$HOME/.minetest/games/minetest_game"
fi
if [[ ! -x "$HOME/Xonotic/xonotic-linux64-sdl" ]]; then
 tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
 curl --fail --location --retry 2 https://dl.xonotic.org/xonotic-0.8.6.zip -o "$tmp/xonotic.zip"
 unzip -q "$tmp/xonotic.zip" -d "$HOME"
 chmod +x "$HOME/Xonotic/xonotic-linux64-sdl"
fi
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
