#!/usr/bin/env bash
cd "$(dirname "$0")"
source venv/bin/activate
python manage.py runserver 127.0.0.1:8000
