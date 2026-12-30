from gpiozero import Motor
from dataclasses import dataclass
import config
import const

@dataclass
class motors:
    a: Motor = None
    b: Motor = None
    c: Motor = None
    d: Motor = None

@dataclass
class motors_duty:
    a: float = 0.0
    b: float = 0.0
    c: float = 0.0
    d: float = 0.0

def init() -> motors:
    return motors(
        a = Motor(
            forward=config.IN1_A_PN, 
            backward=config.IN2_A_PN, 
            enable=config.ENA_A_PN
        ),
        b = Motor(
            forward=config.IN3_A_PN, 
            backward=config.IN4_A_PN, 
            enable=config.ENB_A_PN
        ),
        c = Motor(
            forward=config.IN1_B_PN, 
            backward=config.IN2_B_PN, 
            enable=config.ENA_B_PN
        ),
        d = Motor(
            forward=config.IN3_B_PN, 
            backward=config.IN4_B_PN, 
            enable=config.ENB_B_PN
        )
    )

def set(motors: motors, motors_duty: motors_duty) -> None:
    for motor, duty in zip(
        [motors.a, motors.b, motors.c, motors.d],
        [motors_duty.a, motors_duty.b, motors_duty.c, motors_duty.d]
    ):
        duty = __clamp(duty)

        if duty > 0:
            motor.forward(duty)
        elif duty < 0:
            motor.backward(duty)
        else:
            motor.stop()

def close(motors: motors) -> None:
    motors.a.close()
    motors.b.close()
    motors.c.close()
    motors.d.close()
    
    motors.a = None
    motors.b = None
    motors.c = None
    motors.d = None

def __clamp(r: float) -> float:
    return max(
        const.MIN_MOTOR_RATIO, 
        min(const.MAX_MOTOR_RATIO, abs(float(r)))
    )
