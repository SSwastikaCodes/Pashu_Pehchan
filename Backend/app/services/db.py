from __future__ import annotations
from flask import current_app
from pymongo import MongoClient, ASCENDING
import gridfs

mongo_client: MongoClient | None = None
mongo_db = None
fs = None


def init_db(app):
    global mongo_client, mongo_db, fs
    if mongo_client is None:
        mongo_client = MongoClient(app.config["MONGODB_URI"])  # Connection pooling by default
        mongo_db = mongo_client[app.config["MONGODB_DB"]]
        fs = gridfs.GridFS(mongo_db)

        # Indexes
        mongo_db["users"].create_index([("email", ASCENDING)], unique=True)
        mongo_db["users"].create_index([("username", ASCENDING)], unique=True)
        mongo_db["uploads"].create_index([("ownerId", ASCENDING), ("uploadedAt", ASCENDING)])
        mongo_db["predictions"].create_index([("userId", ASCENDING), ("createdAt", ASCENDING)])
        mongo_db["chats"].create_index([("userId", ASCENDING), ("createdAt", ASCENDING)])


def get_db():
    return mongo_db


def get_fs():
    return fs
