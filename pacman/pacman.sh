#!/usr/bin/env bash
# Стартер за Pac-Man. Управление: стрелки/WASD, P пауза, R нова игра, Q изход.
cd "$(dirname "${BASH_SOURCE[0]}")" && exec python3 pacman.py
