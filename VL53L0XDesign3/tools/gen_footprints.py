#!/usr/bin/env python3
"""Write lib/PowerPack.pretty/*.kicad_mod from tools/parts.py."""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import parts  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                   "..", "lib", "PowerPack.pretty")


def main():
    os.makedirs(OUT, exist_ok=True)
    for name, build in sorted(parts.ALL.items()):
        path = os.path.join(OUT, name + ".kicad_mod")
        with open(path, "w") as fh:
            fh.write(build().to_kicad_mod())
        print(f"wrote {os.path.relpath(path)}")


if __name__ == "__main__":
    main()
