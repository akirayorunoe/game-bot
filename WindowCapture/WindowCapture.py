import cv2
import win32gui, win32process, psutil
import numpy as np
import os
from time import sleep
from PIL import Image
import numpy as np
import mss
import os
import pyautogui

try:
    import dxcam
except ImportError:
    dxcam = None

class WindowCapture:
    hwnd = None
    w = 0
    h = 0
    loop_time = None
    delay = 0.3

    def __init__(self, windowName, loop_time=None, delay=0.0, cut_offset=(0,0,0,0)):
        self.hwnd = win32gui.FindWindow(None, windowName)
        self.loop_time = loop_time
        self.delay = delay

        if not self.hwnd:
            raise Exception(f"Window not found: {windowName}")

        # Lấy kích thước client area (không bao gồm border + titlebar)
        left, top, right, bottom = win32gui.GetWindowRect(self.hwnd)
        print(left, top, right, bottom)
        self.w = right - left - (cut_offset[0] + cut_offset[2])
        self.h = bottom - top - (cut_offset[1]) - cut_offset[3]

        # Tính offset (vị trí client so với screen)
        client_point = win32gui.ClientToScreen(self.hwnd, (0, 0 + (cut_offset[1]) - cut_offset[3]))
        print(left, top, right, bottom)
        self.x, self.y = client_point

    def _capture_mss(self):
        """Universal screen capture bằng MSS (phải hiển thị cửa sổ, không chạy minimize)"""
        with mss.mss() as sct:
            monitor = {"top": self.y, "left": self.x, "width": self.w, "height": self.h}
            img = np.array(sct.grab(monitor))
            return img[..., :3]

    def _capture_dxcam(self):
        """Capture bằng dxcam (rất nhanh, chỉ khi dxcam có cài đặt)"""
        if dxcam is None:
            return None
        camera = dxcam.create(output_color="BGR")
        frame = camera.grab()
        return frame

    def capture(self):
        """Auto chọn backend hợp lý"""
        # thử PrintWindow trước (để hỗ trợ minimize)
        img = self.get_screenshot()
        if img is not None and not self._is_black(img):
            return img
        print('dxcam')
        # thử dxcam nếu có
        if dxcam:
            img = self._capture_dxcam()
            if img is not None:
                return img
        print('mss')
        # fallback mss
        return self._capture_mss()

    def detect_engine(self):
        """Phát hiện engine dựa vào DLL loaded + thử capture"""
        _, pid = win32process.GetWindowThreadProcessId(self.hwnd)
        try:
            proc = psutil.Process(pid)
            dlls = [os.path.basename(m.path).lower()
                    for m in proc.memory_maps() if m.path]

            if "d3d11.dll" in dlls or "d3d12.dll" in dlls:
                return "directx"
            if "opengl32.dll" in dlls:
                return "opengl"
            if "vulkan-1.dll" in dlls:
                return "vulkan"
        except Exception:
            pass

        # thử capture bằng PrintWindow
        img = self.get_screenshot()
        if img is None or self._is_black(img):
            return "gpu"
        return "gdi"

    def _is_black(self, img, threshold=5):
        """Check nếu ảnh toàn đen (fail capture)"""
        return np.mean(img) < threshold

    def get_screenshot(self):
        try:
            # Chụp toàn màn hình và crop vùng cửa sổ
            screenshot = pyautogui.screenshot(region=(self.x, self.y, self.w, self.h))

            # Chuyển sang numpy array (RGB -> BGR cho OpenCV)
            img = np.array(screenshot)
            img = cv2.cvtColor(img, cv2.COLOR_RGB2BGR)

            return img
        except Exception as e:
            print("Screenshot error:", e)
            return None

    def generate_image_dataset(self):
            if not os.path.exists("images"):
                os.mkdir("images")
            
            while(self.loop_time is None or self.loop_time > 0):
                img = self.capture()
                # OpenCV trả về ảnh theo định dạng BGR, còn PIL (Pillow) thì lại dùng RGB
                # Đảo kênh màu
                im = Image.fromarray(img[..., [2, 1, 0]])
                im.save(f"./images/img_{len(os.listdir('images'))}.png")
                # Chụp 3 tấm / s
                sleep(self.delay)
                if self.loop_time is not None: self.loop_time -= 1
                
    def get_window_size(self):
        return (self.w, self.h)