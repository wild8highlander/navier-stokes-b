# 3D Viewer (three.js)

`viewer.ts` — the three-dimensional laboratory. Two scenes share one
renderer: the volumetric view of the live DNS field (a 3D texture, raycast
and rotatable) and the particle scene advected through the measured velocity
field, with orthogonal slices alongside.

three.js is used imperatively, without a React renderer on top; the field
data streams in from the solver thread (`../workers/dns.worker.ts`) and the
scene is driven by the Lab view (`../views/Lab.tsx`).
