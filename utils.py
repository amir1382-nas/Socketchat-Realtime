from typing import List
from config import ENCODING, MESSAGE_DELIMITER


def encode_message(msg: str) -> bytes:
    """Encode a message and append the delimiter."""
    return (msg + MESSAGE_DELIMITER).encode(ENCODING)


class MessageBuffer:
    """Buffer incoming TCP data and extract complete messages."""

    def __init__(self):
        self.buffer = bytearray()
        self.delimiter = MESSAGE_DELIMITER.encode(ENCODING)

    def feed(self, data: bytes) -> List[str]:
        """Add received bytes and return all complete messages."""
        self.buffer.extend(data)

        messages = []

        while True:
            delimiter_index = self.buffer.find(self.delimiter)

            if delimiter_index == -1:
                break

            message = bytes(self.buffer[:delimiter_index])

            del self.buffer[
                :delimiter_index + len(self.delimiter)
            ]

            messages.append(message.decode(ENCODING))

        return messages
        
