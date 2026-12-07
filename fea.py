"""Linear-elastic FEA of collar half A at the jam (gmsh tet mesh + scikit-fem, quadratic elements).
Run: .venv/bin/python thengu/fea.py   ->  prints results, writes images/09_fea_stress.png

Boundary conditions (conservative stand-ins for the real contacts):
  * dovetail socket faces: fixed (half B holds A there),
  * bite edge (bore, bottom 1 mm, within 35 deg of the load side): no radial or vertical motion,
  * 20 N downward on the top face around the hook slot.
"""
import pathlib

import gmsh
import numpy as np
import vtk
from skfem import Basis, BilinearForm, ElementTetP2, ElementVector, FacetBasis, LinearForm, MeshTet, asm, condense, solve
from skfem.helpers import ddot, sym_grad, trace
from vtk.util.numpy_support import numpy_to_vtk

import model as m

HERE = pathlib.Path(__file__).parent
E, NU = 3000.0, 0.35            # printed PLA, N/mm^2 (MPa), conservative modulus
LOAD = 20.0                     # N (2 kg on the 1:6 model)
PLA_STRENGTH = 35.0             # MPa, printed PLA along the layers, conservative
LAM, MU = E * NU / ((1 + NU) * (1 - 2 * NU)), E / (2 * (1 + NU))


def mesh_collar(size):
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    gmsh.model.occ.importShapes(str(HERE / "out" / "collar_A.step"))
    gmsh.model.occ.synchronize()
    gmsh.option.setNumber("Mesh.MeshSizeMax", size)
    gmsh.option.setNumber("Mesh.MeshSizeMin", size / 3)
    gmsh.model.mesh.generate(3)
    tags, coords, _ = gmsh.model.mesh.getNodes()
    _, elem_nodes = gmsh.model.mesh.getElementsByType(4)
    gmsh.finalize()
    index = {t: i for i, t in enumerate(tags)}
    p = coords.reshape(-1, 3).T
    t = np.vectorize(index.get)(elem_nodes.reshape(-1, 4)).T
    used = np.unique(t)                                   # drop nodes that only belong to surfaces
    remap = -np.ones(p.shape[1], dtype=int)
    remap[used] = np.arange(used.size)
    return MeshTet(p[:, used], remap[t])


@BilinearForm
def stiffness(u, v, w):
    eps_u, eps_v = sym_grad(u), sym_grad(v)
    return 2 * MU * ddot(eps_u, eps_v) + LAM * trace(eps_u) * trace(eps_v)


def in_socket(x):
    near = np.minimum(abs(x[1] - m.SEAM_YC), abs(x[1] + m.SEAM_YC)) <= m.DT_HEAD / 2 + m.DT_CLR + 0.05
    return near & (x[0] <= m.DT_DEPTH + m.DT_CLR + 0.05) & (x[0] >= -0.1) & (x[2] <= m.H - m.DT_STOP + 0.05)


def bite(x):
    r = np.hypot(x[0], x[1])
    return (abs(r - m.BORE_R) < 0.1) & (x[2] < 1.0) & (np.degrees(np.abs(np.arctan2(x[1], x[0]))) < 35)


def load_face(x):
    return (abs(x[2] - m.H) < 1e-3) & (np.hypot(x[0] - m.REACH, x[1]) < 8.5)


def solve_case(size):
    mesh = mesh_collar(size)
    basis = Basis(mesh, ElementVector(ElementTetP2()))
    K = asm(stiffness, basis)
    fixed = basis.get_dofs(in_socket).all()
    b = basis.get_dofs(bite)
    fixed = np.union1d(fixed, np.union1d(b.nodal["u^1"], b.nodal["u^3"]))
    facets = mesh.facets_satisfying(load_face)
    fb = FacetBasis(mesh, basis.elem, facets=facets)
    area = asm(LinearForm(lambda v, w: v), FacetBasis(mesh, ElementTetP2(), facets=facets)).sum()
    f = asm(LinearForm(lambda v, w: -LOAD / area * v[2]), fb)
    u = solve(*condense(K, f, D=fixed))

    grad = basis.interpolate(u).grad                       # (3, 3, elements, quadrature points)
    eps = 0.5 * (grad + grad.transpose(1, 0, 2, 3))
    tr = eps[0, 0] + eps[1, 1] + eps[2, 2]
    s = 2 * MU * eps + LAM * tr * np.eye(3)[:, :, None, None]
    vm = np.sqrt(0.5 * ((s[0, 0] - s[1, 1]) ** 2 + (s[1, 1] - s[2, 2]) ** 2 + (s[2, 2] - s[0, 0]) ** 2)
                 + 3 * (s[0, 1] ** 2 + s[1, 2] ** 2 + s[0, 2] ** 2)).max(axis=1)

    nodes = mesh.p
    touching = np.isin(mesh.t, np.where(in_socket(nodes) | bite(nodes))[0]).any(axis=0)
    disp = u[basis.nodal_dofs].T                           # vertex displacements (n_vertices, 3)
    tip = np.linalg.norm(disp[load_face(nodes)], axis=1).max()
    return mesh, vm, touching, tip


