p = r'C:\Users\Betovenz\Downloads\DropClip_V5_ป้ายยาแรง__ใบนี้ต้อง.mp4'
with open(p, 'r', encoding='latin1') as fp:
    txt = fp.read(100)
    print('First 100 chars:', repr(txt))
