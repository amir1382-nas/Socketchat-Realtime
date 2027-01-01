from typing import List

from config import (
    ENCODING,
    MESSAGE_DELIMITER,
    MAX_MESSAGE_SIZE,
)


class MessageTooLargeError(ValueError):
    """Raised when a message exceeds the maximum allowed size."""


def encode_message(msg: str) -> bytes:
    """Encode a message and append the delimiter."""

    if not isinstance(msg, str):
        raise TypeError("Message must be a string.")

    encoded_message = msg.encode(ENCODING)

    if len(encoded_message) > MAX_MESSAGE_SIZE:
        raise MessageTooLargeError(
            f"Message exceeds maximum size of "
            f"{MAX_MESSAGE_SIZE} bytes."
        )

    delimiter = MESSAGE_DELIMITER.encode(ENCODING)

    return encoded_message + delimiter


class MessageBuffer:
    """Buffer incoming TCP data and extract complete messages."""

    def __init__(self, max_message_size: int = MAX_MESSAGE_SIZE):

        if isinstance(max_message_size, bool) or not isinstance(
            max_message_size, int
        ):
            raise TypeError("Maximum message size must be an integer.")

        if max_message_size <= 0:
            raise ValueError("Maximum message size must be positive.")

        self.buffer = bytearray()
        self.delimiter = MESSAGE_DELIMITER.encode(ENCODING)
        self.max_message_size = max_message_size

    def feed(self, data: bytes) -> List[str]:
        """Add received bytes and return all complete messages."""

        if not isinstance(data, (bytes, bytearray, memoryview)):
            raise TypeError("Received data must be bytes-like.")

        self.buffer.extend(data)

        messages = []

        while True:
            delimiter_index = self.buffer.find(self.delimiter)

            if delimiter_index == -1:
                break

            if delimiter_index > self.max_message_size:
                raise MessageTooLargeError(
                    f"Received message exceeds maximum size of "
                    f"{self.max_message_size} bytes."
                )

            message = bytes(self.buffer[:delimiter_index])

            del self.buffer[
                :delimiter_index + len(self.delimiter)
            ]

            messages.append(message.decode(ENCODING))

        if len(self.buffer) > self.max_message_size:
            raise MessageTooLargeError(
                f"Received message exceeds maximum size of "
                f"{self.max_message_size} bytes."
            )

        return messages