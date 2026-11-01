# 原生表面网格导出与逐对象核验

适用：已有正常完成网格的 native HFSS 工作副本；AEDT 2026 R1 / PyAEDT 0.26.1 有本地实测。只读/后处理任务不因此获得新网格或场求解授权。来源与限制见[经验记录](hfss-experience-log.md)。

## 批量请求保留对象归属

先分别测量 CreateFieldPlot、ExportFieldPlot、解析、删除的耗时，确认瓶颈。需要批量时，在完整的当前版本有效 CreateFieldPlot 参数中用多个独立 Surface/FacesList 分组，不合并为无法逐体归属的一组：

```python
geometry = [len(bodies)]
for body in bodies:
    faces = [str(x) for x in editor.GetFaceIDs(body)]
    geometry.extend(["Surface", "FacesList", len(faces), *faces])
# 完整 instruction 中：QuantityName:= Mesh, SurfaceOnly:= True,
# PlotGeomInfo:= geometry；其他参数依当前版本及已有解确定。
reporter.CreateFieldPlot(instruction, "Field")
try:
    reporter.ExportFieldPlot(plot_name, False, output_path)
finally:
    reporter.DeleteFieldPlot([plot_name])
```

历史两对象及反序八对象试验得到每对象一个 Drawing，顺序与请求一致，逐块三角坐标集合与独立单对象导出相等。不能把这一映射当所有版本契约；首次采用时用独立单对象、反序及不同批次大小核验，保存对象名称、FaceIDs、请求顺序、Drawing、哈希及原始数据。批次扩大仍逐对象检查，不只看总数或并集。片段不是可直接运行的完整脚本。

## 解析与验收

- `.aedtplt` 的 Nodes/Elements 在每个 Drawing 内局部编号。实测三节点/六节点三角，六节点角点零基索引为 0、2、5；这是已验证版本的格式，不静默推广。检查声明数量、记录长度、索引范围、有限坐标、非退化三角及未知类型，格式不匹配就停止解释。
- 单元记录头不是可直接使用的 CAD BodyId/FaceId。按已验证分组映射及独立几何证据认定对象。CAD bbox 与离散表面不必严格相等，保留偏差并用独立单体导出比较；不能随意放宽容限。集合相等证明导出对应，不证明 CAD 保形/接触正确。
- SolveInside=False 导体用表面证据，SolveInside=True 公开域还要检查体网格。加密组件内部不可见时列未知，不尝试绕过保护或强求隐藏内部面导出。历史含隐藏组件批次曾产生不完整文件并停滞，原因未确认，不能推导所有加密组件都会卡死。
- API 未返回或文件存在均不代表导出完整。核对文件结束结构、CPU/IO、原生消息和工作进程；恢复仅限自有会话。临时图完成后删除，关闭工作副本不保存，按需复核输入哈希。
- 正三角、Drawing 匹配和文件完整只证明已有网格表示与导出关系，不能证明全部 CAD 面覆盖、网间连接、修复面积或射频精度。保留原生修复/接触警告。需要判断 S11/效率影响时另用已获准的固定条件场解对照，不能从表面三角数推导。
- 原生实际网格图按主 SKILL 展示要求交付；不能以自己重画的网格替代原生图并声称原生验收。

用于端口/高优先级轮廓警告时，额外按[轮廓定位与放行](hfss-preflight-and-warning-gates.md#轮廓定位实际面限制因果结论)比较 CAD 与三角边界的覆盖、面积、偏移及接触拓扑。平面三角相邻边可用于重建边界环，但需识别孔洞、多连通分量与非流形情况，不能强行套单一闭环。校验单元面积和边界，不以总面积接近代替局部无缺口；当前 mesh 属于哪个 pass/版本必须明确。
