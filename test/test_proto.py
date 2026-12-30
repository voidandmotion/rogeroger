import unittest
from src.shared import proto

class test_pkt_h(unittest.TestCase):
    def test_pack_header_pass(self):
        p_packed = proto.pkt_h(
            proto.pkt_t.ACK,
            proto.pri_t.NORMAL,
            0,
            1,
            0,
            b'\x00' * 16,
            0
        ).pack()

        p_unpacked = proto.pkt_h.unpack(p_packed)

        self.assertEqual(proto.pkt_t.ACK, p_unpacked.packet_t)
        self.assertEqual(proto.pri_t.NORMAL, p_unpacked.priority_t)
        self.assertEqual(0, p_unpacked.seq)
        self.assertEqual(0, p_unpacked.timestamp)
        self.assertEqual(b'\x00' * 16, p_unpacked.id)
        self.assertEqual(0, p_unpacked.sz)

class test_ack_pkt(unittest.TestCase):
    def test_ack_pkt_pass(self):
        h = proto.pkt_h(
            proto.pkt_t.ACK,
            proto.pri_t.NORMAL,
            0,
            1,
            0,
            b'\x00' * 16,
            0
        )
        packed = proto.ack_pkt(h).pack()

        unpacked = proto.ack_pkt.unpack(h, packed[proto.pkt_h.SIZE:])

        self.assertEqual(h, unpacked.header)
        self.assertEqual(0, h.sz)

class test_ctl_pkt(unittest.TestCase):
    def test_ctl_pkt_pass(self):
        h = proto.pkt_h(
            proto.pkt_t.CONTROL,
            proto.pri_t.NORMAL,
            0,
            1,
            0,
            b'\x00' * 16,
            0
        )
        packed = proto.ctl_pkt(
            h,
            1,
            2,
            3,
            4
        ).pack()

        unpacked = proto.ctl_pkt.unpack(h, packed[proto.pkt_h.SIZE:])

        self.assertEqual(h, unpacked.header)
        self.assertEqual(16, h.sz)
        self.assertEqual(1, unpacked.motor_a_duty)
        self.assertEqual(2, unpacked.motor_b_duty)
        self.assertEqual(3, unpacked.motor_c_duty)
        self.assertEqual(4, unpacked.motor_d_duty)

class test_telem_pkt(unittest.TestCase):
    def test_telem_pkt_pass(self):
        h = proto.pkt_h(
            proto.pkt_t.TELEMETRY,
            proto.pri_t.NORMAL,
            0,
            1,
            0,
            b'\x00' * 16,
            0
        )
        packed = proto.telem_pkt(
            h,
            1,
            2,
            3,
            4,
            5,
            6,
            7,
            8
        ).pack()

        unpacked = proto.telem_pkt.unpack(h, packed[proto.pkt_h.SIZE:])

        self.assertEqual(h, unpacked.header)
        self.assertEqual(32, h.sz)
        self.assertEqual(1, unpacked.uptime)
        self.assertEqual(2, unpacked.sig_lvl)
        self.assertEqual(3, unpacked.cpu_temp)
        self.assertEqual(4, unpacked.cpu_load)
        self.assertEqual(5, unpacked.motor_a_duty)
        self.assertEqual(6, unpacked.motor_b_duty)
        self.assertEqual(7, unpacked.motor_c_duty)
        self.assertEqual(8, unpacked.motor_d_duty)

class test_decode_pkt(unittest.TestCase):
    def test_decode_pkt_pass(self):
        h = proto.pkt_h(
            proto.pkt_t.TELEMETRY,
            proto.pri_t.NORMAL,
            0,
            1,
            0,
            b'\x00' * 16,
            0
        )
        packed = proto.telem_pkt(
            h,
            1,
            2,
            3,
            4,
            5,
            6,
            7,
            8
        ).pack()

        unpacked = proto.decode_pkt(packed)

        self.assertEqual(type(unpacked), proto.telem_pkt)

if __name__ == '__main__':
    unittest.main()
