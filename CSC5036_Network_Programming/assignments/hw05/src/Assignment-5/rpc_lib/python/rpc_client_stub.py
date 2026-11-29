import socket
import struct
import json  # Use standard json module
from typing import Any, List, Tuple, Union

# Import only exceptions, not marshal functions
# Use absolute import because rpc_lib/python is added to sys.path
from rpc_exceptions import (
    ConnectionError,
    RPCError,
    FunctionNotFoundError,
    ExecutionError,
    ProtocolError,
    MarshalingError,  # Keep for JSON encoding/decoding issues
)

# Type alias for RPC values in Python (can be any JSON-serializable type)
RPCValue = Union[int, float, str, bool, None, List[Any], dict]


class RPCClient:
    """Client stub for making RPC calls to a C++ server using JSON."""

    def __init__(self, host: str, port: int):
        """
        Initializes the RPC client but does not connect yet.
        Args:
            host: The hostname or IP address of the server.
            port: The port number of the server.
        """
        self.host = host
        self.port = port
        self.sock: Union[socket.socket, None] = None
        self._is_connected = False

    def connect(self):
        """
        TODO: Establish a connection to the RPC server.

        Your implementation should:
        1. Check if already connected
        2. Create a new socket
        3. Connect to the server using the host and port
        4. Handle any socket errors appropriately
        5. Update the connection state
        """
        if self._is_connected:
            return
        try:
            self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.sock.connect((self.host, self.port))
            self._is_connected = True
        except OSError as exc:
            self._handle_socket_error(exc, "connect")
        

    def disconnect(self):
        """
        TODO: Close the connection to the RPC server.

        Your implementation should:
        1. Check if already disconnected
        2. Properly shutdown the socket
        3. Close the socket
        4. Handle any socket errors
        5. Update the connection state
        """
        sock, self.sock = self.sock, None
        self._is_connected = False
        if sock is not None:
            try:
                sock.shutdown(socket.SHUT_RDWR)
            except OSError:
                pass
            finally:
                try:
                    sock.close()
                except OSError:
                    pass
        

    def _send_all(self, data: bytes):
        """
        TODO: Helper method to send all data reliably.

        Your implementation should:
        1. Check if connected
        2. Use sock.sendall() to send data
        3. Handle socket errors and timeouts
        """
        if not self._is_connected or self.sock is None:
            raise ConnectionError("Client is disconnected")
        try:
            self.sock.sendall(data)
        except OSError as exc:
            self._handle_socket_error(exc, "send")
        

    def _recv_all(self, num_bytes: int) -> bytes:
        """
        TODO: Helper method to receive an exact number of bytes reliably.

        Your implementation should:
        1. Check if connected
        2. Create a buffer to store received data
        3. Loop until all requested bytes are received
        4. Handle partial receives, socket errors, and timeouts
        5. Return the complete received data
        """
        if not self._is_connected or self.sock is None:
            raise ConnectionError("Client is disconnected")
        chunks = bytearray()
        while len(chunks) < num_bytes:
            try:
                chunk = self.sock.recv(min(num_bytes - len(chunks), 65536))
            except InterruptedError:
                continue
            except OSError as exc:
                self._handle_socket_error(exc, "receive")
            if not chunk:
                self._handle_socket_error(EOFError("Peer closed connection"), "receive")
            chunks.extend(chunk)
        return bytes(chunks)
        

    def _handle_socket_error(self, e: Exception, operation: str):
        """
        TODO: Handles socket errors, updates connection state, and raises ConnectionError.

        Your implementation should:
        1. Disconnect the socket
        2. Raise a ConnectionError with appropriate message
        """
        self.disconnect()
        raise ConnectionError(f"{operation}: {e}") from e
        

    def call(self, func_name: str, *args: RPCValue) -> RPCValue:
        """
        TODO: Make an RPC call to the server using JSON.

        This is the core RPC method that implements the client-side protocol.
        Your implementation should:
        1. Check if connected
        2. Construct a JSON request with the function name and arguments
        3. Send the request with appropriate length prefix
        4. Receive the response with length prefix
        5. Parse and validate the JSON response
        6. Handle different status codes (success, error)
        7. Return the result or raise appropriate exceptions

        Args:
            func_name: The name of the function to call.
            *args: The arguments to pass to the function (must be JSON-serializable).

        Returns:
            The return value from the remote function.

        Raises:
            ConnectionError: If not connected or connection fails during call.
            MarshalingError: If request/response JSON encoding/decoding fails.
            ProtocolError: If the server response violates the expected JSON structure.
            FunctionNotFoundError: If the server indicates the function doesn't exist.
            ExecutionError: If the server indicates an error during function execution.
            RPCError: For other RPC-related errors.
        """
        if not self._is_connected:
            raise ConnectionError("Client is disconnected")
        try:
            payload = json.dumps({"function": func_name, "args": args},
                                 allow_nan=False).encode("utf-8")
            frame = struct.pack("!I", len(payload)) + payload
        except (TypeError, ValueError, OverflowError, RecursionError, struct.error) as exc:
            raise MarshalingError(str(exc)) from exc
        self._send_all(frame)
        length = struct.unpack("!I", self._recv_all(4))[0]
        data = self._recv_all(length)
        try:
            response = json.loads(data.decode("utf-8"),
                                  parse_constant=lambda value: (_ for _ in ()).throw(ValueError(value)))
        except (ValueError, UnicodeError, RecursionError) as exc:
            raise ProtocolError("Response is not valid JSON") from exc
        if not isinstance(response, dict):
            raise ProtocolError("Response must be an object")
        status = response.get("status")
        if status == "success" and "result" in response:
            return response["result"]
        if status == "error" and isinstance(response.get("message"), str):
            message = response["message"]
            if message.lower().startswith("function not found"):
                raise FunctionNotFoundError(message)
            raise ExecutionError(message)
        raise ProtocolError("Invalid response status or missing response field")

    # Context manager support - we provide these for convenience
    def __enter__(self):
        """Enter the runtime context related to this object."""
        self.connect()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Exit the runtime context related to this object."""
        self.disconnect()
