import os
import json
import numpy as np
import pandas as pd
from math import pi
from scipy.interpolate import CubicSpline, interp1d
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.optimize import curve_fit
from fit_theta import build_theta_funcs_from_csv



def fourier_series(t, *a):
    # t: normalized gait cycle
    result = np.zeros_like(t)
    N = (len(a)-1) // 2
    result += a[0]
    for n in range(1, N+1):
        result += a[2*n-1]*np.cos(2*np.pi*n*t)+a[2*n]*np.sin(2*np.pi*n*t)
    return result

def fit_fourier(x, y, N=6):
    p0 = np.zeros(2*N + 1)
    coeffs, _ = curve_fit(fourier_series, x, y, p0=p0)
    return coeffs

# ---------------- Plot and save curves ----------------
def plot_and_save(x, y_original, y_fit, joint, gait, save_folder="outputs"):
    os.makedirs(save_folder, exist_ok=True)
    plt.figure(figsize=(6,4))
    plt.plot(x, y_original, label="Original", alpha=0.6)
    plt.plot(x, y_fit, label="Fourier fit", linestyle='--')
    plt.xlabel("Normalized gait cycle")
    plt.ylabel("Angle (deg)")
    plt.title(f"{joint} - {gait}")
    plt.legend()
    plt.tight_layout()
    plt.savefig(os.path.join(save_folder, f"{joint}_{gait}_plot.png"))
    plt.close()

# ---------------- Fit and save all ----------------
def fit_and_save_all(theta_funcs, joints, gaits, N=6, sample_M=400, save_folder="outputs"):
    fourier_coeffs = {}
    t_sample = np.linspace(0, 1, sample_M)
    
    for joint in joints:
        fourier_coeffs[joint] = {}
        for gait in gaits:
            # Original angles
            y_sample = theta_funcs[joint][gait](t_sample)
            
            # Fit Fourier
            coeffs = fit_fourier(t_sample, y_sample, N=N)
            fourier_coeffs[joint][gait] = coeffs.tolist()  # convert to list for JSON
            
            # Evaluate fitted Fourier series
            y_fit = fourier_series(t_sample, *coeffs)
            
            # Plot and save
            plot_and_save(t_sample, y_sample, y_fit, joint, gait, save_folder)
    
    # Save all coefficients
    os.makedirs(save_folder, exist_ok=True)
    json_path = os.path.join(save_folder, "fourier_coeffs.json")
    with open(json_path, "w") as f:
        json.dump(fourier_coeffs, f, indent=2)
    
    print(f"Fourier fitting complete! Coefficients and plots saved in '{save_folder}'")
    return fourier_coeffs

# ---------------- Main script ----------------
if __name__ == "__main__":
    joints = ["shoulder", "elbow", "wrist", "hip", "knee", "hock"]            # update with your joint names
    gaits = ["walk", "trot", "gallop"]          # update with your gait names
    data_folder = "data"                         # folder containing CSVs
    
    # Build theta_funcs from CSVs
    theta_funcs = build_theta_funcs_from_csv(data_folder, joints, gaits)
    
    # Fit Fourier series, save plots and JSON
    fit_and_save_all(theta_funcs, joints, gaits, N=6, sample_M=400, save_folder="outputs")
