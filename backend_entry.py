import os
from backend.app import main

if __name__ == "__main__":
    os.environ.setdefault("APP_HOST", "127.0.0.1")
    os.environ.setdefault("APP_PORT", "5000")
    main()
