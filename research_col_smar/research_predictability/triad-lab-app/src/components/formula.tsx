/**
 * The master law as the main visual object (advisor point 4). Rendered in
 * MathML (native in every modern browser, no external KaTeX), and
 * interactive: hovering a term highlights the matching slider (through the
 * UI focus channel) and explains the term's role and its live value. The
 * formula becomes an interface, not a caption.
 *
 * Implementation note: the MathML tags are built through typed
 * createElement wrappers instead of JSX intrinsic elements — the MathML
 * element table is not part of @types/react, and this keeps full type
 * safety without shims. React DOM places the subtree of <math> in the
 * MathML namespace natively.
 */

import { createElement, useState, type CSSProperties, type ReactNode } from "react";
import { useUi } from "@/components/ui-context.tsx";
import { B_BRAKING, B_DIGITS, B_STAR } from "@/lib/constants.ts";
import { fmt } from "@/lib/format.ts";

/* ------------------------------------------------------------------ */
/* Typed MathML element factories                                      */
/* ------------------------------------------------------------------ */

type MProps = {
  children?: ReactNode;
  className?: string;
  style?: CSSProperties;
  display?: "block" | "inline";
  mathvariant?: "normal" | "italic" | "bold" | "sans-serif" | "monospace";
  fence?: boolean;
  stretchy?: boolean;
  form?: "prefix" | "infix" | "postfix";
  linethickness?: string;
  role?: string;
  "aria-label"?: string;
  onMouseEnter?: () => void;
  onMouseLeave?: () => void;
};

function makeMath(tag: string): (props: MProps) => ReactNode {
  return (props: MProps) => createElement(tag, props as unknown as Record<string, unknown>, props.children);
}

const MMath = makeMath("math");
const Mi = makeMath("mi");
const Mn = makeMath("mn");
const Mo = makeMath("mo");
const MRow = makeMath("mrow");
const MSup = makeMath("msup");
const MSub = makeMath("msub");
const MSubSup = makeMath("msubsup");
const MFrac = makeMath("mfrac");

/* ------------------------------------------------------------------ */

export type FormulaValues = {
  ea: number;
  eg: number;
  psi: number;
  K: number | null;
};

type TermId = "ea" | "eg" | "psi" | "cosThetaB";

const TERM_NOTES: Record<TermId, { title: string; body: string }> = {
  ea: {
    title: "ea — the size-breathing amplitude",
    body: "a(t) = a₀(1 + ea·cos φ). The (1 − ea²)⁻³/² factor is the phase average of 1/(1+ea·cos φ)² over the cycle (lemma D). |ea| ≥ 1 means the radius passes through zero: the law refuses.",
  },
  eg: {
    title: "eg — the circulation-breathing amplitude",
    body: "Γ(t) = Γ₀(1 + eg·cos(φ − ψ)). The product eg·ea·cos ψ couples the two breathings; eg ≥ 1 means Γ_tot changes sign over the cycle (unbounded W).",
  },
  psi: {
    title: "ψ — the phase shift",
    body: "The lag of the circulation breathing behind the size breathing. ψ = 0: they peak together; ψ = π: they oppose.",
  },
  cosThetaB: {
    title: "cos θ_b — the protocol factor",
    body: `One factor brakes every downstream rate: ω′ = cos θ_b·ω, ε_b = ε·cos³θ_b, k*_b = k*·cos^(3/4)θ_b. Braking 1 − cos θ_b = ${(B_BRAKING * 100).toFixed(4)} %. b = ${B_DIGITS.b.slice(0, 12)}…`,
  },
};

const termStyle = (active: boolean): CSSProperties => ({
  borderRadius: "4px",
  padding: "0.06em 0.14em",
  margin: "-0.06em -0.14em",
  background: active ? "color-mix(in srgb, var(--color-amber) 22%, transparent)" : "transparent",
  boxShadow: active ? "0 0 0 1px color-mix(in srgb, var(--color-amber) 55%, transparent)" : "none",
  transition: "background var(--dur-fast) var(--ease-out-soft), box-shadow var(--dur-fast) var(--ease-out-soft)",
  cursor: "default",
});

/** A hoverable MathML term wrapper: highlight + focus broadcast + tooltip data. */
function Term({
  id,
  active,
  enter,
  leave,
  children,
}: {
  id: TermId;
  active: boolean;
  enter: (id: TermId) => void;
  leave: () => void;
  children: ReactNode;
}): ReactNode {
  return (
    <MRow onMouseEnter={() => enter(id)} onMouseLeave={leave} style={termStyle(active)} className="mterm" data-active={active || undefined}>
      {children}
    </MRow>
  );
}

/**
 * The unified breathing correction, large and interactive:
 * K = (1 − ea²)^(−3/2) (1 − eg·ea·cos ψ).
 */
