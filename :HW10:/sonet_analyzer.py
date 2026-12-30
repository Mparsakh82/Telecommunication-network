#!/usr/bin/env python3
"""SONET linear topology analyzer.

Counts and lists the Section, Line and Path spans of a chain of SONET devices.

Usage:
    python sonet_analyzer.py                      # demo topology
    python sonet_analyzer.py TM REG ADM REG TM    # custom topology
"""

import sys
from enum import IntEnum


class Layer(IntEnum):
    """SONET layers, ordered from lowest to highest."""
    PHOTONIC = 1
    SECTION = 2
    LINE = 3
    PATH = 4


# Highest layer each device terminates (it also terminates all layers below).
DEVICES = {
    "REG": Layer.SECTION,  # Repeater (regenerator)
    "ADM": Layer.LINE,     # Add/Drop Multiplexer
    "TM": Layer.PATH,      # Terminal Multiplexer
}


def validate(topology):
    """Raise ValueError if the chain is not a valid linear topology."""
    unknown = [d for d in topology if d not in DEVICES]
    if unknown:
        raise ValueError(f"unknown device(s): {', '.join(unknown)}")
    if len(topology) < 2 or topology[0] != "TM" or topology[-1] != "TM":
        raise ValueError("topology must start and end with a TM")


def find_spans(topology, layer):
    """Return (start, end) index pairs of all spans at the given layer."""
    points = [i for i, d in enumerate(topology) if DEVICES[d] >= layer]
    return list(zip(points, points[1:]))


def report(topology):
    """Print the topology and every Section, Line and Path span."""
    validate(topology)
    labels = [f"{d}{i}" for i, d in enumerate(topology, start=1)]
    print("Topology:", " --- ".join(labels))

    for layer in (Layer.SECTION, Layer.LINE, Layer.PATH):
        spans = find_spans(topology, layer)
        print(f"\n{layer.name.title()}s: {len(spans)}")
        for start, end in spans:
            print(f"  {labels[start]} <-> {labels[end]}")


def main():
    topology = [arg.upper() for arg in sys.argv[1:]] or ["TM", "REG", "ADM", "REG", "TM"]
    try:
        report(topology)
    except ValueError as error:
        sys.exit(f"Error: {error}")


if __name__ == "__main__":
    main()
