import argparse
import math
import time

import pybullet as p
import pybullet_data

MODEL_SCALE = 0.3
TIME_STEP = 1 / 60


def movable_joints(robot):
    joints = {}
    for index in range(p.getNumJoints(robot)):
        info = p.getJointInfo(robot, index)
        if info[2] in (p.JOINT_REVOLUTE, p.JOINT_SPHERICAL):
            joints[info[1].decode("utf-8")] = index
    return joints


def joint_target(name, phase):
    side_offset = 0.0 if name.startswith("right") else math.pi
    if "knee" in name:
        return -0.3 + 0.1 * math.sin(phase + side_offset)
    if "elbow" in name:
        return 0.4 + 0.2 * math.sin(phase + side_offset)
    return 0.15 + 0.05 * math.sin(phase + side_offset)


def create_scene(gui=False):
    p.connect(p.GUI if gui else p.DIRECT)
    p.setAdditionalSearchPath(pybullet_data.getDataPath())
    p.setGravity(0, 0, -9.81)
    p.setTimeStep(TIME_STEP)
    p.loadURDF("plane.urdf")

    orientation = p.getQuaternionFromEuler([math.pi / 2, 0, 0])
    robot = p.loadURDF(
        "humanoid/humanoid.urdf",
        [0, 0, 0],
        orientation,
        useFixedBase=True,
        globalScaling=MODEL_SCALE,
    )
    min_z = min(
        p.getAABB(robot, index)[0][2]
        for index in range(-1, p.getNumJoints(robot))
    )
    p.resetBasePositionAndOrientation(robot, [0, 0, -min_z], orientation)

    if gui:
        p.resetDebugVisualizerCamera(
            cameraDistance=4,
            cameraYaw=45,
            cameraPitch=-20,
            cameraTargetPosition=[0, 0, 1],
        )

    return robot, movable_joints(robot)


def step_simulation(robot, joints, step):
    phase = step * 0.02
    for name, index in joints.items():
        p.setJointMotorControl2(
            robot,
            index,
            p.POSITION_CONTROL,
            targetPosition=joint_target(name, phase),
            force=10,
        )
    p.stepSimulation()


def run_simulation(gui, steps):
    robot, joints = create_scene(gui=gui)
    step = 0
    try:
        while p.isConnected() and (steps is None or step < steps):
            step_simulation(robot, joints, step)
            step += 1
            if gui:
                time.sleep(TIME_STEP)
    finally:
        if p.isConnected():
            p.disconnect()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--headless", action="store_true")
    parser.add_argument("--steps", type=int, default=None)
    args = parser.parse_args()

    steps = args.steps
    if args.headless and steps is None:
        steps = 600
    if steps is not None and steps <= 0:
        parser.error("--steps doit être supérieur à zéro")

    run_simulation(gui=not args.headless, steps=steps)


if __name__ == "__main__":
    main()
