import socket
import threading
from typing import ClassVar, Self
import shared.queue as que
from shared.proto import base_pkt, pkt_h, pkt_err, decode_pkt
import shared.const

class comm_err(Exception):
    pass

class comm:

    def __init__(self):
        self.conn = None
        self.running = False

        self.send_queue = que.cmd_q()
        self.recv_queue = que.cmd_q()

        self.send_thread = None
        self.listen_thread = None

    def start(self):
        self.running = True

        self.send_thread = threading.Thread(
            target=self.__send,
            daemon=True
        )

        self.listen_thread = threading.Thread(
            target=self.__listen,
            daemon=True
        )

        self.send_thread.start()
        self.listen_thread.start()

    def send(self, data):
        self.send_queue.put(data)

    def recv(self, timeout=None) -> base_pkt:
        return self.recv_queue.get(timeout=timeout)

    def __send(self):
        while self.running:
            data = self.send_queue.get()

            if data is None:
                continue

            try:
                self.conn.sendall(data)
            except OSError:
                self.running = False
                break

    def __listen(self):
        try:
            while self.running:

                # Read complete header
                data = bytearray()

                while len(data) < pkt_h.SIZE:
                    chunk = self.conn.recv(pkt_h.SIZE - len(data))
                    if not chunk:
                        raise ConnectionError("Connection closed")

                    data.extend(chunk)

                raw_header = bytes(data)
                header = pkt_h.unpack(raw_header)
                if header.sz > const.MAX_PAYLOAD_SIZE:
                    raise pkt_err("Payload too large")

                # Read complete payload
                data = bytearray()

                while len(data) < header.sz:
                    chunk = self.conn.recv(header.sz - len(data))
                    if not chunk:
                        raise ConnectionError("Connection closed")

                    data.extend(chunk)

                payload = bytes(data)
                pkt = decode_pkt(raw_header + payload)
                self.recv_queue.put(pkt)

        except (ConnectionError, OSError, pkt_err) as exc:
            self.running = False

    def close(self):
        self.running = False

        if self.conn:
            try:
                self.conn.shutdown(socket.SHUT_RDWR)
            except OSError:
                pass
            try:
                self.conn.close()
            except OSError:
                pass

        current = threading.current_thread()

        for thread in (self.send_thread, self.listen_thread):
            if thread and thread is not current:
                thread.join(timeout=1.0)

    def __enter__(self) -> Self:
        return self

    def __exit__(self, exc_type, exc, tb):
        self.close()
        return False

class cli_comm(comm):

    def __init__(self, host, port):
        super().__init__()
        self.host = host
        self.port = port

    def __enter__(self) -> Self:
        self.conn = socket.socket(
            socket.AF_INET,
            socket.SOCK_STREAM
        )

        self.conn.connect((self.host, self.port))
        self.start()

        return self

class srv_comm(comm):

    def __init__(self, host, port):
        super().__init__()

        self.host = host
        self.port = port
        self.sock = None

    def __enter__(self) -> Self:
        self.sock = socket.socket(
            socket.AF_INET,
            socket.SOCK_STREAM
        )

        self.sock.setsockopt(
            socket.SOL_SOCKET,
            socket.SO_REUSEADDR,
            1
        )

        self.sock.bind((self.host, self.port))
        self.sock.listen(1)
        self.conn, address = self.sock.accept()
        self.start()

        return self

    def close(self):
        super().close()

        if self.sock:
            self.sock.close()

class comm_mgr:
    com: ClassVar[comm | None] = None

    @classmethod
    def init(cls, host, port, is_srv: bool):
        if is_srv:
            cls.com = srv_comm(host, port)
        else:
            cls.com = cli_comm(host, port)

    @classmethod
    def start(cls):
        cls.com.start()

    @classmethod
    def send(cls, pkt: base_pkt):
        cls.com.send(pkt.pack())

    @classmethod
    def recv(cls, timeout=None) -> base_pkt | None:
        return cls.com.recv(timeout)

    @classmethod
    def close(cls):
        if cls.com is not None:
            cls.com.close()
            cls.com = None
