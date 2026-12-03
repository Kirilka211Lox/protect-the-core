#lezdoit
import sys
from pathlib import Path
#explaining that you can do it that way
if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.game import Game


def main():
    Game().run()


if __name__ == "__main__":
    main()
