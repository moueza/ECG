import matplotlib
matplotlib.use('TkAgg')

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.gridspec import GridSpec
from matplotlib.collections import LineCollection
import matplotlib.animation as animation
from matplotlib.widgets import Button

def generate_loop(n_points, max_amp, azimuth_deg, elevation_deg, tilt_deg=0):
    t = np.linspace(0, np.pi, n_points)
    r = max_amp * np.sin(t)
    s = 0.25 * max_amp * np.sin(2 * t)
    x_loc = r
    y_loc = s * np.cos(np.radians(tilt_deg))
    z_loc = s * np.sin(np.radians(tilt_deg))
    
    az = np.radians(azimuth_deg)
    el = np.radians(elevation_deg)
    
    R_y = np.array([
        [ np.cos(az), 0, np.sin(az)],
        [          0, 1,          0],
        [-np.sin(az), 0, np.cos(az)]
    ])
    R_z = np.array([
        [np.cos(el), -np.sin(el), 0],
        [np.sin(el),  np.cos(el), 0],
        [         0,           0, 1]
    ])
    R = R_z @ R_y
    coords_local = np.vstack([x_loc, y_loc, z_loc])
    coords_world = R @ coords_local
    return coords_world[0], coords_world[1], coords_world[2]

# Fonction robuste pour tracer une ligne 3D avec dégradé de couleur temporel
def plot_colored_path_3d(ax, x, y, z, cmap_name='Blues', lw=2, label=None):
    n = len(x)
    for i in range(n - 1):
        alpha = (i + 1) / n  # Du transparent (début) au opaque (fin)
        color = plt.get_cmap(cmap_name)(alpha)
        ax.plot(x[i:i+2], y[i:i+2], z[i:i+2], color=color, lw=lw)
    ax.plot([], [], [], color=plt.get_cmap(cmap_name)(1.0), lw=lw, label=label)

# Génération des boucles VCG
x_p, y_p, z_p = generate_loop(100, 0.15, 20, 50, 10)

x_qrs, y_qrs, z_qrs = generate_loop(300, 1.6, 35, 60, -15)
q_len = 30
x_qrs[:q_len] -= np.linspace(0, 0.2, q_len)
y_qrs[:q_len] -= np.linspace(0, 0.25, q_len)
z_qrs[:q_len] -= np.linspace(0, 0.15, q_len)

x_t, y_t, z_t = generate_loop(150, 0.4, 30, 45, -5)

# Concaténation de tout le cycle cardiaque pour l'animation continue (P -> QRS -> T)
x_full = np.concatenate([x_p, x_qrs, x_t])
y_full = np.concatenate([y_p, y_qrs, y_t])
z_full = np.concatenate([z_p, z_qrs, z_t])

# Tracé global (on laisse de la place en bas pour le bouton avec rect=[0, 0.1, 1, 0.9])
fig = plt.figure(figsize=(16, 12))
fig.suptitle('Vectorcardiogramme (VCG) 3D - Animation du Cycle Cardiaque', fontsize=14, fontweight='bold')

gs = GridSpec(2, 2, figure=fig, bottom=0.15)

# Subplot 1 : Repère 3D Spatial
ax_3d = fig.add_subplot(gs[:, 0], projection='3d')

plot_colored_path_3d(ax_3d, x_p, y_p, z_p, cmap_name='Reds', lw=2, label='Boucle P')
plot_colored_path_3d(ax_3d, x_qrs, y_qrs, z_qrs, cmap_name='Blues', lw=3, label='Boucle QRS')
plot_colored_path_3d(ax_3d, x_t, y_t, z_t, cmap_name='Greens', lw=2, label='Boucle T')

# Marqueurs de début et fin du QRS
ax_3d.scatter([x_qrs[0]], [y_qrs[0]], [z_qrs[0]], color='cyan', s=60, zorder=6, label='Début QRS')
ax_3d.scatter([x_qrs[-1]], [y_qrs[-1]], [z_qrs[-1]], color='navy', s=60, zorder=6, label='Fin QRS')
ax_3d.scatter([0], [0], [0], color='black', s=40, zorder=5, label='Point Isoélectrique (0,0)')

# Éléments animés en 3D (vecteur instantané + point rouge)
marker_3d, = ax_3d.plot([], [], [], 'ro', markersize=8, zorder=7, label='Vecteur instantané')
line_vector, = ax_3d.plot([], [], [], 'r-', lw=2, zorder=6)

