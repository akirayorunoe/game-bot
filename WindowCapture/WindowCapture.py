import win32gui, win32con, win32ui
import numpy as np
import os
from time import sleep
from PIL import Image

class WindowCapture:
    hwnd = None
    w = 0
    h = 0

    def __init__(self, windowName):
        self.hwnd = win32gui.FindWindow(None,windowName)
        if not self.hwnd:
            raise Exception(f'Window not found: {windowName}')
        
        # Trả về (left, top, right, bottom) pixel trên màn hình.
        window_rect = win32gui.GetWindowRect(self.hwnd)
        self.w = window_rect[2] - window_rect[0]
        self.h = window_rect[3] - window_rect[1]

        border_pixels = 8
        titlebar_pixels = 30
        self.w = self.w - (border_pixels * 2)
        self.h = self.h - titlebar_pixels - border_pixels
        self.cropped_x = border_pixels
        self.cropped_y = titlebar_pixels

    def get_screenshot(self):
        # compute client offset reliably
        win_left, win_top, _, _ = win32gui.GetWindowRect(self.hwnd)
        client_left, client_top = win32gui.ClientToScreen(self.hwnd, (0, 0))
        cropped_x = client_left - win_left
        cropped_y = client_top - win_top

        wDC = None; dcObj = None; cDC = None; dataBitMap = None
        try:
            wDC = win32gui.GetWindowDC(self.hwnd)
            dcObj = win32ui.CreateDCFromHandle(wDC)
            cDC = dcObj.CreateCompatibleDC()
            dataBitMap = win32ui.CreateBitmap()
            dataBitMap.CreateCompatibleBitmap(dcObj, self.w, self.h)
            cDC.SelectObject(dataBitMap)

            cDC.BitBlt((0, 0), (self.w, self.h), dcObj, (cropped_x, cropped_y), win32con.SRCCOPY)

            signedBits = dataBitMap.GetBitmapBits(True)
            img = np.frombuffer(signedBits, dtype=np.uint8)
            img = img.reshape((self.h, self.w, 4))

            # sometimes alpha channel present; drop it
            img = img[..., :3]

            # If colors look swapped in PIL, remember it's BGR (OpenCV uses BGR).
            img = np.ascontiguousarray(img)
            return img

        finally:
            # safe cleanup (ignore errors)
            try:
                if dcObj: dcObj.DeleteDC()
                if cDC: cDC.DeleteDC()
            except Exception:
                pass
            if wDC:
                try: win32gui.ReleaseDC(self.hwnd, wDC)
                except Exception: pass
            if dataBitMap:
                try: win32gui.DeleteObject(dataBitMap.GetHandle())
                except Exception: pass

    def generate_image_dataset(self):
            if not os.path.exists("images"):
                os.mkdir("images")
            while(True):
                img = self.get_screenshot()
                # OpenCV trả về ảnh theo định dạng BGR, còn PIL (Pillow) thì lại dùng RGB
                # Đảo kênh màu
                im = Image.fromarray(img[..., [2, 1, 0]])
                im.save(f"./images/img_{len(os.listdir('images'))}.jpg")
                # Chụp 3 tấm / s
                sleep(0.3)
                
    def get_window_size(self):
        return (self.w, self.h)