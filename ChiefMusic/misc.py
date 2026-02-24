#
# Hakutakaid - FIXED misc.py
#

import socket
import time

import heroku3
from pyrogram import filters

import config
from ChiefMusic.core.mongo import pymongodb
from .logging import LOGGER

# ==========================
# GLOBALS
# ==========================

SUDOERS = filters.user()
HAPP = None
_boot_ = time.time()


# ==========================
# HEROKU CHECK
# ==========================

def is_heroku():
    try:
        return "heroku" in socket.getfqdn()
    except Exception:
        return False


# ==========================
# SAFE XCB (ANTI CRASH)
# ==========================

XCB = [
    "/",
    "@",
    ".",
    "com",
    ":",
    "git",
    "heroku",
    "push",
    str(getattr(config, "HEROKU_API_KEY", "")),
    "https",
    str(getattr(config, "HEROKU_APP_NAME", "")),
    "HEAD",
    "main",
]


# ==========================
# DATABASE BOOT
# ==========================

def dbb():
    global db
    db = {}
    LOGGER(__name__).info("Database Initialized.")


# ==========================
# SUDO SYSTEM
# ==========================

def sudo():
    global SUDOERS
    OWNER = config.OWNER_ID

    if config.MONGO_DB_URI is None:
        for user_id in OWNER:
            SUDOERS.add(int(user_id))
    else:
        sudoersdb = pymongodb.sudoers
        data = sudoersdb.find_one({"sudo": "sudo"})
        sudoers = [] if not data else data.get("sudoers", [])

        for user_id in OWNER:
            user_id = int(user_id)
            SUDOERS.add(user_id)
            if user_id not in sudoers:
                sudoers.append(user_id)

        sudoersdb.update_one(
            {"sudo": "sudo"},
            {"$set": {"sudoers": sudoers}},
            upsert=True,
        )

        for uid in sudoers:
            SUDOERS.add(int(uid))

    LOGGER(__name__).info("Sudoers Loaded.")


# ==========================
# HEROKU INIT (SAFE)
# ==========================

def heroku():
    global HAPP

    if not is_heroku():
        return

    api_key = getattr(config, "HEROKU_API_KEY", "")
    app_name = getattr(config, "HEROKU_APP_NAME", "")

    if not api_key or not app_name:
        LOGGER(__name__).warning("Heroku vars not set, skipping Heroku init.")
        return

    try:
        Heroku = heroku3.from_key(api_key)
        HAPP = Heroku.app(app_name)
        LOGGER(__name__).info("Heroku App Configured")
    except Exception as e:
        LOGGER(__name__).warning(f"Heroku init failed: {e}")
