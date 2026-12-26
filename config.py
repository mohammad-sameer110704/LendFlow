import os

DB_HOST = os.environ.get("DB_HOST", "localhost")
DB_USER = os.environ.get("DB_USER", "root")
DB_PASSWORD = os.environ.get("DB_PASSWORD", "root")
DB_NAME = os.environ.get("DB_NAME", "lendflow")

SECRET_KEY = os.environ.get("SECRET_KEY", "change-this-secret")

SECRET_KEY = "change-this-secret"