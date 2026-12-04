@echo off
cd /d "%~dp0quartz"
node quartz\bootstrap-cli.mjs build --config ../garden.config.yaml --directory ../test-vault --output ../site
