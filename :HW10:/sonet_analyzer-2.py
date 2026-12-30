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
    """Print the layers of each device and the number of spans per layer."""
    validate(topology)
    names = {"REG": "Repeater", "ADM": "ADM", "TM": "TM"}
    rule = "-" * 60

    print("SONET NETWORK TOPOLOGY")
    print(rule)
    for i, device in enumerate(topology, start=1):
        layers = [x.name.title() for x in Layer if x <= DEVICES[device]]
        print(f"{i}. {names[device]:12s} -> {layers}")

    print("\nSONET LAYER SUMMARY")
    print(rule)
    print(f"Total devices       : {len(topology)}")
    for layer in (Layer.SECTION, Layer.LINE, Layer.PATH):
        label = f"Total {layer.name.lower()}s"
        print(f"{label:20s}: {len(find_spans(topology, layer))}")


def main():
    topology = [arg.upper() for arg in sys.argv[1:]] or ["TM", "REG", "ADM", "REG", "TM"]
    try:
        report(topology)
    except ValueError as error:
        sys.exit(f"Error: {error}")


if __name__ == "__main__":
    main()
