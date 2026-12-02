#!/usr/bin/env python3
"""ASCII terminal screensaver with several interactive scenes.

Left and right arrows switch scenes. Tab cycles a code panel: first it shows the
code behind each key or click, then it walks line by line through the code that
draws an element while that element appears on screen. p pauses, h shows the
keys, q or Esc quits.
Each scene has its own keys and mouse actions, shown in the banner.

Standard library only. Works on Windows 10+ consoles and on Linux/macOS terminals.
"""

import argparse
import random
import sys

import engine
import scenes


def main():
    found = scenes.load()
    names = [name for name, _ in found]
    parser = argparse.ArgumentParser(description="ASCII terminal screensaver. Arrow keys switch scenes.")
    parser.add_argument("--scene", choices=names, default=names[0], help="scene to start on")
    parser.add_argument("--fps", type=float, default=20.0, help="frames per second (default: 20)")
    parser.add_argument("--seed", type=int, default=None, help="random seed for a repeatable run")
    parser.add_argument("--list", action="store_true", help="list the scenes and exit")
    parser.add_argument("--code", action="store_true", help="start with the code panel open (Tab cycles it)")
    parser.add_argument("--draw", action="store_true", help="start in draw mode: watch an element being drawn line by line")
    parser.add_argument(
        "--snapshot",
        type=float,
        default=None,
        metavar="SECONDS",
        help="print one colourless 100x30 frame of the scene after SECONDS, then exit",
    )
    parser.add_argument("--bench", action="store_true", help="exercise the scene and print cost per frame")
    args = parser.parse_args()

    if args.list:
        for name, sceneClass in found:
            print("%-10s %s" % (name, sceneClass.name))
        return 0
    rng = random.Random(args.seed)
    index = names.index(args.scene)
    mode = "draw" if args.draw else ("code" if args.code else "off")
    if args.snapshot is not None:
        engine.snapshot(found[index][1], rng, args.snapshot, 100, 30, mode)
    elif args.bench:
        engine.bench(found[index][1])
    else:
        engine.run([sceneClass for _, sceneClass in found], rng, max(1.0, args.fps), index, mode)
    return 0


if __name__ == "__main__":
    sys.exit(main())
