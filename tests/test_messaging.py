import socket

from config import BUFFER_SIZE, ENCODING, MESSAGE_DELIMITER
from utils import encode_message, MessageBuffer

from config import (
    BUFFER_SIZE,
    ENCODING,
    MESSAGE_DELIMITER,
    MAX_MESSAGE_SIZE,
)

from utils import (
    encode_message,
    MessageBuffer,
    MessageTooLargeError,
)
# ----------------------------------------
# Helper function for TCP tests
# ----------------------------------------

def receive_messages(sock, message_buffer):
    """Receive data until at least one complete message is available."""

    messages = []

    while not messages:
        data = sock.recv(BUFFER_SIZE)

        if not data:
            raise AssertionError("Connection closed before receiving a message.")

        messages.extend(message_buffer.feed(data))

    return messages


# ----------------------------------------
# 1. Message Encoding Tests
# ----------------------------------------

def test_encode_message():
    """Check that a message is encoded and terminated correctly."""

    result = encode_message("Hello")

    expected = ("Hello" + MESSAGE_DELIMITER).encode(ENCODING)

    assert result == expected


def test_encode_persian_message():
    """Check that Persian text is encoded correctly."""

    message = "سلام"

    result = encode_message(message)

    expected = (message + MESSAGE_DELIMITER).encode(ENCODING)

    assert result == expected


# ----------------------------------------
# 2. Message Receiving Tests
# ----------------------------------------

def test_receive_single_message():
    """Check receiving one complete message."""

    buffer = MessageBuffer()

    result = buffer.feed(encode_message("Hello"))

    assert result == ["Hello"]


def test_receive_multiple_messages():
    """Check receiving multiple messages in one data chunk."""

    buffer = MessageBuffer()

    data = (
        encode_message("Hello")
        + encode_message("World")
    )

    result = buffer.feed(data)

    assert result == ["Hello", "World"]


def test_receive_fragmented_message():
    """Check receiving a message split into multiple chunks."""

    buffer = MessageBuffer()

    data = encode_message("Hello")

    first_part = data[:2]
    second_part = data[2:]

    first_result = buffer.feed(first_part)
    second_result = buffer.feed(second_part)

    assert first_result == []
    assert second_result == ["Hello"]


def test_receive_complete_and_partial_messages():
    """Check receiving one complete and one incomplete message."""

    buffer = MessageBuffer()

    first_message = encode_message("Hello")
    second_message = encode_message("World")

    first_result = buffer.feed(
        first_message + second_message[:2]
    )

    second_result = buffer.feed(second_message[2:])

    assert first_result == ["Hello"]
    assert second_result == ["World"]


def test_receive_fragmented_persian_message():
    """Check that fragmented UTF-8 messages are decoded correctly."""

    buffer = MessageBuffer()

    data = encode_message("سلام")

    first_result = buffer.feed(data[:1])
    second_result = buffer.feed(data[1:])

    assert first_result == []
    assert second_result == ["سلام"]


# ----------------------------------------
# 3. TCP Socket Communication Test
# ----------------------------------------

def test_tcp_send_and_receive_both_directions():
    """Check sending and receiving messages over a local TCP connection."""

    server_buffer = MessageBuffer()
    client_buffer = MessageBuffer()

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:

        server.settimeout(2)
        server.bind(("127.0.0.1", 0))
        server.listen(1)

        server_address = server.getsockname()

        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as client:

            client.settimeout(2)
            client.connect(server_address)

            connection, address = server.accept()

            with connection:
                connection.settimeout(2)

                # Client sends a message to server
                client.sendall(encode_message("Hello Server"))

                received_by_server = receive_messages(
                    connection,
                    server_buffer
                )

                assert received_by_server == ["Hello Server"]

                # Server sends a response to client
                connection.sendall(encode_message("Hello Client"))

                received_by_client = receive_messages(
                    client,
                    client_buffer
                )

                assert received_by_client == ["Hello Client"]

# ----------------------------------------
# 4. Maximum Message Size Tests
# ----------------------------------------

def test_encode_message_at_maximum_size():
    """A message exactly at the maximum size should be accepted."""

    message = "A" * MAX_MESSAGE_SIZE

    result = encode_message(message)

    assert len(result) == MAX_MESSAGE_SIZE + len(
        MESSAGE_DELIMITER.encode(ENCODING)
    )


def test_encode_message_exceeding_maximum_size():
    """A message larger than the maximum size should be rejected."""

    message = "A" * (MAX_MESSAGE_SIZE + 1)

    try:
        encode_message(message)
        assert False, "Expected MessageTooLargeError"
    except MessageTooLargeError:
        pass


def test_persian_message_size_is_measured_in_bytes():
    """Message size must be measured in UTF-8 bytes, not characters."""

    message = "س" * 8192

    assert len(message) == 8192
    assert len(message.encode(ENCODING)) == MAX_MESSAGE_SIZE

    result = encode_message(message)

    assert result.startswith(message.encode(ENCODING))


def test_oversized_persian_message_is_rejected():
    """A Persian message exceeding the byte limit should be rejected."""

    message = "س" * 8193

    assert len(message) < MAX_MESSAGE_SIZE
    assert len(message.encode(ENCODING)) > MAX_MESSAGE_SIZE

    try:
        encode_message(message)
        assert False, "Expected MessageTooLargeError"
    except MessageTooLargeError:
        pass


def test_receive_message_at_maximum_size():
    """MessageBuffer should accept a message at the exact size limit."""

    buffer = MessageBuffer()
    message = "A" * MAX_MESSAGE_SIZE

    result = buffer.feed(
        message.encode(ENCODING) + MESSAGE_DELIMITER.encode(ENCODING)
    )

    assert result == [message]


def test_receive_oversized_message():
    """MessageBuffer should reject a message exceeding the size limit."""

    buffer = MessageBuffer()
    message = "A" * (MAX_MESSAGE_SIZE + 1)

    try:
        buffer.feed(
            message.encode(ENCODING) + MESSAGE_DELIMITER.encode(ENCODING)
        )
        assert False, "Expected MessageTooLargeError"
    except MessageTooLargeError:
        pass


def test_multiple_valid_messages_can_exceed_total_buffer_limit():
    """Multiple valid messages should be accepted in one data chunk."""

    buffer = MessageBuffer()

    message1 = "A" * 10000
    message2 = "B" * 10000

    result = buffer.feed(
        encode_message(message1) + encode_message(message2)
    )

    assert result == [message1, message2]