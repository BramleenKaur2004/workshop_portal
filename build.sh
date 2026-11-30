#!/usr/bin/env bash
# Exit immediately if a command exits with a non-zero status
set -o errexit

# Upgrade pip and install production dependencies
python -m pip install --upgrade pip
pip install -r requirements.txt

# Collect static files with WhiteNoise compression & hashing
python manage.py collectstatic --no-input

# Apply database migrations
python manage.py migrate

# Seed sample workshop data if requested or database is newly initialized
python manage.py seed_workshops
