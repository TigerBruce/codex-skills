const fmt = __CLI__.args.fmt;
await eda.dmt_EditorControl.openDocument('d9f1cc5235529db1');
await new Promise(r => setTimeout(r, 1000));
const f = await eda.sch_ManufactureData.getNetlistFile('catoo_netlist', fmt);
if (!f) throw new Error('no netlist file returned');
return await f.text();
