await eda.dmt_EditorControl.openDocument('ace8f6af6028c44b');
await new Promise(r => setTimeout(r, 1500));
const out = { err: [] };
const st = (o, keys) => { const r = {}; for (const k of keys) { try { const f = o['getState_' + k]; if (f) r[k] = f.call(o); } catch (e) {} } return r; };
try { out.stackup = await eda.pcb_Layer.getStackup(); } catch (e) { out.err.push('stackup ' + e.message); }
try { out.stackName = await eda.pcb_Layer.getCurrentPhysicalStackingConfigurationName(); out.stack = await eda.pcb_Layer.getCurrentPhysicalStackingConfiguration(); } catch (e) { out.err.push('stack ' + e.message); }
try { out.layers = (await eda.pcb_Layer.getAllLayers()).filter(l => l.use !== false).map(l => ({ id: l.id ?? l.layerId, name: l.name ?? l.layerName, type: l.type ?? l.layerType })); } catch (e) { out.err.push('layers ' + e.message); }
const grab = async (cls, keys) => { try { return (await eda[cls].getAll()).map(p => st(p, keys)); } catch (e) { out.err.push(cls + ' ' + e.message); return []; } };
out.lines = await grab('pcb_PrimitiveLine', ['Net', 'Layer', 'StartX', 'StartY', 'EndX', 'EndY', 'LineWidth']);
out.arcs = await grab('pcb_PrimitiveArc', ['Net', 'Layer', 'StartX', 'StartY', 'EndX', 'EndY', 'ArcAngle', 'LineWidth']);
out.vias = await grab('pcb_PrimitiveVia', ['Net', 'X', 'Y', 'HoleDiameter', 'Diameter', 'ViaType']);
out.pours = await grab('pcb_PrimitivePour', ['Net', 'Layer', 'ComplexPolygon', 'PourFillMethod', 'PreserveSilos', 'PourPriority', 'LineWidth']);
out.fills = await grab('pcb_PrimitiveFill', ['Net', 'Layer', 'ComplexPolygon']);
out.regions = await grab('pcb_PrimitiveRegion', ['Layer', 'ComplexPolygon', 'RuleType']);
out.outline = (await grab('pcb_PrimitivePolyline', ['Layer', 'Polygon', 'Net', 'LineWidth'])).filter(p => p.Layer === 11);
out.outlineLines = out.lines.filter(l => l.Layer === 11);
out.pads = [];
for (const c of await eda.pcb_PrimitiveComponent.getAll()) {
  const d = c.getState_Designator();
  for (const p of await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(c.getState_PrimitiveId())) {
    out.pads.push({ d, n: p.getState_PadNumber(), net: p.getState_Net(), x: +p.getState_X().toFixed(2), y: +p.getState_Y().toFixed(2), layer: p.getState_Layer?.(), pad: p.getState_Pad?.(), hole: p.getState_Hole?.() });
  }
}
out.comps = (await eda.pcb_PrimitiveComponent.getAll()).map(c => ({ d: c.getState_Designator(), x: +c.getState_X().toFixed(1), y: +c.getState_Y().toFixed(1), rot: c.getState_Rotation(), layer: c.getState_Layer(), fp: c.getState_Footprint()?.name }));
return out;
