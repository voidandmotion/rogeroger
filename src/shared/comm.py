import socket
import threading
from typing import ClassVar, Self
import que
from proto import base_pkt, pkt_h, pkt_err, decode_pkt
import const
import time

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

    def send(self, pkt):
        self.send_queue.put(pkt)

    def recv(self) -> base_pkt:
        return self.recv_queue.get()

    def __send(self):
        while self.running:
            pkt = self.send_queue.get()

            if pkt is None:
                time.sleep(0.001)
                continue

            try:
                data = pkt.pack()
                print(f"[COMM] Sending {len(data)} bytes")
                self.conn.sendall(data)

            except OSError as exc:
                print(f"[COMM] Send error: {exc}")
                self.running = False

    def __listen(self):
        print("[COMM] Listener started")

        try:
            while self.running:
                data = bytearray()

                while len(data) < pkt_h.SIZE:
                    chunk = self.conn.recv(pkt_h.SIZE - len(data))

                    if not chunk:
                        time.sleep(0.001)
                        continue

                    data.extend(chunk)

                print(f"[COMM] Header received: {len(data)} bytes")

                raw_header = bytes(data)
                header = pkt_h.unpack(raw_header)

                print(f"[COMM] Header: {header}")

                if header.sz > const.MAX_PAYLOAD_SZ:
                    raise pkt_err("Payload too large")

                data = bytearray()

                while len(data) < header.sz:
                    chunk = self.conn.recv(header.sz - len(data))

                    if not chunk:
                        raise ConnectionError("Connection closed")

                    data.extend(chunk)

                pkt = decode_pkt(raw_header + bytes(data))

                print(f"[COMM] Packet decoded: {pkt}")

                self.recv_queue.put(pkt)

        except (ConnectionError, OSError, pkt_err) as exc:
            print(f"[COMM] Listener error: {exc}")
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

    def init(self) -> Self:
        return self

    def __exit__(self, exc_type, exc, tb):
        self.close()
        return False

class cli_comm(comm):
    def __init__(self, host, port):
        super().__init__()
        self.host = host
        self.port = port

    def init(self) -> Self:
        self.conn = socket.socket(
            socket.AF_INET,
            socket.SOCK_STREAM
        )

        self.conn.connect((self.host, self.port))

        return self

class srv_comm(comm):
    def __init__(self, host, port):
        super().__init__()

        self.host = host
        self.port = port
        self.sock = None

    def init(self) -> Self:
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
        
        cls.com.init()

    @classmethod
    def start(cls):
        cls.com.start()

    @classmethod
    def send(cls, pkt: base_pkt):
        cls.com.send(pkt)

    @classmethod
    def recv(cls) -> base_pkt | None:
        return cls.com.recv()

    @classmethod
    def close(cls):
        if cls.com is not None:
            cls.com.close()
            cls.com = None
