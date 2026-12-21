from gpiozero import Motor
from dataclasses import dataclass
import rov.config
import shared.const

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
            forward=rov.config.IN1_A_PIN, 
            backward=rov.config.IN2_A_PIN, 
            enable=rov.config.ENA_A_PIN
        ),
        b = Motor(
            forward=rov.config.IN3_A_PIN, 
            backward=rov.config.IN4_A_PIN, 
            enable=rov.config.ENB_A_PIN
        ),
        c = Motor(
            forward=rov.config.IN1_B_PIN, 
            backward=rov.config.IN2_B_PIN, 
            enable=rov.config.ENA_B_PIN
        ),
        d = Motor(
            forward=rov.config.IN3_B_PIN, 
            backward=rov.config.IN4_B_PIN, 
            enable=rov.config.ENB_B_PIN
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
        shared.const.MIN_MOTOR_RATIO, 
        min(shared.const.MAX_MOTOR_RATIO, abs(float(r)))
    )
