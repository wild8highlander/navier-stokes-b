/**
 * Export pipeline (advisor point 15): any plot leaves the console in its own
 * style — SVG (fonts embedded), PNG at ×4, or a one-page PDF built by the
 * in-house minimal writer (no dependency, DCTDecode image XObject).
 *
 * The plots draw with explicit hex colors resolved from design/tokens.json
 * (never Tailwind classes), so a serialized SVG is pixel-faithful; the three
 * self-hosted fonts are inlined as data-URI @font-face so the file renders
 * identically outside the console.
 */

import { paletteOf, type ThemeName } from "@/lib/palette.ts";

export type ExportFormat = "svg" | "png" | "pdf";

/* ------------------------------------------------------------------ */
/* Font embedding                                                      */
/* ------------------------------------------------------------------ */

const FONT_FILES = [
  "/fonts/fraunces-var-latin.woff2",
  "/fonts/sourcesans3-var-latin.woff2",
  "/fonts/plexmono-400-latin.woff2",
  "/fonts/plexmono-500-latin.woff2",
  "/fonts/plexmono-600-latin.woff2",
];
const FAMILIES = ["Fraunces", "Source Sans 3", "IBM Plex Mono"];

let fontCssCache: string | null = null;

async function toDataUri(url: string): Promise<string> {
  const res = await fetch(url);
  const buf = new Uint8Array(await res.arrayBuffer());
  let bin = "";
  const chunk = 0x8000;
  for (let i = 0; i < buf.length; i += chunk) {
    bin += String.fromCharCode(...buf.subarray(i, i + chunk));
  }
  return `data:font/woff2;base64,${btoa(bin)}`;
}

/** @font-face block with the self-hosted fonts as data URIs (cached). */
export async function embeddedFontCss(): Promise<string> {
  if (fontCssCache) return fontCssCache;
  const parts: string[] = [];
  let familyIdx = -1;
  for (const file of FONT_FILES) {
    if (file.includes("fraunces")) familyIdx = 0;
    else if (file.includes("sourcesans")) familyIdx = 1;
    else familyIdx = 2;
    try {
      const uri = await toDataUri(file);
      const weight = file.includes("plexmono") ? file.match(/plexmono-(\d+)/)?.[1] ?? "400" : "300 900";
      parts.push(
        `@font-face{font-family:"${FAMILIES[familyIdx]}";font-style:normal;font-weight:${weight};src:url(${uri}) format("woff2");}`,
      );
    } catch {
      // a missing font file must not break the export; the fallback stack renders
    }
  }
  fontCssCache = parts.join("\n");
  return fontCssCache;
}

/* ------------------------------------------------------------------ */
/* SVG serialization                                                   */
/* ------------------------------------------------------------------ */

/**
 * Serialize the plot SVG standalone: namespaces, explicit size, the theme's
 * background fill, and the embedded fonts. Returns the complete SVG text.
 */
export async function svgToString(svg: SVGSVGElement, theme: ThemeName): Promise<string> {
  const clone = svg.cloneNode(true) as SVGSVGElement;
  clone.setAttribute("xmlns", "http://www.w3.org/2000/svg");
  clone.setAttribute("xmlns:xlink", "http://www.w3.org/1999/xlink");
  const vb = (svg.getAttribute("viewBox") ?? "0 0 0 0").split(/\s+/).map(Number);
  const w = Number(svg.getAttribute("width")) || vb[2] || 560;
  const h = Number(svg.getAttribute("height")) || vb[3] || 260;
  clone.setAttribute("width", String(w));
  clone.setAttribute("height", String(h));
  // a background so the standalone file matches the console surface
  const bg = document.createElementNS("http://www.w3.org/2000/svg", "rect");
  bg.setAttribute("x", "0");
  bg.setAttribute("y", "0");
  bg.setAttribute("width", String(w));
  bg.setAttribute("height", String(h));
  bg.setAttribute("fill", paletteOf(theme).surface);
  clone.insertBefore(bg, clone.firstChild);
  const style = document.createElementNS("http://www.w3.org/2000/svg", "style");
  style.textContent = await embeddedFontCss();
  clone.insertBefore(style, clone.firstChild);
  return new XMLSerializer().serializeToString(clone);
}

/* ------------------------------------------------------------------ */
/* Rasterization (PNG and the PDF's image payload)                     */
/* ------------------------------------------------------------------ */

async function rasterize(svgText: string, scale: number, type: "image/png" | "image/jpeg"): Promise<{ bytes: Uint8Array; width: number; height: number }> {
  const svgBlob = new Blob([svgText], { type: "image/svg+xml;charset=utf-8" });
  const url = URL.createObjectURL(svgBlob);
  try {
    const img = new Image();
    img.decoding = "async";
    await new Promise<void>((resolve, reject) => {
      img.onload = () => resolve();
      img.onerror = () => reject(new Error("svg rasterization failed"));
      img.src = url;
    });
    const w0 = img.naturalWidth || img.width;
    const h0 = img.naturalHeight || img.height;
    const canvas = document.createElement("canvas");
    canvas.width = Math.round(w0 * scale);
    canvas.height = Math.round(h0 * scale);
    const ctx = canvas.getContext("2d");
    if (!ctx) throw new Error("no 2d context");
    ctx.imageSmoothingEnabled = true;
    ctx.imageSmoothingQuality = "high";
    ctx.drawImage(img, 0, 0, canvas.width, canvas.height);
    const blob = await new Promise<Blob | null>((resolve) => canvas.toBlob(resolve, type, 0.92));
    if (!blob) throw new Error("canvas encode failed");
    return { bytes: new Uint8Array(await blob.arrayBuffer()), width: canvas.width, height: canvas.height };
  } finally {
    URL.revokeObjectURL(url);
  }
}

