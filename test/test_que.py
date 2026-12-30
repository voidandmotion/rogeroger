import unittest
from src.shared import que, proto

class test_que(unittest.TestCase):
    def test_que_pass(self):
        h = proto.pkt_h(
            proto.pkt_t.TELEMETRY,
            proto.pri_t.NORMAL,
            0,
            1,
            0,
            b'\x00' * 16,
            0
        )
        p = proto.telem_pkt(
            h,
            1,
            2,
            3,
            4,
            5,
            6,
            7,
            8
        )

        q = que.cmd_q(1)
        q.put(p)
        
        self.assertEqual(h.id, q.get().header.id)

    def test_que_get_top_priority(self):
        h1 = proto.pkt_h(
            proto.pkt_t.TELEMETRY,
            proto.pri_t.NORMAL,
            0,
            1,
            0,
            b'\x00' * 16,
            0
        )
        p1 = proto.telem_pkt(
            h1,
            1,
            2,
            3,
            4,
            5,
            6,
            7,
            8
        )

        h2 = proto.pkt_h(
            proto.pkt_t.TELEMETRY,
            proto.pri_t.CRITICAL,
            0,
            1,
            1,
            b'\x01' * 16,
            0
        )
        p2 = proto.telem_pkt(
            h2,
            1,
            2,
            3,
            4,
            5,
            6,
            7,
            8
        )

        q = que.cmd_q(2)
        res1 = q.put(p1)
        res2 = q.put(p2)

        self.assertTrue(res1)
        self.assertTrue(res2)
        self.assertEqual(h2.id, q.get().header.id)

    def test_que_get_recent_when_priority_match(self):
        h1 = proto.pkt_h(
            proto.pkt_t.TELEMETRY,
            proto.pri_t.NORMAL,
            0,
            1,
            0,
            b'\x00' * 16,
            0
        )
        p1 = proto.telem_pkt(
            h1,
            1,
            2,
            3,
            4,
            5,
            6,
            7,
            8
        )

        h2 = proto.pkt_h(
            proto.pkt_t.TELEMETRY,
            proto.pri_t.NORMAL,
            0,
            1,
            1,
            b'\x01' * 16,
            0
        )
        p2 = proto.telem_pkt(
            h2,
            1,
            2,
            3,
            4,
            5,
            6,
            7,
            8
        )

        q = que.cmd_q(2)
        res1 = q.put(p1)
        res2 = q.put(p2)

        self.assertTrue(res1)
        self.assertTrue(res2)
        self.assertEqual(h1.id, q.get().header.id)

if __name__ == '__main__':
    unittest.main()
