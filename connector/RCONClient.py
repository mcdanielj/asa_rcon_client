import socket
import struct

class RCONClient:
    AUTH_FAILURE = -1

    def __init__(self, host, port, password, verbosity, timeout):

        self.host = host
        self.port = port
        self.password = password
        self.socket = None
        self.request_id = 0
        #self.verbosity = verbosity if verbosity is not None else RCONClient.DEFAULT_VERBOSITY
        self.verbosity = verbosity
        #self.timeout = timeout if verbosity is not None else RCONClient.DEFAULT_TIMEOUT
        self.timeout = timeout

    def __enter__(self):
        self.connect()
        if not self.login():
            raise Exception("Authentication failed.")
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        self.close()

    def connect(self):
        """Establishes a TCP connection to the RCON server."""
        self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.socket.settimeout(self.timeout)
        try:
            self.socket.connect((self.host, self.port))
            if self.verbosity:
              print("Connection established.")
        except ConnectionRefusedError:
            raise Exception("Server is not reachable. Connection refused.")
        except socket.error as e:
            raise Exception(f"Socket error: {e}")

    def login(self):
        """Performs login/authentication with the RCON server using the provided password."""
        if self.socket:
            packet = self._create_packet(3, self.password)
            self.socket.send(packet)
            response = self._receive_response()
            if response['request_id'] == self.AUTH_FAILURE:
                print("Authentication failed: Incorrect password.")
                return False
            if self.verbosity:
                 print("Authentication successful.")
            return True
        return False

    def command(self, cmd):
        """Sends a command to the RCON server and returns the response."""
        if self.socket:
            packet = self._create_packet(2, cmd)
            self.socket.send(packet)
            response = self._receive_response()
            return response['body']

    def close(self):
        """Closes the socket connection to the RCON server."""
        if self.socket:
            self.socket.close()
            if self.verbosity:
              print("Connection closed.")

    def _create_packet(self, request_type, body):
        """Creates a packet to be sent to the RCON server."""
        self.request_id += 1
        body_encoded = body.encode('utf-8')
        packet_size = 10 + len(body_encoded)
        packet = struct.pack('<3i', packet_size, self.request_id, request_type) + body_encoded + b'\x00\x00'
        return packet

    def _receive_response(self):
        """Receives and parses the response from the RCON server."""
        try:
            response_data = self.socket.recv(4096)
            if len(response_data) < 12:
                raise Exception("Incomplete response received from the server.")

            response_size, request_id, response_type = struct.unpack('<3i', response_data[:12])
            body = response_data[12:response_size + 4].decode('utf-8').strip()
            return {'size': response_size, 'request_id': request_id, 'type': response_type, 'body': body}
        except socket.timeout:
            raise Exception("Socket timeout occurred while waiting for the response.")
        except Exception as e:
            raise Exception(f"Error receiving response: {e}")
    
