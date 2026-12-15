"""Construction zone: overtake an obstacle in the lane.

A small state machine driven by the LiDAR front distance:
FOLLOW -> obstacle closer than trigger -> SWERVE_OUT (steer into the other lane)
-> PASS (drive straight alongside) -> SWERVE_BACK -> FOLLOW.
"""


class ConstructionAvoider:
    def __init__(self, trigger=0.35, swerve_time=1.2, pass_time=2.0, speed=0.1, turn=0.9):
        self.trigger, self.swerve_time, self.pass_time = trigger, swerve_time, pass_time
        self.speed, self.turn = speed, turn
        self.state, self.t = "FOLLOW", 0.0

    def update(self, front_dist, dt):
        """Return (linear, angular) override, or None to keep normal lane following."""
        if self.state == "FOLLOW":
            if front_dist < self.trigger:
                self.state, self.t = "SWERVE_OUT", 0.0
            else:
                return None
        self.t += dt
        if self.state == "SWERVE_OUT":
            if self.t >= self.swerve_time:
                self.state, self.t = "PASS", 0.0
            return self.speed, self.turn
        if self.state == "PASS":
            if self.t >= self.pass_time:
                self.state, self.t = "SWERVE_BACK", 0.0
            return self.speed, 0.0
        if self.state == "SWERVE_BACK":
            if self.t >= self.swerve_time:
                self.state, self.t = "FOLLOW", 0.0
            return self.speed, -self.turn
        return None
