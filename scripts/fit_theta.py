import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from scipy.interpolate import CubicSpline
import os


data_folder = "data"

joints = ["shoulder", "elbow", "wrist", "hip", "knee", "hock"]
gaits = ["walk", "trot", "gallop"]

#csv_files = {
#   "Walk": "shoulder_walk.csv",
#    "Trot": "shoulder_trot.csv",
#    "Gallop": "shoulder_gallop.csv"
#}

#~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
colors = {'walk':'red', "trot": "blue", "gallop":"green"}
linestyles = {"walk":"-", "trot":"--", "gallop":":"}
markers = {'walk': 'o', 'trot': 's', 'gallop': '^'}
offset_step = 10 #vertical offsets between gait curves

def load_and_clean(csv_path):
    data = pd.read_csv(csv_path, header=None) #loads the .csv file
    x = data.iloc[:,0].values.astype(float)
    y = data.iloc[:,1].values.astype(float)

    x = (x- x.min()) / (x.max() - x.min())

    xy = pd.DataFrame({'x': x, 'y': y}).drop_duplicates(subset='x', keep='first').sort_values('x')
    x = xy['x'].values
    y = xy['y'].values

    if x[-1]<1.0:
        x_periodic = np.append(x, 1.0)
        y_periodic = np.append(y, y[0])
    else:
        y[-1] = y[0]

    return x, y

def build_theta_funcs_from_csv(data_folder, joints, gaits):
    theta_funcs = {}
    for joint in joints:
        theta_funcs[joint] = {}
        for gait in gaits:
            csv_path = os.path.join(data_folder, f"{joint}_{gait}.csv")
            x, y = load_and_clean(csv_path)
            theta_funcs[joint][gait] = CubicSpline(x, y, bc_type='periodic')
    return theta_funcs


#~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~


theta_funcs = {}


for j_idx, joint in enumerate(joints):
    plt.figure(figsize=(12, 6))
    theta_funcs[joint] = {}

    for g_idx, gait in enumerate(gaits):
        filename = f"{joint}_{gait}.csv"
        path = os.path.join(data_folder, filename)

        if not os.path.exists(path):
            print(f"Missing file: {path}")
            continue
        
        x, y = load_and_clean(path)
        theta_func = CubicSpline(x, y, bc_type='periodic')
        theta_funcs[joint][gait] = theta_func

        t_smooth = np.linspace (0, 1, 500)
        offset = g_idx * offset_step


        plt.scatter(x, y + offset, color=colors[gait], marker=markers[gait],
                    s=20, label=f"{gait.capitalize()} Data")
        plt.plot(t_smooth, theta_func(t_smooth) + offset, color=colors[gait],
                 linestyle=linestyles[gait], linewidth=2,
                 label=f"{gait.capitalize()} Fit")
    plt.title(f"{joint.capitalize()} Joint")
    plt.xlabel("Normalized Gait Cycle")
    plt.ylabel("Joint Angle (degrees) + Offset")
    plt.legend()
    plt.tight_layout
    plt.show()


#for gait, filename in csv_files.items():
#    data = pd.read_csv(os.path.join(data_folder, filename), header=None)
#    print(f"{gait} Y min/max: {data.iloc[:,1].min()})/{data.iloc[:,1].max()}")  
    




t_test = 0.5
for joint in theta_funcs:
    for gait in theta_funcs[joint]:
        val = float(theta_funcs[joint][gait](t_test))
        print(f"{joint} {gait} θ({t_test}) = {val:.3f} ")