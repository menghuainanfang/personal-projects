from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import meshio
import numpy as np

base = Path(__file__).resolve().parent / 'example'
source = meshio.read(base / 'hole.mesh')


def write_directional_metric():
    # Target lengths along the two axes give M = diag(h_x^-2, h_y^-2).
    h_x = 0.18
    h_y = 0.64
    values = np.tile([h_x**-2, 0, h_y**-2], (len(source.points), 1))
    with (base / 'metric' / 'axis-aligned.sol').open('w', encoding='ascii') as file:
        file.write(f'MeshVersionFormatted 2\n\nDimension 2\n\nSolAtVertices\n{len(values)}\n1 3\n')
        np.savetxt(file, values, fmt='%.10g')
        file.write('\nEnd\n')


def plot_meshes():
    runs = [('Input', source), ('Isotropic', meshio.read(base / 'isotropic.mesh')),
            ('Anisotropic', meshio.read(base / 'anisotropic.mesh'))]
    fig, axes = plt.subplots(1, len(runs), figsize=(13.4, 5), layout='constrained')
    for ax, (name, mesh) in zip(axes, runs):
        x, y = mesh.points[:, :2].T
        triangles = mesh.get_cells_type('triangle')
        ax.triplot(x, y, triangles, lw=.38, color='#226b72', alpha=.82)
        ax.set(aspect='equal', xlim=(-5.35, 10.35), ylim=(-5.35, 10.35))
        ax.set_title(f'{name} | {len(x):,} vertices, {len(triangles):,} triangles', fontsize=11)
        ax.axis('off')
        print(f'{name}: {len(x)} vertices, {len(triangles)} triangles')
    fig.savefig(base / 'comparison.png', dpi=155, facecolor='#f6f4ed')


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('--prepare-metric', action='store_true')
    args = parser.parse_args()
    if args.prepare_metric:
        write_directional_metric()
    else:
        plot_meshes()