export function MasterFormula({ values, displaySize = "large" }: { values: FormulaValues; displaySize?: "large" | "inline" }): ReactNode {
  const ui = useUi();
  const [hover, setHover] = useState<TermId | null>(null);
  const active = (id: TermId) => ui.focus === id || hover === id;
  const enter = (id: TermId) => {
    setHover(id);
    ui.setFocus(id);
  };
  const leave = () => {
    setHover(null);
    ui.setFocus(null);
  };
  const note = hover ? TERM_NOTES[hover] : null;

  return (
    <figure className="m-0">
      <MMath
        display={displaySize === "large" ? "block" : "inline"}
        style={{ fontSize: displaySize === "large" ? "var(--text-2xl)" : "1em", color: "var(--color-fg)" }}
        role="img"
        aria-label="K equals (1 minus ea squared) to the minus three halves, times (1 minus eg ea cos psi)"
      >
        <Mi mathvariant="italic">K</Mi>
        <Mo form="infix">=</Mo>
        <MSup>
          <MRow>
            <Mo fence stretchy={false}>(</Mo>
            <Mn>1</Mn>
            <Mo form="prefix">−</Mo>
            <Term id="ea" active={active("ea")} enter={enter} leave={leave}>
              <MSubSup>
                <Mi mathvariant="italic">e</Mi>
                <Mi mathvariant="italic">a</Mi>
                <Mn>2</Mn>
              </MSubSup>
            </Term>
            <Mo fence stretchy={false}>)</Mo>
          </MRow>
          <MRow>
            <Mo form="prefix">−</Mo>
            <MFrac linethickness="0.06em">
              <Mn>3</Mn>
              <Mn>2</Mn>
            </MFrac>
          </MRow>
        </MSup>
        <Mo form="infix">&#x2062;</Mo>
        <MRow>
          <Mo fence stretchy={false}>(</Mo>
          <Mn>1</Mn>
          <Mo form="prefix">−</Mo>
          <Term id="eg" active={active("eg")} enter={enter} leave={leave}>
            <MSub>
              <Mi mathvariant="italic">e</Mi>
              <Mi mathvariant="italic">g</Mi>
            </MSub>
          </Term>
          <Term id="ea" active={active("ea")} enter={enter} leave={leave}>
            <MSub>
              <Mi mathvariant="italic">e</Mi>
              <Mi mathvariant="italic">a</Mi>
            </MSub>
          </Term>
          <Term id="psi" active={active("psi")} enter={enter} leave={leave}>
            <Mi>cos</Mi>
            <Mi mathvariant="italic">&#x3C8;</Mi>
          </Term>
          <Mo fence stretchy={false}>)</Mo>
        </MRow>
      </MMath>

      {/* the live value of the whole law, in the same voice as the chain */}
      <figcaption className="mt-1 flex flex-wrap items-baseline gap-x-3 gap-y-1 font-mono text-xs text-subtle">
        <span>
          K = <span className="tnum text-fg">{values.K === null ? "—" : fmt(values.K, 6)}</span>
        </span>
        <span>ea = {values.ea.toFixed(3)}</span>
        <span>eg = {values.eg.toFixed(3)}</span>
        <span>ψ = {values.psi.toFixed(3)} rad</span>
      </figcaption>

      {note ? (
        <div className="card-raised mt-2 max-w-xl px-3 py-2 rise" role="note">
          <p className="text-xs font-medium text-fg">{note.title}</p>
          <p className="mt-1 text-xs leading-relaxed text-muted">{note.body}</p>
        </div>
      ) : null}
    </figure>
  );
}

/**
 * The b-protocol rotation, one line, with the protocol factor hoverable:
 * ω′ = cos θ_b · ω — hovering cos θ_b shows the contribution (the braking).
 */
export function BProtocolFormula(): ReactNode {
  const [hover, setHover] = useState(false);
  return (
    <div className="inline-flex flex-col items-start">
      <MMath
        display="inline"
        style={{ fontSize: "var(--text-lg)", color: "var(--color-fg)" }}
        role="img"
        aria-label="omega prime equals cos theta_b times omega"
      >
        <MSup>
          <Mi mathvariant="italic">&#x3C9;</Mi>
          <Mo form="postfix">&#x2032;</Mo>
        </MSup>
        <Mo form="infix">=</Mo>
        <MRow
          onMouseEnter={() => setHover(true)}
          onMouseLeave={() => setHover(false)}
          style={{
            borderRadius: "4px",
            padding: "0.06em 0.14em",
            background: hover ? "color-mix(in srgb, var(--color-amber) 22%, transparent)" : "transparent",
            boxShadow: hover ? "0 0 0 1px color-mix(in srgb, var(--color-amber) 55%, transparent)" : "none",
            transition: "background var(--dur-fast) var(--ease-out-soft)",
          }}
        >
          <Mi>cos</Mi>
          <MSub>
            <Mi mathvariant="italic">&#x3B8;</Mi>
            <Mi mathvariant="italic">b</Mi>
          </MSub>
        </MRow>
        <Mo form="infix">&#x2062;</Mo>
        <Mi mathvariant="italic">&#x3C9;</Mi>
      </MMath>
      <span className="mt-1 font-mono text-[11px] text-subtle" aria-hidden>
        {hover
          ? `one factor, everywhere: braking 1 − cos θ_b = ${(B_BRAKING * 100).toFixed(4)} %, b = 1/(4π + 2√3) = ${B_STAR.toPrecision(12)}…`
          : "hover the factor to see the protocol's contribution"}
      </span>
    </div>
  );
}
