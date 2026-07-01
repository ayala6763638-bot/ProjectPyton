"""Local socket server and client for outfit recommendations."""

from __future__ import annotations

import json
import socket
import threading
from dataclasses import asdict
from typing import Any

from .recommender import OutfitRecommender
from .weather_client import WeatherData


class RecommendationSocketServer:
    """Small TCP server that returns outfit recommendations as JSON."""

    def __init__(self, host: str = "127.0.0.1", port: int = 50555) -> None:
        self.host = host
        self.port = port
        self._recommender = OutfitRecommender()
        self._server_socket: socket.socket | None = None
        self._thread: threading.Thread | None = None
        self._stop_event = threading.Event()
        self._ready_event = threading.Event()

    def start(self) -> None:
        """Start the server in a background thread."""
        if self._thread and self._thread.is_alive():
            return

        self._stop_event.clear()
        self._ready_event.clear()
        self._thread = threading.Thread(target=self._serve, daemon=True)
        self._thread.start()
        self._ready_event.wait(timeout=2)

    def stop(self) -> None:
        """Stop the server safely."""
        self._stop_event.set()
        if self._server_socket is not None:
            try:
                self._server_socket.close()
            except OSError:
                pass
        if self._thread is not None:
            self._thread.join(timeout=1)

    def _serve(self) -> None:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server_socket:
            server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            server_socket.bind((self.host, self.port))
            server_socket.listen()
            server_socket.settimeout(0.5)
            self._server_socket = server_socket
            self._ready_event.set()

            while not self._stop_event.is_set():
                try:
                    client_socket, _address = server_socket.accept()
                except socket.timeout:
                    continue
                except OSError:
                    break

                with client_socket:
                    self._handle_client(client_socket)

    def _handle_client(self, client_socket: socket.socket) -> None:
        request_data = self._receive_json(client_socket)
        try:
            weather = WeatherData(**request_data["weather"])
            activity = str(request_data.get("activity", "daily"))
            recommendation = self._recommender.recommend(weather, activity)
            response = {"ok": True, "recommendation": recommendation.to_dict()}
        except (KeyError, TypeError, ValueError) as error:
            response = {"ok": False, "error": str(error)}

        client_socket.sendall(json.dumps(response).encode("utf-8"))

    def _receive_json(self, client_socket: socket.socket) -> dict[str, Any]:
        chunks: list[bytes] = []
        while True:
            chunk = client_socket.recv(4096)
            if not chunk:
                break
            chunks.append(chunk)
            if len(chunk) < 4096:
                break

        if not chunks:
            raise ValueError("Empty socket request.")
        return json.loads(b"".join(chunks).decode("utf-8"))


class RecommendationSocketClient:
    """Client used by the GUI to request a recommendation from the server."""

    def __init__(self, host: str = "127.0.0.1", port: int = 50555, timeout: int = 5) -> None:
        self.host = host
        self.port = port
        self.timeout = timeout

    def request_recommendation(self, weather: WeatherData, activity: str) -> dict[str, Any]:
        payload = {"weather": asdict(weather), "activity": activity}
        with socket.create_connection((self.host, self.port), timeout=self.timeout) as client_socket:
            client_socket.sendall(json.dumps(payload).encode("utf-8"))
            client_socket.shutdown(socket.SHUT_WR)
            response = self._receive_response(client_socket)

        decoded = json.loads(response.decode("utf-8"))
        if not decoded.get("ok"):
            raise ValueError(decoded.get("error", "Socket recommendation failed."))
        return decoded["recommendation"]

    def _receive_response(self, client_socket: socket.socket) -> bytes:
        chunks: list[bytes] = []
        while True:
            chunk = client_socket.recv(4096)
            if not chunk:
                break
            chunks.append(chunk)
        return b"".join(chunks)
