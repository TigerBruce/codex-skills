await eda.dmt_EditorControl.openDocument('ace8f6af6028c44b');
await new Promise(r => setTimeout(r, 1500));
const out = { err: [] };
try { out.ruleName = await eda.pcb_Drc.getCurrentRuleConfigurationName(); out.rules = await eda.pcb_Drc.getCurrentRuleConfiguration(); } catch (e) { out.err.push('rules ' + e.message); }
try { out.netRules = await eda.pcb_Drc.getNetRules(); } catch (e) { out.err.push('netrules ' + e.message); }
try { out.diff = await eda.pcb_Drc.getAllDifferentialPairs(); } catch (e) { out.err.push('diff ' + e.message); }
out.poured = [];
try {
  for (const p of await eda.pcb_PrimitivePoured.getAll()) {
    const o = {};
    for (const k of Object.keys(p)) { const v = p[k]; if (typeof v !== 'function') o[k] = v; }
    out.poured.push(o);
  }
} catch (e) { out.err.push('poured ' + e.message); }
return out;
