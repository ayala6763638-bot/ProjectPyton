"""Tkinter user interface for the smart wardrobe assistant."""

from __future__ import annotations

import threading
import tkinter as tk
from tkinter import messagebox, ttk

from .socket_service import RecommendationSocketClient, RecommendationSocketServer
from .weather_client import WeatherClient


class WardrobeAssistantApp:
    """Main Tkinter application window."""

    ACTIVITY_OPTIONS = {
        "Daily": "daily",
        "Work": "work",
        "Sport": "sport",
        "Event": "event",
    }

    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Smart Weather Wardrobe")
        self.root.geometry("720x560")
        self.root.minsize(650, 500)

        self.weather_client = WeatherClient()
        self.socket_server = RecommendationSocketServer()
        self.socket_client = RecommendationSocketClient()
        self.socket_server.start()

        self.city_var = tk.StringVar(value="Tel Aviv")
        self.activity_var = tk.StringVar(value="Daily")
        self.status_var = tk.StringVar(value="Enter a city and get a weather-smart outfit.")

        self._build_layout()
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)

    def _build_layout(self) -> None:
        main_frame = ttk.Frame(self.root, padding=20)
        main_frame.pack(fill=tk.BOTH, expand=True)

        title = ttk.Label(
            main_frame,
            text="Smart Weather Wardrobe Assistant",
            font=("Arial", 20, "bold"),
        )
        title.pack(anchor=tk.W, pady=(0, 12))

        form_frame = ttk.Frame(main_frame)
        form_frame.pack(fill=tk.X, pady=(0, 12))

        ttk.Label(form_frame, text="City:").grid(row=0, column=0, sticky=tk.W, padx=(0, 8))
        city_entry = ttk.Entry(form_frame, textvariable=self.city_var, width=32)
        city_entry.grid(row=0, column=1, sticky=tk.EW, padx=(0, 12))

        ttk.Label(form_frame, text="Activity:").grid(row=0, column=2, sticky=tk.W, padx=(0, 8))
        activity_box = ttk.Combobox(
            form_frame,
            textvariable=self.activity_var,
            values=list(self.ACTIVITY_OPTIONS.keys()),
            state="readonly",
            width=16,
        )
        activity_box.grid(row=0, column=3, sticky=tk.W, padx=(0, 12))

        self.recommend_button = ttk.Button(
            form_frame,
            text="Get recommendation",
            command=self._run_recommendation,
        )
        self.recommend_button.grid(row=0, column=4, sticky=tk.E)

        form_frame.columnconfigure(1, weight=1)

        self.result_text = tk.Text(main_frame, wrap=tk.WORD, height=18, font=("Arial", 11))
        self.result_text.pack(fill=tk.BOTH, expand=True)
        self.result_text.configure(state=tk.DISABLED)

        status_label = ttk.Label(main_frame, textvariable=self.status_var)
        status_label.pack(anchor=tk.W, pady=(10, 0))

    def _run_recommendation(self) -> None:
        city = self.city_var.get().strip()
        activity = self.ACTIVITY_OPTIONS[self.activity_var.get()]
        if not city:
            messagebox.showwarning("Missing city", "Please enter a city name.")
            return

        self.recommend_button.configure(state=tk.DISABLED)
        self.status_var.set("Fetching weather and calculating recommendation...")
        worker = threading.Thread(
            target=self._load_recommendation,
            args=(city, activity),
            daemon=True,
        )
        worker.start()

    def _load_recommendation(self, city: str, activity: str) -> None:
        try:
            weather = self.weather_client.get_current_weather(city)
            recommendation = self.socket_client.request_recommendation(weather, activity)
        except Exception as error:  # UI boundary: show any API/socket error to the user.
            self.root.after(0, self._show_error, str(error))
            return

        self.root.after(0, self._show_recommendation, recommendation)

    def _show_recommendation(self, recommendation: dict[str, object]) -> None:
        lines = [
            str(recommendation["title"]),
            "",
            "Weather:",
            f"- {recommendation['weather_summary']}",
            "",
            "Recommended clothing:",
        ]
        lines.extend(f"- {item}" for item in recommendation["items"])
        lines.append("")
        lines.append("Accessories:")
        lines.extend(f"- {item}" for item in recommendation["accessories"])
        lines.append("")
        lines.append("Warnings:")
        lines.extend(f"- {item}" for item in recommendation["warnings"])

        self.result_text.configure(state=tk.NORMAL)
        self.result_text.delete("1.0", tk.END)
        self.result_text.insert(tk.END, "\n".join(lines))
        self.result_text.configure(state=tk.DISABLED)
        self.status_var.set("Recommendation ready.")
        self.recommend_button.configure(state=tk.NORMAL)

    def _show_error(self, error_message: str) -> None:
        self.status_var.set("Could not create recommendation.")
        self.recommend_button.configure(state=tk.NORMAL)
        messagebox.showerror("Error", error_message)

    def _on_close(self) -> None:
        self.socket_server.stop()
        self.root.destroy()
