import os
from pathlib import Path

from academy.server import create_server


def main():
    root = Path(__file__).resolve().parent
    port = int(os.environ.get("PORT", "8000"))
    database = os.environ.get("ENGLISH_ACADEMY_DB", str(root / "english_academy.db"))
    server = create_server("127.0.0.1", port, database, root / "static")
    print(f"English Academy est disponible sur http://127.0.0.1:{port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
