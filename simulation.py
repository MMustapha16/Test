import argparse
import math
import time

import pybullet as p
import pybullet_data

MODEL_SCALE = 0.25
TIME_STEP = 1 / 600
JOINT_NAMES = (
    "chest",
    "neck",
    "right_hip",
    "right_knee",
    "right_ankle",
    "right_shoulder",
    "right_elbow",
    "left_hip",
    "left_knee",
    "left_ankle",
    "left_shoulder",
    "left_elbow",
)


def controlled_joints(robot):
    indices_by_name = {}
    for index in range(p.getNumJoints(robot)):
        name = p.getJointInfo(robot, index)[1].decode("utf-8")
        if name in JOINT_NAMES:
            indices_by_name[name] = index
    missing = set(JOINT_NAMES) - set(indices_by_name)
    if missing:
        raise RuntimeError(f"Articulations manquantes : {sorted(missing)}")
    return [indices_by_name[name] for name in JOINT_NAMES]


def stable_pd_parameters(robot, indices):
    controller = {
        "indices": indices,
        "target_positions": [],
        "target_velocities": [],
        "forces": [],
        "position_gains": [],
        "velocity_gains": [],
    }
    for index in indices:
        joint_type = p.getJointInfo(robot, index)[2]
        if joint_type == p.JOINT_SPHERICAL:
            controller["target_positions"].append([0, 0, 0, 1])
            controller["target_velocities"].append([0, 0, 0])
            controller["forces"].append([200, 200, 200])
        elif joint_type == p.JOINT_REVOLUTE:
            controller["target_positions"].append([0])
            controller["target_velocities"].append([0])
            controller["forces"].append([200])
        else:
            raise RuntimeError(f"Type d’articulation non pris en charge : {joint_type}")
        controller["position_gains"].append(100)
        controller["velocity_gains"].append(10)
    return controller


def create_scene(gui=False):
    p.connect(p.GUI if gui else p.DIRECT)
    p.setAdditionalSearchPath(pybullet_data.getDataPath())
    z_to_y = p.getQuaternionFromEuler([-math.pi / 2, 0, 0])
    plane = p.loadURDF(
        "plane_implicit.urdf",
        [0, 0, 0],
        z_to_y,
        useMaximalCoordinates=True,
    )
    p.changeDynamics(plane, -1, lateralFriction=0.9)
    p.setGravity(0, -9.8, 0)
    p.setPhysicsEngineParameter(numSolverIterations=10, numSubSteps=2)
    p.setTimeStep(TIME_STEP)

    flags = (
        p.URDF_MAINTAIN_LINK_ORDER
        | p.URDF_USE_SELF_COLLISION
        | p.URDF_USE_SELF_COLLISION_EXCLUDE_ALL_PARENTS
    )
    robot = p.loadURDF(
        "humanoid/humanoid.urdf",
        [0, 0.889540259, 0],
        globalScaling=MODEL_SCALE,
        useFixedBase=False,
        flags=flags,
    )

    if gui:
        p.configureDebugVisualizer(p.COV_ENABLE_Y_AXIS_UP, 1)
        p.resetDebugVisualizerCamera(
            cameraDistance=4,
            cameraYaw=45,
            cameraPitch=-20,
            cameraTargetPosition=[0, 0.9, 0],
        )

    indices = controlled_joints(robot)
    return robot, stable_pd_parameters(robot, indices)


def step_simulation(robot, controller):
    p.setJointMotorControlMultiDofArray(
        robot,
        controller["indices"],
        p.STABLE_PD_CONTROL,
        targetPositions=controller["target_positions"],
        targetVelocities=controller["target_velocities"],
        forces=controller["forces"],
        positionGains=controller["position_gains"],
        velocityGains=controller["velocity_gains"],
    )
    p.stepSimulation()


def run_simulation(gui, steps):
    robot, controller = create_scene(gui=gui)
    step = 0
    try:
        while p.isConnected() and (steps is None or step < steps):
            for _ in range(10 if gui else 1):
                if steps is not None and step >= steps:
                    break
                step_simulation(robot, controller)
                step += 1
            if gui:
                time.sleep(1 / 60)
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
        steps = 6000
    if steps is not None and steps <= 0:
        parser.error("--steps doit être supérieur à zéro")

    run_simulation(gui=not args.headless, steps=steps)


if __name__ == "__main__":
    main()
