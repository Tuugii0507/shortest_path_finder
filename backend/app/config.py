"""Runtime configuration, read from environment variables (with defaults)."""

import os


class Settings:
    app_title = "Shortest Path Finder"

    # Comma-separated list of allowed frontend origins for CORS. "*" in dev.
    cors_origins = [o.strip() for o in os.getenv("CORS_ORIGINS", "*").split(",")]

    # Assumed average speed for the duration estimate (m/s). ~13.9 m/s ≈ 50 km/h.
    speed_mps = float(os.getenv("SPEED_MPS", "13.9"))

    # Path to a real OpenStreetMap graph (JSON). Empty -> use the built-in sample.
    graph_file = os.getenv("GRAPH_FILE", "").strip()


settings = Settings()
