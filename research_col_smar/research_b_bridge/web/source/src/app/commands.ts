/**
 * commands.ts - the command palette index.
 *
 * Every page, study, document and figure of the laboratory is reachable from
 * the palette, which is opened with Ctrl/Cmd+K.
 */

export interface Command {
  id: string;
  label: string;
  hint?: string;
  group: string;
  run: () => void;
}
