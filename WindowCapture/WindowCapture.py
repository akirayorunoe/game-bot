import os
from time import sleep
from PIL import Image
import os
import pygetwindow

try:
    import dxcam
except ImportError:
    dxcam = None

class WindowCapture:
    loop_time = None
    delay = 0.3
    cut_offset = (0,0,0,0)
    window_name = ''
    w = 0
    h = 0

    def __init__(self, windowName, loop_time=None, delay=0.0, cut_offset=(0,0,0,0)):
        self.loop_time = loop_time
        self.delay = delay
        self.cut_offset = cut_offset
        self.window_name = windowName

    def _capture_dxcam(self):
        """Capture bằng dxcam (rất nhanh, chỉ khi dxcam có cài đặt)"""
        # Lấy kích thước client area (không bao gồm border + titlebar)
        # dùng pygetwindow vì win32gui không detect window GPU hoặc các Graphics API dùng GPU tốt
        window = pygetwindow.getWindowsWithTitle(self.window_name)[0]
        w,h = window.size
        self.w = w
        self.h = h
        # lấy rect
        left, top = window.topleft
        right, bottom = window.bottomright

        print(self.get_window_size())
        self.x, self.y = (left + self.cut_offset[0], top + self.cut_offset[1]), (right - self.cut_offset[2], bottom - self.cut_offset[3])
        if dxcam is None:
            return None
        camera = dxcam.create(output_color="BGR")
        frame = camera.grab(region=(*self.x, *self.y))
        return frame

    def capture(self):
        # thử dxcam nếu có
        if dxcam:
            img = self._capture_dxcam()
            if img is not None:
                return img
        return None

    def generate_image_dataset(self):
            if not os.path.exists("images"):
                os.mkdir("images")
            
            while(self.loop_time is None or self.loop_time > 0):
                img = self.capture()
                # OpenCV trả về ảnh theo định dạng BGR, còn PIL (Pillow) thì lại dùng RGB
                # Đảo kênh màu
                if img is None: raise Exception('Img error')
                im = Image.fromarray(img[..., [2, 1, 0]])
                im.save(f"./images/img_{len(os.listdir('images'))}.png")
                # Chụp 3 tấm / s
                sleep(self.delay)
                if self.loop_time is not None: self.loop_time -= 1
                
    def get_window_size(self):
        return (self.w, self.h)