/* ============================================================
   threefx/lab3d-extra — the extended scene catalogue of the 3D lab
   Six additional physically-computed scenes, one module each in
   ./modes/: ocean (JONSWAP + Gerstner + ripple + run-up + internal
   KdV solitons), karman (spectral penalization, Re = 100), benard
   (3D Boussinesq convection), splash (Cossali crown + jet),
   channel (SEM synthetic turbulence, log-law profile) and routeb
   (the B·Bridge Route B per-step b-rotation protocol, l5).
   Each mode: { id, icon, framing, build(scene, env) → handle }
   with handle.update(h, t, state) and handle.hud() → rows.
   ============================================================ */

import { createOceanMode } from './modes/ocean.js';
import { createKarmanMode } from './modes/karman.js';
import { createBenardMode } from './modes/benard.js';
import { createSplashMode } from './modes/splash.js';
import { createChannelMode } from './modes/channel.js';
import { createRouteBMode } from './modes/routeb.js';

/**
 * @param {THREE.Scene} scene
 * @param {object} env { state, PALETTES, ramp, sprite, hud(name) → div }
 * @returns {{ modes: Array, byId: Object, updateActive: Function,
 *             setActive: Function, dispose: Function }}
 */
export function createExtraModes(scene, env) {
  const defs = [
    createOceanMode(scene, env),
    createKarmanMode(scene, env),
    createBenardMode(scene, env),
    createSplashMode(scene, env),
    createChannelMode(scene, env),
    createRouteBMode(scene, env)
  ];
  const byId = {};
  defs.forEach(m => { byId[m.id] = m; });
  let active = null;

  function setActive(id) {
    if (active && active.group) active.group.visible = false;
    if (active && active.onHide) active.onHide();
    active = byId[id] || null;
    if (active) {
      if (active.group) active.group.visible = true;
      if (active.onShow) active.onShow();
    }
    defs.forEach(m => {
      if (m.id !== id && m.group) m.group.visible = false;
    });
  }

  function updateActive(h, t) {
    if (active && active.update) active.update(h, t, env.state);
  }

  function dispose() {
    defs.forEach(m => { if (m.dispose) m.dispose(); });
  }

  return { modes: defs, byId, setActive, updateActive, dispose };
}
