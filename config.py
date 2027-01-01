import os

HOST = os.getenv("CHAT_HOST", "127.0.0.1")
PORT = int(os.getenv("CHAT_PORT", "5000"))

BUFFER_SIZE = 2048
ENCODING = "utf-8"
MESSAGE_DELIMITER = "\n"

MAX_MESSAGE_SIZE = 16 * 1024  # 16384 bytes