# Fitness Club & Gym Operations Platform

A standalone sports and wellness operations software system managing membership tier renewals, group class schedules, trainer bookings, and locker add-on tariffs.

## Architecture
* `models.py`: Gym members, fitness classes, personal training bookings, and membership tiers.
* `exceptions.py`: Class overcapacity, subscription expiration, and trainer schedule collisions.
* `services.py`: Monthly subscription fee calculator and fitness class scheduling manager.
* `tests/`: Automated unit, sanity check, and membership lifecycle test suite.

## Quick Start
```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
pytest
