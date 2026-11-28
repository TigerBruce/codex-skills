await eda.dmt_EditorControl.openDocument('ace8f6af6028c44b');
await new Promise(r => setTimeout(r, 1500));
const out = { comps: [], outline: null, outlineErr: [] };
const pts = [];
for (const cls of ['pcb_PrimitiveLine', 'pcb_PrimitiveArc', 'pcb_PrimitivePolyline', 'pcb_PrimitiveRegion']) {
  try {
    for (const p of await eda[cls].getAll()) {
      const layer = p.getState_Layer?.();
      if (layer !== 11) continue;
      for (const k of ['getState_StartX', 'getState_EndX']) if (p[k]) { pts.push([p.getState_StartX(), p.getState_StartY()]); pts.push([p.getState_EndX(), p.getState_EndY()]); break; }
      const poly = p.getState_Polygon?.() || p.getState_ComplexPolygon?.();
      if (poly) { const s = JSON.stringify(poly); const nums = s.match(/-?\d+(\.\d+)?/g).map(Number); for (let i = 0; i + 1 < nums.length; i += 2) pts.push([nums[i], nums[i + 1]]); }
    }
  } catch (e) { out.outlineErr.push(cls + ': ' + e.message); }
}
if (pts.length) { const xs = pts.map(p => p[0]), ys = pts.map(p => p[1]); out.outline = [Math.min(...xs), Math.min(...ys), Math.max(...xs), Math.max(...ys)]; }
for (const c of await eda.pcb_PrimitiveComponent.getAll()) {
  const pins = await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(c.getState_PrimitiveId());
  out.comps.push({ d: c.getState_Designator(), x: Math.round(c.getState_X()), y: Math.round(c.getState_Y()), layer: c.getState_Layer(), fp: c.getState_Footprint()?.name, pads: pins.map(p => [p.getState_PadNumber(), p.getState_Net()]) });
}
return out;
