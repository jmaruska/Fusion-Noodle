// The visualizer hides the bodies that are showing and, when it turns off, shows
// exactly those again. These tests watch the eye icons and the requests sent.
import { test } from 'node:test';
import assert from 'node:assert/strict';

globalThis.window = { addEventListener() {}, removeEventListener() {} };
const { default: FusionBridge } = await import('../src/bridge/FusionBridge.js');
const { onVisibilityEvent } = await import('../src/utils/visibilityBus.js');
const { hideBodiesForVisualizer, restoreBodiesAfterVisualizer, forgetBodiesBeforeVisualizer } =
  await import('../src/utils/bodyVisibility.js');

const sent = [];
FusionBridge.sendMessage = async (action, data) => { sent.push({ action, ...data }); return { success: true }; };

// A body eye, as BaseNode's VisibilityToggle listens
function eye(nodeId, visible) {
  const state = { visible };
  const off = [
    onVisibilityEvent('hide-bodies', nodes => {
      if (!state.visible) return;
      state.visible = false;
      nodes.push({ nodeId, nodeType: 'Materializer' });
    }),
    onVisibilityEvent('show-bodies', ({ ids, nodes }) => {
      if (state.visible || !ids.includes(nodeId)) return;
      state.visible = true;
      nodes.push({ nodeId, nodeType: 'Materializer' });
    }),
  ];
  return { state, remove: () => off.forEach(f => f()) };
}

test('turning the visualizer off shows only the bodies that were showing before', () => {
  sent.length = 0;
  const a = eye('a', true), b = eye('b', false), c = eye('c', true);
  hideBodiesForVisualizer();
  assert.deepEqual([a.state.visible, b.state.visible, c.state.visible], [false, false, false]);
  restoreBodiesAfterVisualizer();
  assert.deepEqual([a.state.visible, b.state.visible, c.state.visible], [true, false, true]);
  assert.deepEqual(sent.map(m => [m.visible, m.nodes.map(n => n.nodeId)]),
    [[false, ['a', 'c']], [true, ['a', 'c']]]);
  [a, b, c].forEach(e => e.remove());
});

test('a second visualizer adds nothing, and a second restore does nothing', () => {
  sent.length = 0;
  const a = eye('a', true);
  hideBodiesForVisualizer();
  hideBodiesForVisualizer(); // Another effector's dots drawn
  restoreBodiesAfterVisualizer();
  restoreBodiesAfterVisualizer(); // Palette closed after the visualizer was already off
  assert.equal(a.state.visible, true);
  assert.deepEqual(sent.map(m => m.visible), [false, true]);
  a.remove();
});

test('after Generate there is nothing to put back', () => {
  sent.length = 0;
  const a = eye('a', true);
  hideBodiesForVisualizer();
  forgetBodiesBeforeVisualizer();
  restoreBodiesAfterVisualizer();
  assert.equal(a.state.visible, false);
  assert.deepEqual(sent.map(m => m.visible), [false]);
  a.remove();
});
