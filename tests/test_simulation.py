import math
import unittest

import pybullet as p

from simulation import create_scene, step_simulation


class HumanoidSimulationTest(unittest.TestCase):
    def test_robot_remains_upright(self):
        robot, controller = create_scene(gui=False)
        try:
            for _ in range(1200):
                step_simulation(robot, controller)
            position, orientation = p.getBasePositionAndOrientation(robot)
            self.assertTrue(
                all(math.isfinite(value) for value in (*position, *orientation))
            )
            self.assertLess(abs(position[0]), 0.1)
            self.assertLess(abs(position[2]), 0.1)
            self.assertGreater(position[1], 0.7)
            self.assertLess(position[1], 1.0)
            self.assertGreater(abs(orientation[3]), 0.99)
        finally:
            p.disconnect()

    def test_humanoid_feet_are_on_ground(self):
        robot, _ = create_scene(gui=False)
        try:
            min_y = min(
                p.getAABB(robot, index)[0][1]
                for index in range(-1, p.getNumJoints(robot))
            )
            self.assertLess(min_y, 0.05)
            self.assertGreater(min_y, -0.05)
        finally:
            p.disconnect()


if __name__ == "__main__":
    unittest.main()
