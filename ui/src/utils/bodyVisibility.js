import FusionBridge from '../bridge/FusionBridge.js';
import { hideAllBodies, showBodies } from './visibilityBus.js';

/**
 * Show or hide bodies for the visualizer, in one request for every node, so Fusion
 * makes one undo step of it (see visibilityBus.js and Noodle.py).
 *
 * The visualizer hides whatever bodies are showing, and remembers them, so turning
 * it off (or closing the palette) shows exactly those again, and not bodies that
 * were already hidden before it came on.
 */
function send(nodes, visible) {
  if (!nodes.length) return;
  FusionBridge.sendMessage('set_nodes_visibility', { nodes, visible })
    .catch(error => console.error(`[Visibility] Could not ${visible ? 'show' : 'hide'} bodies:`, error));
}

// Nodes whose bodies were showing when the visualizer hid them
let shownBeforeVisualizer = new Set();

/** Hide every node's bodies so the visualizer's dots can be seen, remembering which were showing. */
export function hideBodiesForVisualizer() {
  const nodes = hideAllBodies();
  nodes.forEach(node => shownBeforeVisualizer.add(node.nodeId));
  send(nodes, false);
}

/** The visualizer is off: show the bodies it hid. */
export function restoreBodiesAfterVisualizer() {
  const ids = [...shownBeforeVisualizer];
  shownBeforeVisualizer = new Set();
  if (ids.length) send(showBodies(ids), true);
}

/** Generate is replacing the bodies, so there is nothing to put back. */
export function forgetBodiesBeforeVisualizer() {
  shownBeforeVisualizer = new Set();
}