def picture(mesh, vm, path):
    grid = vtk.vtkUnstructuredGrid()
    pts = vtk.vtkPoints()
    pts.SetData(numpy_to_vtk(np.ascontiguousarray(mesh.p.T), deep=True))
    grid.SetPoints(pts)
    for tet in mesh.t.T:
        grid.InsertNextCell(vtk.VTK_TETRA, 4, [int(i) for i in tet])
    arr = numpy_to_vtk(np.clip(vm, 0, None), deep=True)
    arr.SetName("von Mises (MPa)")
    grid.GetCellData().SetScalars(arr)
    surf = vtk.vtkDataSetSurfaceFilter()
    surf.SetInputData(grid)
    lut = vtk.vtkLookupTable()
    lut.SetHueRange(0.66, 0.0)
    lut.Build()
    mapper = vtk.vtkDataSetMapper()
    mapper.SetInputConnection(surf.GetOutputPort())
    mapper.SetLookupTable(lut)
    mapper.SetScalarRange(0, float(np.percentile(vm, 99.5)))
    actor = vtk.vtkActor()
    actor.SetMapper(mapper)
    bar = vtk.vtkScalarBarActor()
    bar.SetLookupTable(lut)
    bar.SetTitle("von Mises, MPa")
    bar.SetNumberOfLabels(5)
    for prop in (bar.GetTitleTextProperty(), bar.GetLabelTextProperty()):
        prop.SetColor(0.1, 0.1, 0.1)
    title = vtk.vtkTextActor()
    title.SetInput(f"Collar half A, {LOAD:.0f} N on the hook slot (linear elastic, PLA E = {E / 1000:.1f} GPa)")
    title.GetTextProperty().SetFontSize(22)
    title.GetTextProperty().SetColor(0.1, 0.1, 0.1)
    title.SetPosition(20, 760)
    ren = vtk.vtkRenderer()
    ren.SetBackground(1, 1, 1)
    ren.AddActor(actor)
    ren.AddActor2D(bar)
    ren.AddActor2D(title)
    cam = ren.GetActiveCamera()
    cam.SetPosition(170, -210, 170)
    cam.SetFocalPoint(28, 0, 6)
    cam.SetViewUp(0, 0, 1)
    ren.ResetCameraClippingRange()
    win = vtk.vtkRenderWindow()
    win.SetOffScreenRendering(1)
    win.SetSize(1400, 800)
    win.AddRenderer(ren)
    win.Render()
    grab = vtk.vtkWindowToImageFilter()
    grab.SetInput(win)
    writer = vtk.vtkPNGWriter()
    writer.SetFileName(str(path))
    writer.SetInputConnection(grab.GetOutputPort())
    writer.Write()


if __name__ == "__main__":
    results = []
    for size in (2.0, 1.3):
        mesh, vm, touching, tip = solve_case(size)
        away = vm[~touching]
        results.append((size, away.max()))
        print(f"mesh {size} mm: {mesh.t.shape[1]} tets | peak vM away from supports {away.max():.2f} MPa | "
              f"99.5th pct {np.percentile(vm, 99.5):.2f} MPa | hook-slot deflection {tip * 1000:.0f} um")
    peak = results[-1][1]
    change = abs(results[-1][1] - results[0][1]) / peak * 100
    assert peak < PLA_STRENGTH, "collar would yield at the design load"
    print(f"mesh change {change:.1f} % | safety factor vs {PLA_STRENGTH:.0f} MPa: {PLA_STRENGTH / peak:.1f} | "
          f"estimated yield load ~{LOAD * PLA_STRENGTH / peak:.0f} N")
    picture(mesh, vm, HERE / "images" / "09_fea_stress.png")
    print("wrote 09_fea_stress.png")
