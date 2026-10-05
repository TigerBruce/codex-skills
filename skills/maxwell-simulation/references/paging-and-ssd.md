# Maxwell资源管理：分页文件与SSD写入

仅用于Maxwell求解的资源诊断、长作业监测和暂停交接；磁芯参数仍来自当前项目。

## 不混淆四种量

- 分页文件配置/AllocatedBaseSize是容量，不是本次写入字节数。
- CurrentUsage/PeakUsage是空间占用/峰值，不是累计写入。提交上限提高也不证明所有新增额度都被写到磁盘。
- NVMe Data Units Written是设备报告的生命周期主机写入量，1单位=1000×512字节；Host Write Commands是主机命令数，两者都不是NAND擦写次数。
- NAND实际P/E次数、写入放大、磨损均衡和额定TBW由具体设备/厂商定义；Percentage Used只是厂商粗粒度寿命估计。0%不能解释为完全没有磨损，OS Healthy不能替代完整SMART。

## 作业前后最小监测

先用Get-Partition/Get-Disk绑定盘符与物理盘，再记录SMART累计写入、Percentage Used、Critical Warning、Media Errors、温度及具体型号/容量；额定TBW须核对应型号一手资料。作业结束后记录同一设备、同一单位的差值。差值含系统、临时结果、备份和其他程序写入，不能全部归因于pagefile。没有事前基线不能事后捏造本轮写入量或擦写次数。

需要区分换页活动时，在授权作业期间采样Memory Pages Output/sec（页面数而非写操作数）和系统页面大小；统计阶段和采样间隔，并区别全系统换页与单一磁盘归属。不用某时刻0输出率推断此前未换页，也不用Page Faults总数直接计磁盘读写。普通一次仿真不自动升级为长期开机监控。

## 只读Windows NVMe查询

Get-StorageReliabilityCounter可能因CIM/驱动不支持而失败，这不证明设备没有SMART。可按Microsoft官方协议，用IOCTL_STORAGE_QUERY_PROPERTY读取NVMe健康日志。随带[scripts/read_nvme_health.py](../scripts/read_nvme_health.py)仅查询明确选择的物理盘，不写盘、不做自检、不改驱动；无需第三方库。先查当前盘号，Windows驱动/权限可能限制读取；不支持、截断、全零返回均保留为不可用，不能写成0错误/100%健康。

```powershell
Get-Partition -DriveLetter D | Select-Object DiskNumber,DriveLetter
# 将实际盘号传入；通常需有读取设备权限。
python scripts/read_nvme_health.py --disks 2 --output nvme_before.json
```

示例盘号2不是默认设备身份；另一个电脑必须重新映射。Windows显示RAID的盘也可能支持标准NVMe查询，不能仅凭BusType猜测是否可读。

## 怎样表述损耗

报告实际SMART和证据边界。持续写入会消耗闪存耐久；没有实际写入增量/对应TBW，不能报本轮寿命损失百分比。主机写入与NAND物理写入不同，不能用磁盘容量直接除出真实擦写次数。寿命指标无变化或当前无告警只是当前设备报告，不是无限寿命保证。分页适合补提交余量，长期重换页的性能问题需处理真实内存/计算规模。

一手来源：[Microsoft NVMe健康字段](https://learn.microsoft.com/en-us/windows/win32/api/nvme/ns-nvme-nvme_health_info_log)、[Microsoft只读NVMe查询](https://learn.microsoft.com/en-us/windows/win32/fileio/working-with-nvme-devices)、[Microsoft分页文件与提交限制](https://learn.microsoft.com/en-us/troubleshoot/windows-client/performance/introduction-to-the-page-file)、[Kingston TBW/P/E与写入放大](https://www.kingston.com/unitedkingdom/en/blog/servers-and-data-centers/understanding-ssd-endurance-tbw-dwpd)。这些解释通用指标，不构成本项目某SSD额定寿命数据。
