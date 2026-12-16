"""Quay màn hình thật (Windows): mở một cửa sổ console riêng, chạy demo trong đó, chỉ chụp vùng cửa sổ đó.

Cách làm: Pillow ImageGrab chụp bbox của cửa sổ ~6 khung/giây, OpenCV ghép thành MP4.
Chỉ chụp đúng cửa sổ demo (không chụp cả desktop) để không lộ nội dung riêng tư.
Dùng:  python submission/record_demo.py submission/demo_steps.ps1 submission/demo_screen_recording.mp4
"""
import ctypes, subprocess, sys, time, winreg
from ctypes import wintypes
import cv2, numpy as np
from PIL import ImageGrab

TITLE, FPS = "LASTDANCE_DEMO", 6
ctypes.windll.user32.SetProcessDPIAware()
u = ctypes.windll.user32
steps, out = sys.argv[1], sys.argv[2]

key = winreg.CreateKey(winreg.HKEY_CURRENT_USER, r"Console\\" + TITLE)  # cấu hình riêng cho cửa sổ này
for name, val in (("FontSize", 0x00160000), ("FontFamily", 54), ("FontWeight", 400), ("WindowSize", (30 << 16) | 100),
                  ("ScreenBufferSize", (300 << 16) | 100), ("WindowPosition", (30 << 16) | 30)):
    winreg.SetValueEx(key, name, 0, winreg.REG_DWORD, val)
winreg.SetValueEx(key, "FaceName", 0, winreg.REG_SZ, "Consolas")
proc = subprocess.Popen(["conhost.exe", "powershell.exe", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", steps])

hwnd = 0
for _ in range(60):
    hwnd = u.FindWindowW(None, TITLE)
    if hwnd: break
    time.sleep(0.25)
if not hwnd:
    proc.kill(); sys.exit("không tìm thấy cửa sổ demo")
u.SetWindowPos(hwnd, -1, 0, 0, 0, 0, 0x0001 | 0x0002)  # HWND_TOPMOST, giữ vị trí và kích thước
u.SetForegroundWindow(hwnd)
time.sleep(1)

def rect():
    r = wintypes.RECT(); u.GetWindowRect(hwnd, ctypes.byref(r)); return r.left, r.top, r.right, r.bottom

l, t, r, b = rect()
BX, BY = 8, 10  # bỏ viền bóng đổ của cửa sổ Windows (nơi lộ pixel desktop phía sau)
size = ((r - l - 2 * BX) // 2 * 2, (b - t - BY) // 2 * 2)
vw = cv2.VideoWriter(out, cv2.VideoWriter_fourcc(*"mp4v"), FPS, size)
n, t0 = 0, time.time()
while proc.poll() is None and u.IsWindow(hwnd):
    shot = np.array(ImageGrab.grab(bbox=rect(), all_screens=True).convert("RGB"))
    shot = shot[:shot.shape[0] - BY, BX:shot.shape[1] - BX]
    frame = cv2.cvtColor(cv2.resize(shot, size), cv2.COLOR_RGB2BGR)
    due = int((time.time() - t0) * FPS) + 1          # giữ đúng tốc độ thật: bù khung nếu chụp chậm
    while n < due:
        vw.write(frame); n += 1
    time.sleep(max(0, t0 + n / FPS - time.time()) * 0.5)
vw.release()
try: winreg.DeleteKey(winreg.HKEY_CURRENT_USER, r"Console\\" + TITLE)
except OSError: pass
print(f"frames={n} size={size} wall={time.time() - t0:.1f}s")
