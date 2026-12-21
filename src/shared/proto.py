
import struct
import secrets
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import ClassVar, Self
from enum import IntEnum
import shared.const

class pkt_t(IntEnum):
    ACK         = 0
    CONTROL     = 1
    TELEMETRY   = 2
    VIDEO       = 3

class pri_t(IntEnum):
    CRITICAL    = 0
    HIGH        = 1
    NORMAL      = 2
    LOW         = 3

class pkt_err(Exception):
    pass

@dataclass
class pkt_h:
    FORMAT: ClassVar[str] = "!BBIQ16sI"
    SIZE:   ClassVar[int] = struct.calcsize(FORMAT)

    packet_t:   pkt_t
    priority_t: pri_t
    seq:        int
    timestamp:  int
    id:         bytes   = field(default_factory=lambda: secrets.token_bytes(16))
    sz:         int     = 0

    def pack(self) -> bytes:
        return struct.pack(
            self.FORMAT,
            self.packet_t,
            self.priority_t,
            self.seq,
            self.timestamp,
            self.id,
            self.sz,
        )

    @classmethod
    def unpack(cls, data: bytes) -> Self:
        if len(data) != cls.SIZE:
            raise pkt_err("Invalid header size")

        try:
            packet_t, priority_t, seq, timestamp, packet_id, sz = (
                struct.unpack(cls.FORMAT, data)
            )

            return cls(
                packet_t=pkt_t(packet_t),
                priority_t=pri_t(priority_t),
                seq=seq,
                timestamp=timestamp,
                id=packet_id,
                sz=sz,
            )

        except (ValueError, struct.error) as exc:
            raise pkt_err("Invalid packet header") from exc

@dataclass
class base_pkt(ABC):
    header: pkt_h

    @abstractmethod
    def pack(self) -> bytes:
        ...

    @classmethod
    @abstractmethod
    def unpack(cls, header: pkt_h, data: bytes) -> Self:
        ...

    def pack_payload(self, payload: bytes) -> bytes:
        self.header.sz = len(payload)
        return self.header.pack() + payload

@dataclass
class ack_pkt(base_pkt):
    FORMAT: ClassVar[str] = "!"
    SIZE:   ClassVar[int] = struct.calcsize(FORMAT)

    def pack(self) -> bytes:
        payload = struct.pack(self.FORMAT)
        return self.pack_payload(payload)

    @classmethod
    def unpack(cls, header: pkt_h, data: bytes) -> Self:
        if len(data) != cls.SIZE:
            raise pkt_err("Invalid ACK payload size")

        return cls(header=header)

@dataclass
class ctl_pkt(base_pkt):
    FORMAT: ClassVar[str] = "!ffff"
    SIZE:   ClassVar[int] = struct.calcsize(FORMAT)

    motor_a_duty: float = 0.0
    motor_b_duty: float = 0.0
    motor_c_duty: float = 0.0
    motor_d_duty: float = 0.0

    def pack(self) -> bytes:
        payload = struct.pack(
            self.FORMAT,
            self.motor_a_duty,
            self.motor_b_duty,
            self.motor_c_duty,
            self.motor_d_duty,
        )

        return self.pack_payload(payload)

    @classmethod
    def unpack(cls, header: pkt_h, data: bytes) -> Self:
        if len(data) != cls.SIZE:
            raise pkt_err("Invalid CONTROL payload size")

        payload = struct.unpack(cls.FORMAT, data)

        return cls(
            header=header,
            **dict(zip(
                (
                    "motor_a_duty",
                    "motor_b_duty",
                    "motor_c_duty",
                    "motor_d_duty",
                ),
                payload,
            )),
        )

@dataclass
class telem_pkt(base_pkt):
    FORMAT: ClassVar[str] = "!fiffffff"
    SIZE:   ClassVar[int] = struct.calcsize(FORMAT)

    uptime:         float   = 0.0
    sig_lvl:        int     = 0
    cpu_temp:       float   = 0.0
    cpu_load:       float   = 0.0
    motor_a_duty:   float   = 0.0
    motor_b_duty:   float   = 0.0
    motor_c_duty:   float   = 0.0
    motor_d_duty:   float   = 0.0

    def pack(self) -> bytes:
        payload = struct.pack(
            self.FORMAT,
            self.uptime,
            self.sig_lvl,
            self.cpu_temp,
            self.cpu_load,
            self.motor_a_duty,
            self.motor_b_duty,
            self.motor_c_duty,
            self.motor_d_duty,
        )

        return self.pack_payload(payload)

    @classmethod
    def unpack(cls, header: pkt_h, data: bytes) -> Self:
        if len(data) != cls.SIZE:
            raise pkt_err("Invalid TELEMETRY payload size")

        payload = struct.unpack(cls.FORMAT, data)

        return cls(
            header=header,
            **dict(zip(
                (
                    "uptime",
                    "sig_lvl",
                    "cpu_temp",
                    "cpu_load",
                    "motor_a_duty",
                    "motor_b_duty",
                    "motor_c_duty",
                    "motor_d_duty",
                ),
                payload,
            )),
        )

@dataclass
class vid_pkt(base_pkt):
    data: bytes = b""

    def pack(self) -> bytes:
        return self.pack_payload(self.data)

    @classmethod
    def unpack(cls, header: pkt_h, data: bytes) -> Self:
        return cls(
            header=header,
            data=data,
        )

def decode_pkt(data: bytes) -> base_pkt:
    if len(data) < pkt_h.SIZE:
        raise pkt_err("Incomplete packet header")

    header = pkt_h.unpack(data[:pkt_h.SIZE])
    payload = data[pkt_h.SIZE:]

    if header.sz > const.MAX_PAYLOAD_SIZE:
        raise pkt_err("Payload exceeds maximum size")

    if len(payload) != header.sz:
        raise pkt_err("Invalid packet payload size")

    match header.packet_t:
        case pkt_t.ACK:
            return ack_pkt.unpack(header, payload)

        case pkt_t.CONTROL:
            return ctl_pkt.unpack(header, payload)

        case pkt_t.TELEMETRY:
            return telem_pkt.unpack(header, payload)

        case pkt_t.VIDEO:
            return vid_pkt.unpack(header, payload)

        case _:
            raise pkt_err("Unknown packet type")
