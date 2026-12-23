"""Scene registry. Each scenes/<name>.py module exposes `SCENE`, a Scene subclass."""

import importlib

# Order the arrow keys cycle through.
ORDER = ["koi", "rain", "snow", "campfire", "space", "lighthouse", "sakura", "deepsea", "balloons", "train", "forest", "war", "constantinople", "modern", "dogfight", "summit", "starship"]


def load():
    """Return [(name, sceneClass)] for every scene module that exists."""
    found = []
    for name in ORDER:
        module = "scenes." + name
        try:
            found.append((name, importlib.import_module(module).SCENE))
        except ModuleNotFoundError as error:
            if error.name != module:
                raise
    return found
