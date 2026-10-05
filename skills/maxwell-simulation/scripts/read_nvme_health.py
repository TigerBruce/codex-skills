"""Read-only Windows NVMe lifetime-health query for explicitly selected disks."""
import argparse,ctypes,datetime,json,struct
from ctypes import wintypes as w
from pathlib import Path
def query(disks):
    k=ctypes.WinDLL('kernel32',use_last_error=True)
    k.CreateFileW.argtypes=[w.LPCWSTR,w.DWORD,w.DWORD,ctypes.c_void_p,w.DWORD,w.DWORD,w.HANDLE];k.CreateFileW.restype=w.HANDLE
    k.DeviceIoControl.argtypes=[w.HANDLE,w.DWORD,ctypes.c_void_p,w.DWORD,ctypes.c_void_p,w.DWORD,ctypes.POINTER(w.DWORD),ctypes.c_void_p];k.DeviceIoControl.restype=w.BOOL
    k.CloseHandle.argtypes=[w.HANDLE];k.CloseHandle.restype=w.BOOL
    records=[]
    for disk in disks:
        h=k.CreateFileW('\\\\.\\PhysicalDrive'+str(disk),0,3,None,3,0,None)
        if h==w.HANDLE(-1).value:records.append(dict(disk=disk,open_error=ctypes.get_last_error()));continue
        try:
            for prop_id in (50,49):
                b=ctypes.create_string_buffer(560);struct.pack_into('<12I',b,0,prop_id,0,3,2,2,0,40,512,0,0,0,0);n=w.DWORD()
                ok=k.DeviceIoControl(h,0x002D1400,b,len(b),b,len(b),ctypes.byref(n),None)
                rec=dict(disk=disk,property_id=prop_id,success=bool(ok),returned_bytes=n.value)
                if not ok:rec['windows_error']=ctypes.get_last_error()
                elif n.value<48:rec.update(success=False,error='Incomplete descriptor')
                else:
                    version,size,protocol,datatype,request,sub,offset,length,*tail=struct.unpack_from('<12I',b.raw)
                    if version!=48 or size!=48 or protocol!=3 or datatype!=2 or offset<40 or length<512 or 8+offset+512>n.value:rec.update(success=False,error='Invalid descriptor or truncated health log')
                    else:
                        data=b.raw[8+offset:8+offset+512]
                        if not any(data):rec.update(success=False,error='All-zero log rejected')
                        else:
                            u=lambda i:int.from_bytes(data[i:i+16],'little')
                            rec['health']=dict(critical_warning=data[0],temperature_C=int.from_bytes(data[1:3],'little')-273.15,available_spare_percent=data[3],available_spare_threshold_percent=data[4],percentage_used=data[5],data_units_written=u(48),host_written_bytes=u(48)*512000,host_write_commands=u(80),power_cycles=u(112),power_on_hours=u(128),unsafe_shutdowns=u(144),media_data_integrity_errors=u(160),error_information_log_entries=u(176))
                records.append(rec)
                if rec.get('health'):break
        finally:k.CloseHandle(h)
    return dict(time=datetime.datetime.now().astimezone().isoformat(),method='Read-only IOCTL_STORAGE_QUERY_PROPERTY; NVMe Get Log Page 0x02; no raw writes or self-tests',scope='Device-reported lifetime counters; not job-specific writes or NAND erase cycles',queries=records)
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--disks',type=int,nargs='+',required=True,help='Physical disk numbers verified by Get-Partition/Get-Disk');p.add_argument('--output',type=Path);a=p.parse_args();assert all(x>=0 for x in a.disks)
    result=query(list(dict.fromkeys(a.disks)));text=json.dumps(result,ensure_ascii=False,indent=2)
    if a.output:a.output.write_text(text,encoding='utf8')
    print(text)
if __name__=='__main__':main()
