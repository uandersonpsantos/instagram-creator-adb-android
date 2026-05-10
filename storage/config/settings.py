import os


class Settings:
    INSTAGRAM_PACKAGE = "com.instagram.android"
    WAIT_SECONDS = 10
    ATTEMPTS = 3
    DELAY = 1.5
    GLOBAL_FLOW_TIMEOUT = 240
    DNCONSOLE_PATH = r"D:\LDPlayer\LDPlayer9\dnconsole.exe"
    EMULATOR_COUNT = 1
    ROTATION_BATCH = 20
    LOG_FILE = "storage/logs/automation.log"
    LOG_LEVEL = "INFO"


def get_settings():
    return Settings()
