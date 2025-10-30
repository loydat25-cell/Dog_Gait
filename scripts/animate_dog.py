#for blender script

import bpy
import json
import math
import os
import numpy as np

# ---------------------------------------------------
# CONFIGURATION
# ---------------------------------------------------
json_path = os.path.join(bpy.path.abspath("//"), "outputs", "fourier_coeffs.json")
fps = 30                   # frames per second
cycle_duration = 2.0       # seconds per gait cycle
num_frames = int(fps * cycle_duration)

# Map JSON joint names to Blender bone names
bone_map = {
    "shoulder": ["front_thigh.L","front_thigh.R"],
    "elbow": ["front_shin.L", "front_shin.R"],
    "wrist": ["front_foot.L", "front_foot.R"],
    "hip": ["thigh.L", "thigh.R"],
    "knee": ["shin.L", "shin.R"],
    "hock": ["foot.L", "foot.R"]
}

# Phase offsets per bone for walk gait
phase_offsets_dict = {
    "walk": {
        "front_thigh.L": 0.00, "front_thigh.R": 0.50,
        "front_shin.L":    0.00, "front_shin.R":    0.50,
        "front_foot.L":    0.00, "front_foot.R":    0.50,
        "thigh.L":      0.75, "thigh.R":      0.25,
        "shin.L":     0.75, "shin.R":     0.25,
        "foot.L":     0.75, "foot.R":     0.25,
    },
    "trot": {
        "front_thigh.L": 0.00, "front_thigh.R": 0.50,
        "front_shin.L":    0.00, "front_shin.R":    0.50,
        "front_foot.L":    0.00, "front_foot.R":    0.50,
        "thigh.L":      0.5, "thigh.R":      0.00,
        "shin.L":     0.5, "shin.R":     0.00,
        "foot.L":     0.5, "foot.R":     0.00,
    },
    "gallop": {
        "front_thigh.L": 0.00, "front_thigh.R": 0.1,
        "front_shin.L":    0.00, "front_shin.R":    0.1,
        "front_foot.L":    0.00, "front_foot.R":    0.1,
        "thigh.L":      0., "thigh.R":      0.50,
        "shin.L":     0.6, "shin.R":     0.50,
        "foot.L":     0.6, "foot.R":     0.50,
    }
}
    

# Choose which gait to animate - replace "walk" change to trot, gallop as needed
gait = "walk"

# ---------------------------------------------------
# HELPER FUNCTION: Evaluate Fourier series
# ---------------------------------------------------
def fourier_series(t, coeffs):
    """Evaluate Fourier series θ(t) = a0 + Σ [a_n cos(2πnt) + b_n sin(2πnt)]"""
    result = coeffs[0]
    N = (len(coeffs) - 1) // 2
    for n in range(1, N + 1):
        result += coeffs[2 * n - 1] * math.cos(2 * math.pi * n * t)
        result += coeffs[2 * n] * math.sin(2 * math.pi * n * t)
    return result

# ---------------------------------------------------
# LOAD COEFFICIENTS
# ---------------------------------------------------
json_path = r"C:\Users\loyda\OneDrive\Documents\DogGait_RL\outputs\fourier_coeffs.json"
with open(json_path, "r") as f:
    coeffs_data = json.load(f)



# ---------------------------------------------------
# GET ARMATURE
# ---------------------------------------------------
armature = bpy.context.object
if armature is None or armature.type != 'ARMATURE':
    raise Exception("❌ Please select your Armature before running this script!")

bpy.context.view_layer.objects.active = armature
bpy.ops.object.mode_set(mode='POSE')

# ---------------------------------------------------
# CACHE REST POSES
# ---------------------------------------------------
rest_rotations = {}
for bone_name in armature.pose.bones.keys():
    rest_rotations[bone_name] = armature.pose.bones[bone_name].rotation_euler.copy()

# ---------------------------------------------------
# ANIMATION LOOP
# ---------------------------------------------------
num_frames = 100  # frames per gait cycle
for frame in range(num_frames):
    t = frame / num_frames  # normalized gait cycle 0..1

    for joint, bones in bone_map.items():
        for bone_name in bones:
            bone = armature.pose.bones.get(bone_name)
            if not bone:
                continue

            coeffs = coeffs_data.get(joint, {}).get(gait)
            if coeffs is None:
                continue
            coeffs = np.array(coeffs).ravel()  # flatten to 1D

            # Apply phase offset
            offset = phase_offsets_dict[gait].get(bone_name, 0.0)
            t_leg = (t + offset) % 1.0  # wrap around 0..1

            # Compute angle
            angle_deg = fourier_series(t_leg, coeffs)
            a0 = coeffs[0]               # remove mean offset
            angle_deg -= a0
            angle_rad = math.radians(angle_deg)

            # Apply to bone (preserve rest pose for other axes)
            bone.rotation_mode = 'XYZ'
            rest = rest_rotations[bone_name]
            bone.rotation_euler[0] = rest[0] + angle_rad
            bone.rotation_euler[1] = rest[1]
            bone.rotation_euler[2] = rest[2]
            bone.keyframe_insert(data_path="rotation_euler", frame=frame)

print(f"✅ Animation complete! Gait '{gait}' applied. Press SPACE to play.")