ax_3d.set_xlabel(r'Axe X : Droite (-) $\leftrightarrow$ Gauche (+)' + '\n[mV]', labelpad=10)
ax_3d.set_ylabel(r'Axe Y : Haut (-) $\leftrightarrow$ Bas (+)' + '\n[mV]', labelpad=10)
ax_3d.set_zlabel(r'Axe Z : Avant (-) $\leftrightarrow$ Arrière (+)' + '\n[mV]', labelpad=10)

ax_3d.set_xlim([-1.0, 1.8])
ax_3d.set_ylim([-0.5, 1.8])
ax_3d.set_zlim([-0.8, 1.2])

ax_3d.invert_yaxis()
ax_3d.view_init(elev=20, azim=-60)
ax_3d.legend(loc='upper right', fontsize=9)
ax_3d.set_title(r'Trajectoire 3D (Animation en direct)', fontweight='bold')

# Fonction utilitaire 2D
def plot_colored_path_2d(ax, x, y, cmap_name='Blues', lw=2):
    n = len(x)
    points = np.array([x, y]).T.reshape(-1, 1, 2)
    segments = np.concatenate([points[:-1], points[1:]], axis=1)
    lc = LineCollection(segments, cmap=cmap_name, linewidths=lw)
    lc.set_array(np.linspace(0, 1, n))
    ax.add_collection(lc)

# Plan Frontal (X vs Y)
ax_front = fig.add_subplot(gs[0, 1])
plot_colored_path_2d(ax_front, x_p, y_p, cmap_name='Reds', lw=2)
plot_colored_path_2d(ax_front, x_qrs, y_qrs, cmap_name='Blues', lw=2.5)
plot_colored_path_2d(ax_front, x_t, y_t, cmap_name='Greens', lw=2)
marker_front, = ax_front.plot([], [], 'ro', markersize=6, zorder=6)
ax_front.axhline(0, color='gray', linestyle=':', lw=0.8)
ax_front.axvline(0, color='gray', linestyle=':', lw=0.8)
ax_front.set_title('Plan Frontal (X-Y) : Animation', fontweight='bold')
ax_front.set_xlabel('X : Gauche (+)')
ax_front.set_ylabel('Y : Bas (+)')
ax_front.invert_yaxis()
ax_front.grid(True, linestyle='--', alpha=0.5)

# Plan Horizontal (X vs Z)
ax_horiz = fig.add_subplot(gs[1, 1])
plot_colored_path_2d(ax_horiz, x_p, z_p, cmap_name='Reds', lw=2)
plot_colored_path_2d(ax_horiz, x_qrs, z_qrs, cmap_name='Blues', lw=2.5)
plot_colored_path_2d(ax_horiz, x_t, z_t, cmap_name='Greens', lw=2)
marker_horiz, = ax_horiz.plot([], [], 'ro', markersize=6, zorder=6)
ax_horiz.axhline(0, color='gray', linestyle=':', lw=0.8)
ax_horiz.axvline(0, color='gray', linestyle=':', lw=0.8)
ax_horiz.set_title('Plan Horizontal (X-Z) : Animation', fontweight='bold')
ax_horiz.set_xlabel('X : Gauche (+)')
ax_horiz.set_ylabel('Z : Arrière (+)')
ax_horiz.grid(True, linestyle='--', alpha=0.5)

# -----------------------------------------------------------------------------
# Gestion de l'animation et du bouton Play / Pause
# -----------------------------------------------------------------------------
anim_running = True

def update(frame):
    if anim_running:
        f = frame % len(x_full)
        # Mise à jour du point et du vecteur 3D
        marker_3d.set_data_3d([x_full[f]], [y_full[f]], [z_full[f]])
        line_vector.set_data_3d([0, x_full[f]], [0, y_full[f]], [0, z_full[f]])
        
        # Mise à jour des points sur les plans 2D
        marker_front.set_data([x_full[f]], [y_full[f]])
        marker_horiz.set_data([x_full[f]], [z_full[f]])
    
    return marker_3d, line_vector, marker_front, marker_horiz

ani = animation.FuncAnimation(fig, update, frames=len(x_full), interval=25, blit=False)

# Création du bouton de contrôle au bas de la fenêtre
ax_btn = fig.add_axes([0.4, 0.03, 0.2, 0.05])
btn_toggle = Button(ax_btn, 'Pause / Lecture', color='lightgoldenrodyellow', hovercolor='0.9')

def toggle_anim(event):
    global anim_running
    anim_running = not anim_running
    btn_toggle.label.set_text('Lecture' if not anim_running else 'Pause')

btn_toggle.on_clicked(toggle_anim)

plt.show()
