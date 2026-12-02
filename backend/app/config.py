import os


class Settings:
    app_title = "Shortest Path Finder"

    cors_origins = [o.strip() for o in os.getenv("CORS_ORIGINS", "*").split(",")]

    speed_mps = float(os.getenv("SPEED_MPS", "13.9"))

    graph_file = os.getenv("GRAPH_FILE", "").strip()


settings = Settings()
