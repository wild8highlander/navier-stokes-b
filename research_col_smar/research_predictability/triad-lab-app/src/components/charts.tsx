/**
 * Display primitives of generation 3: thin re-exports so the panels keep
 * one import point while the implementations live in plot2.tsx (plots of
 * the second generation) and fieldhd.tsx (the HD field).
 */

export { Plot, Histogram } from "@/components/plot2.tsx";
export { FieldCanvas } from "@/components/fieldhd.tsx";
export type { Series, Marker, HLine } from "@/components/plot2.tsx";
export type { Vortex2D } from "@/components/fieldhd.tsx";
