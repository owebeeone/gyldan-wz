import ctypes, ctypes.wintypes as w
k = ctypes.WinDLL('kernel32', use_last_error=True)
for root in ('C:\\', 'E:\\'):
    name = ctypes.create_unicode_buffer(261); fs = ctypes.create_unicode_buffer(261)
    ser = w.DWORD(); maxc = w.DWORD(); flags = w.DWORD()
    ok = k.GetVolumeInformationW(root, name, 261, ctypes.byref(ser), ctypes.byref(maxc), ctypes.byref(flags), fs, 261)
    spc = w.DWORD(); bps = w.DWORD(); fc = w.DWORD(); tc = w.DWORD()
    k.GetDiskFreeSpaceW(root, ctypes.byref(spc), ctypes.byref(bps), ctypes.byref(fc), ctypes.byref(tc))
    f = flags.value
    print(root, fs.value, 'cluster', spc.value * bps.value, 'FILE_FILE_COMPRESSION', bool(f & 0x10),
          'SPARSE', bool(f & 0x40), 'free_GB', round(fc.value * spc.value * bps.value / 1e9, 1), 'flags', hex(f))
