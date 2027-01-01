import math
import unittest

import pybullet as p

from simulation import create_scene, step_simulation


class HumanoidSimulationTest(unittest.TestCase):
    def test_joint_states_remain_finite(self):
        robot, joints = create_scene(gui=False)
        try:
            for step in range(120):
                step_simulation(robot, joints, step)
            for index in joints.values():
                self.assertTrue(math.isfinite(p.getJointState(robot, index)[0]))
        finally:
            p.disconnect()

    def test_humanoid_feet_are_on_ground(self):
        robot, _ = create_scene(gui=False)
        try:
            min_z = min(
                p.getAABB(robot, index)[0][2]
                for index in range(-1, p.getNumJoints(robot))
            )
            self.assertAlmostEqual(min_z, 0.0, places=5)
        finally:
            p.disconnect()


if __name__ == "__main__":
    unittest.main()
