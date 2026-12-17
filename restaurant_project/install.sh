#!/usr/bin/env bash
# Linux / macOS uchun ornatish
set -e
cd "$(dirname "$0")"
python3 -m venv venv
source venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python manage.py makemigrations accounts menu orders reviews
python manage.py migrate
python manage.py seed_demo
echo "Tayyor! ./run.sh ni ishga tushiring."
