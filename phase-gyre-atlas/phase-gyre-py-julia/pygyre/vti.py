# pygyre.vti — VTK ImageData (.vti) export, hand-rolled, zero dependencies.
#
# Writes |ω| (and optionally ω_z) as Float32 point data with appended raw
# little-endian payloads. ParaView / VisIt / pyvista open these directly —
# the Julia pipeline shares the format, so both engines feed one viz stack.

from __future__ import annotations

import struct

import numpy as np


def write_vti(path, fields, spacing=None, origin=(0.0, 0.0, 0.0)):
    """fields: dict name -> (N,N,N) float array; written as point data."""
    names = list(fields.keys())
    arr0 = np.ascontiguousarray(fields[names[0]], dtype=np.float32)
    n = arr0.shape
    if spacing is None:
        spacing = (2.0 * np.pi / n[0],) * 3

    payload = bytearray()
    offsets = []
    for name in names:
        a = np.ascontiguousarray(fields[name], dtype=np.float32)
        offsets.append(len(payload))
        payload += a.tobytes(order="C")

    header = (
        '<?xml version="1.0"?>\n'
        '<VTKFile type="ImageData" version="0.1" byte_order="LittleEndian" header_type="UInt64">\n'
        f'  <ImageData WholeExtent="0 {n[0]-1} 0 {n[1]-1} 0 {n[2]-1}" '
        f'Origin="{origin[0]} {origin[1]} {origin[2]}" '
        f'Spacing="{spacing[0]:.10g} {spacing[1]:.10g} {spacing[2]:.10g}">\n'
        '    <Piece Extent="0 %d 0 %d 0 %d">\n' % (n[0] - 1, n[1] - 1, n[2] - 1)
        + '      <PointData Scalars="%s">\n' % names[0]
    )
    for name, off in zip(names, offsets):
        nbytes = arr0.size * 4
        header += (
            f'        <DataArray type="Float32" Name="{name}" NumberOfComponents="1" '
            f'format="appended" offset="{off}"/>\n'
        )
    header += "      </PointData>\n      <CellData>\n      </CellData>\n    </Piece>\n  </ImageData>\n"
    appended = "  <AppendedData encoding=\"raw\">\n   _" 
    footer = "\n  </AppendedData>\n</VTKFile>\n"

    with open(path, "wb") as fh:
        fh.write(header.encode("utf-8"))
        fh.write(appended.encode("utf-8"))
        for name, off in zip(names, offsets):
            a = np.ascontiguousarray(fields[name], dtype=np.float32)
            fh.write(struct.pack("<Q", a.size * 4))
            fh.write(a.tobytes(order="C"))
        fh.write(footer.encode("utf-8"))
    return path


def vorticity_fields(grid, u_hat):
    """|ω| and ω_z from a spectral velocity field (physical space)."""
    w_r = grid.ifftn3(grid.curl_hat(u_hat))
    w_mag = np.sqrt(np.sum(np.asarray(w_r, dtype=np.float64) ** 2, axis=0))
    return {"vorticity_magnitude": w_mag, "omega_z": np.asarray(w_r[2], dtype=np.float64)}
