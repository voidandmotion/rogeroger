import time
import os
from enum import Enum, auto
from gpiozero import Device
from gpiozero.pins.lgpio import LGPIOFactory
from dotenv import load_dotenv
import const
from comm import comm_mgr
from proto import pkt_h, ack_pkt, pri_t, pkt_t, pkt_err
import motors as motors
import config

class main_st_ph(Enum):
    CONNECT     = auto()
    INIT        = auto()
    SEND_TEST   = auto()
    RECV_TEST   = auto()
    RUN         = auto()
    CLOSE       = auto()

class main_st:
    def __init__(self):
        self.main_st_ph = main_st_ph.CONNECT
        self.running = True
        self.motors = None

    def connect(self):
        try:
            load_dotenv()
            HOST = os.getenv("SRV_HOST")
            PORT = int(os.getenv("SRV_PORT"))

            comm_mgr.init(HOST, PORT, False)
            comm_mgr.start()

            self.main_st_ph = main_st_ph.INIT
        except Exception as e:
            print(e)
            self.main_st_ph = main_st_ph.CLOSE  

    def init(self):
        try:
            Device.pin_factory = LGPIOFactory(chip=config.LGPIO_CH)
            self.motors = motors.init()
            self.main_st_ph = main_st_ph.SEND_TEST
        except Exception as e:
            print(e)
            self.main_st_ph = main_st_ph.CLOSE

    def send_test(self):
        pkt = ack_pkt(
            header=pkt_h(
                packet_t    = pkt_t.ACK,
                priority_t  = pri_t.CRITICAL,
                seq         = 0,
                timestamp   = time.time_ns()
            )
        )
        comm_mgr.send(pkt)

        self.main_st_ph = main_st_ph.RECV_TEST

    def recv_test(self):
        try:
            time.sleep(const.TIMEOUT_DEF)
            pkt = comm_mgr.recv()

            if pkt is None:
                raise TimeoutError("Handshake timeout")
            if pkt.header.packet_t != pkt_t.ACK:
                raise pkt_err()

            self.main_st_ph = main_st_ph.RUN

        except Exception as e:
            print(e)
            self.main_st_ph = main_st_ph.CLOSE

    def operate(self):
        op = run_st()
        op.run()
        self.main_st_ph = main_st_ph.CLOSE

    def close(self):
        self.running = False

        try:
            if (self.motors != None):
                motors.close(self.motors)
        finally:
            comm_mgr.close()

    def run(self):
        while self.running:
            match self.main_st_ph:
                case main_st_ph.CONNECT:    self.connect()
                case main_st_ph.INIT:       self.init()
                case main_st_ph.SEND_TEST:  self.send_test()
                case main_st_ph.RECV_TEST:  self.recv_test()
                case main_st_ph.RUN:        self.operate()
                case main_st_ph.CLOSE:      self.close()

class run_st:
    def __init__(self):
        self.running = True

    def run(self):
        while self.running:
            break

        self.running = False

def main():
    main = main_st()
    main.run()

if __name__ == '__main__':
    main()
