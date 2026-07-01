"""Application entry point."""

from __future__ import annotations

import tkinter as tk

from .gui import WardrobeAssistantApp


def main() -> None:
    root = tk.Tk()
    WardrobeAssistantApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
