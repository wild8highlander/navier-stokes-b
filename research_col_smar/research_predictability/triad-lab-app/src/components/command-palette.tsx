/**
 * The command palette (advisor point 15): ⌘K / Ctrl+K opens a keyboard-first
 * layer over the whole console — tab navigation, the theme, the colorblind
 * mode, the poster mode, the battery run, the state link. Arrow keys + Enter
 * + Esc; a proper dialog with focus handling; nothing here needs the mouse.
 */

import { useEffect, useMemo, useRef, useState, type ReactNode } from "react";
import { useUi } from "@/components/ui-context.tsx";
import { copyText } from "@/lib/exporters.ts";
import { stateLink, type UrlState } from "@/lib/urlstate.ts";

export type PaletteAction = {
  id: string;
  label: string;
  group: string;
  hint?: string;
  run: () => void;
};

export function CommandPalette({
  open,
  onClose,
  onRunBattery,
  urlState,
}: {
  open: boolean;
  onClose: () => void;
  onRunBattery: () => void;
  urlState: UrlState;
}): ReactNode {
  const ui = useUi();
  const [query, setQuery] = useState("");
  const [active, setActive] = useState(0);
  const [copied, setCopied] = useState(false);
  const inputRef = useRef<HTMLInputElement>(null);
  const listRef = useRef<HTMLUListElement>(null);

  const actions = useMemo<PaletteAction[]>(() => {
    const tabs = ["chain", "cycle", "b", "spectrum", "dynamics", "detector", "stack", "gates", "docs"];
    return [
      ...tabs.map((t) => ({
        id: `tab-${t}`,
        label: `Go to ${t}`,
        group: "navigate",
        hint: "opens the panel",
        run: () => {
          ui.navigate(t);
          onClose();
        },
      })),
      {
        id: "theme-paper",
        label: ui.theme === "paper" ? "Theme: switch to slate" : "Theme: switch to paper",
        group: "view",
        hint: "warm paper light for reading and print",
        run: () => {
          ui.setTheme(ui.theme === "paper" ? "slate" : "paper");
          onClose();
        },
      },
      {
        id: "colorblind",
        label: ui.colorblind ? "Colorblind mode: off" : "Colorblind mode: on",
        group: "view",
        hint: "Okabe-Ito colors + shape and dash coding",
        run: () => {
          ui.setColorblind(!ui.colorblind);
          onClose();
        },
      },
      {
        id: "poster",
        label: ui.poster ? "Poster mode: off" : "Poster mode: on",
        group: "view",
        hint: "the talk face: large type, no chrome",
        run: () => {
          ui.setPoster(!ui.poster);
          onClose();
        },
      },
      {
        id: "protocol",
        label: urlState.params.bOn ? "b-protocol: switch off" : "b-protocol: switch on",
        group: "theory",
        hint: "one factor brakes every downstream rate",
        run: () => {
          window.dispatchEvent(new CustomEvent("triad-lab:set-params", { detail: { bOn: !urlState.params.bOn } }));
          onClose();
        },
      },
      {
        id: "battery",
        label: "Run the verification battery",
        group: "theory",
        hint: "41 gates, live on the Gates tab",
        run: () => {
          ui.navigate("gates");
          onRunBattery();
          onClose();
        },
      },
      {
        id: "link",
        label: "Copy the state link",
        group: "share",
        hint: "the URL carries every declared parameter",
        run: () => {
          void copyText(stateLink(urlState)).then((ok) => {
            setCopied(ok);
            setTimeout(() => {
              setCopied(false);
              onClose();
            }, 700);
          });
        },
      },
      {
        id: "print",
        label: "Print this panel",
        group: "share",
        hint: "the print CSS lays the tab out as an article page",
        run: () => {
          onClose();
          setTimeout(() => window.print(), 120);
        },
      },
    ];
  }, [ui, onClose, onRunBattery, urlState]);

  const filtered = useMemo(() => {
    const q = query.trim().toLowerCase();
    if (!q) return actions;
    return actions.filter((a) => `${a.group} ${a.label} ${a.hint ?? ""}`.toLowerCase().includes(q));
  }, [actions, query]);

  useEffect(() => {
    if (open) {
      setQuery("");
      setActive(0);
      setCopied(false);
      setTimeout(() => inputRef.current?.focus(), 30);
    }
  }, [open]);

  useEffect(() => setActive(0), [query]);

  useEffect(() => {
    if (!open) return;
    const onKey = (e: KeyboardEvent) => {
      if (e.key === "Escape") {
        e.preventDefault();
        onClose();
      } else if (e.key === "ArrowDown") {
        e.preventDefault();
        setActive((a) => Math.min(filtered.length - 1, a + 1));
      } else if (e.key === "ArrowUp") {
        e.preventDefault();
        setActive((a) => Math.max(0, a - 1));
      } else if (e.key === "Enter") {
        e.preventDefault();
        const a = filtered[active];
        if (a) a.run();
      }
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [open, filtered, active, onClose]);

  useEffect(() => {
    listRef.current?.querySelector(`[data-index="${active}"]`)?.scrollIntoView({ block: "nearest" });
  }, [active]);

  if (!open) return null;

  return (
    <div
      className="palette-overlay"
      role="presentation"
      onClick={(e) => {
        if (e.target === e.currentTarget) onClose();
      }}
    >
      <div className="palette-card" role="dialog" aria-modal="true" aria-label="Command palette">
        <div className="flex items-center gap-2 border-b border-line px-4 py-3">
          <input
            ref={inputRef}
            type="text"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Type a command…"
            className="w-full bg-transparent font-mono text-sm text-fg placeholder:text-subtle focus:outline-none"
            aria-label="Command search"
          />
          <kbd>esc</kbd>
        </div>
        <ul ref={listRef} className="max-h-[50vh] overflow-y-auto py-1" role="listbox" aria-label="Commands">
          {filtered.length === 0 ? (
            <li className="px-4 py-3 text-sm text-subtle">no command matches</li>
          ) : (
            filtered.map((a, i) => (
              <li key={a.id} role="option" aria-selected={i === active} data-active={i === active || undefined} data-index={i}>
                <button
                  type="button"
                  className="palette-item flex w-full items-baseline gap-3 px-4 py-2 text-left"
                  onMouseEnter={() => setActive(i)}
                  onClick={() => a.run()}
                >
                  <span className="w-16 shrink-0 font-mono text-[11px] text-subtle">{a.group}</span>
                  <span className="min-w-0">
                    <span className="block text-sm text-fg">{a.label}</span>
                    {a.hint ? <span className="block text-[11px] text-subtle">{a.hint}</span> : null}
                  </span>
                  {a.id === "link" && copied ? <span className="ml-auto font-mono text-[11px] text-pass">copied</span> : null}
                </button>
              </li>
            ))
          )}
        </ul>
        <div className="flex items-center gap-3 border-t border-line px-4 py-2 font-mono text-[11px] text-subtle">
          <span>
            <kbd>↑</kbd> <kbd>↓</kbd> move
          </span>
          <span>
            <kbd>↵</kbd> run
          </span>
          <span className="ml-auto">⌘K / Ctrl+K</span>
        </div>
      </div>
    </div>
  );
}
