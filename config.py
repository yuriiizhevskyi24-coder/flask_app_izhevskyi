import os

SECRET_KEY = os.environ.get("SECRET_KEY", "lab5-development-secret-key")
MAX_CONTENT_LENGTH = 2 * 1024 * 1024