/* ------------------------------------------------------------------ */
/* The minimal PDF writer (one page, one JPEG XObject)                 */
/* ------------------------------------------------------------------ */

/** Wrap a JPEG payload into a valid single-page PDF (A4-independent size). */
export function jpegToPdf(jpeg: Uint8Array, widthPx: number, heightPx: number, scale = 4): Uint8Array {
  const pt = (px: number) => (px * 72) / (96 * scale); // px -> points at the export scale
  const wPt = pt(widthPx).toFixed(2);
  const hPt = pt(heightPx).toFixed(2);
  const enc = new TextEncoder();
  const chunks: Uint8Array[] = [];
  const offsets: number[] = [];
  let length = 0;
  const push = (s: string) => {
    const b = enc.encode(s);
    chunks.push(b);
    length += b.length;
  };
  const pushBytes = (b: Uint8Array) => {
    chunks.push(b);
    length += b.length;
  };
  const startObj = () => offsets.push(length);

  push("%PDF-1.4\n");
  // the recommended binary marker line, written as raw bytes (not UTF-8 text)
  pushBytes(new Uint8Array([0x25, 0xe2, 0xe3, 0xcf, 0xd3, 0x0a]));
  // 1: catalog, 2: pages, 3: page, 4: content stream, 5: image
  startObj();
  push("1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n");
  startObj();
  push("2 0 obj\n<< /Type /Pages /Kids [3 0 R] /Count 1 >>\nendobj\n");
  startObj();
  push(`3 0 obj\n<< /Type /Page /Parent 2 0 R /MediaBox [0 0 ${wPt} ${hPt}] /Resources << /XObject << /Im0 5 0 R >> >> /Contents 4 0 R >>\nendobj\n`);
  const content = `q ${wPt} 0 0 ${hPt} 0 0 cm /Im0 Do Q\n`;
  startObj();
  push(`4 0 obj\n<< /Length ${content.length} >>\nstream\n${content}endstream\nendobj\n`);
  startObj();
  push(
    `5 0 obj\n<< /Type /XObject /Subtype /Image /Width ${widthPx} /Height ${heightPx} /ColorSpace /DeviceRGB /BitsPerComponent 8 /Filter /DCTDecode /Length ${jpeg.length} >>\nstream\n`,
  );
  pushBytes(jpeg);
  push("\nendstream\nendobj\n");
  const xrefStart = length;
  let xref = `xref\n0 6\n0000000000 65535 f \n`;
  for (const off of offsets) xref += `${String(off).padStart(10, "0")} 00000 n \n`;
  push(xref);
  push(`trailer\n<< /Size 6 /Root 1 0 R >>\nstartxref\n${xrefStart}\n%%EOF\n`);

  const out = new Uint8Array(length);
  let at = 0;
  for (const c of chunks) {
    out.set(c, at);
    at += c.length;
  }
  return out;
}

/* ------------------------------------------------------------------ */
/* Public API                                                          */
/* ------------------------------------------------------------------ */

function download(data: BlobPart | Uint8Array, mime: string, name: string): void {
  const blob = new Blob([data as BlobPart], { type: mime });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = name;
  document.body.appendChild(a);
  a.click();
  a.remove();
  setTimeout(() => URL.revokeObjectURL(url), 4000);
}

/**
 * Export the plot. `name` becomes triad-lab-<name>.<ext>. PNG and PDF render
 * at ×4 device-independent pixels; the PDF page is sized to the image.
 */
export async function exportPlot(svg: SVGSVGElement, format: ExportFormat, name: string, theme: ThemeName): Promise<void> {
  const text = await svgToString(svg, theme);
  const base = `triad-lab-${name.replace(/[^\w.-]+/g, "-")}`;
  if (format === "svg") {
    download(text, "image/svg+xml;charset=utf-8", `${base}.svg`);
    return;
  }
  if (format === "png") {
    const { bytes } = await rasterize(text, 4, "image/png");
    download(bytes, "image/png", `${base}@4x.png`);
    return;
  }
  const { bytes, width, height } = await rasterize(text, 4, "image/jpeg");
  download(jpegToPdf(bytes, width, height), "application/pdf", `${base}.pdf`);
}

/** Copy arbitrary text (the state link) to the clipboard with fallback. */
export async function copyText(text: string): Promise<boolean> {
  try {
    await navigator.clipboard.writeText(text);
    return true;
  } catch {
    try {
      const ta = document.createElement("textarea");
      ta.value = text;
      document.body.appendChild(ta);
      ta.select();
      document.execCommand("copy");
      ta.remove();
      return true;
    } catch {
      return false;
    }
  }
}
