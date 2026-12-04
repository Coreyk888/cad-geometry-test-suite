"""Generate the STEP and DXF previews from the distributed CAD files."""
from pathlib import Path

import cadquery as cq
import ezdxf
from ezdxf.addons.drawing import Frontend, RenderContext
from ezdxf.addons.drawing.config import BackgroundPolicy, ColorPolicy, Configuration
from ezdxf.addons.drawing.matplotlib import MatplotlibBackend
import matplotlib

matplotlib.use("Agg")
from matplotlib import pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

ROOT = Path(__file__).resolve().parents[1]
PREVIEWS = ROOT / "docs/previews"


def dxf_preview():
    doc = ezdxf.readfile(ROOT / "fixtures/dxf/slot_line_arc.dxf")
    fig, ax = plt.subplots(figsize=(7, 3.5), facecolor="#fff")
    settings = Configuration(background_policy=BackgroundPolicy.WHITE, color_policy=ColorPolicy.BLACK)
    Frontend(RenderContext(doc), MatplotlibBackend(ax), config=settings).draw_layout(doc.modelspace())
    ax.set_aspect("equal", adjustable="box")
    ax.set_xlim(-16, 66)
    ax.set_ylim(-18, 18)
    ax.set_title("DXF • Two lines and two R10 semicircles", loc="left", color="#17304a")
    fig.savefig(PREVIEWS / "dxf-slot.png", dpi=140, bbox_inches="tight", pad_inches=.2)
    plt.close(fig)


def step_preview():
    shape = cq.importers.importStep(str(ROOT / "fixtures/step/assembly_two_parts.step")).val()
    fig = plt.figure(figsize=(7, 4), facecolor="#fff")
    ax = fig.add_subplot(projection="3d", computed_zorder=False)
    for solid, color in zip(shape.Solids(), ("#5b95be", "#e0a56e"), strict=True):
        vertices, triangles = solid.tessellate(0.2)
        polygons = [[vertices[index].toTuple() for index in triangle] for triangle in triangles]
        ax.add_collection3d(Poly3DCollection(polygons, facecolors=color, shade=True))
    ax.set(xlim=(-2, 57), ylim=(-11, 25), zlim=(-2, 22), xlabel="X (mm)", ylabel="Y (mm)", zlabel="Z (mm)")
    ax.set_box_aspect((59, 36, 24))
    ax.view_init(elev=27, azim=-58)
    ax.set_title("STEP • Cube and translated pin", loc="left", color="#17304a")
    fig.savefig(PREVIEWS / "step-assembly.png", dpi=140, bbox_inches="tight", pad_inches=.2)
    plt.close(fig)


if __name__ == "__main__":
    PREVIEWS.mkdir(parents=True, exist_ok=True)
    dxf_preview()
    step_preview()
