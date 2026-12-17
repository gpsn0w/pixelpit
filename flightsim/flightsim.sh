#!/usr/bin/env bash
# Стартер за flight simulator-а. Управление: W/S/A/D или стрелки, +/- газ, Q изход.
cd "$(dirname "${BASH_SOURCE[0]}")" && exec python3 flightsim.py
