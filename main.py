

import os
import sys

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from gui.app import App  # noqa: E402


def main():
    """Main application entry point."""
    try:
        app = App()
        app.mainloop()
    except Exception as e:
        print(f"Fatal Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
