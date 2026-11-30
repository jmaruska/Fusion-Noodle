import FusionBridge from './FusionBridge';
import { onBackendEvent } from './backendEvents.js';
import { unifiedPollingManager } from '../modules/UnifiedPollingManager';

/**
 * Closing the Noodle palette hides its page rather than unloading it, so without
 * this the page would keep its timers running and talking to the add-in. When the
 * add-in says the palette closed:
 *
 * 1. 'noodle:closing' is dispatched, so anything holding unsaved work sends it now
 *    (useWorkingGraph flushes its last edit, as on beforeunload).
 * 2. Polling stops for good, and the bridge shuts, so nothing more reaches Fusion.
 * 3. A moment later the page replaces itself with an empty one, so the React app,
 *    the graph and the canvas are released instead of sitting in memory.
 *
 * Opening the palette again builds a fresh page (Noodle.py), so this page never
 * needs to wake up.
 */
const RELEASE_AFTER_MS = 1000; // Lets the last edit's message leave before the page goes

export function goInert() {
  window.dispatchEvent(new Event('noodle:closing'));
  unifiedPollingManager.halt();
  FusionBridge.shutdown();
  setTimeout(() => window.location.replace('about:blank'), RELEASE_AFTER_MS);
}

onBackendEvent('paletteClosed', goInert);
