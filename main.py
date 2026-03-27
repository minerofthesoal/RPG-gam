#!/usr/bin/env python3
"""Chronicles of the Shattered Realm - Entry Point."""

import sys
import os

# Ensure game package is importable
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def main():
    from game.engine import Engine
    engine = Engine()
    engine.run()


if __name__ == "__main__":
    main()
