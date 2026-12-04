@echo off
cd /d "%~dp0"
".venv\Scripts\python.exe" -m warp.examples.tile.example_tile_nbody --device cuda:0 -N 16384
