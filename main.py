from WindowCapture import WindowCapture

window_name = "Wuthering Waves"
#NoxPlayer(1) Arknight cut_offset=(8,40,35,0) ok
#EXILIUM cut_offset=(8,25,8,20)                ok
#Wuthering Waves fullscreen                    ok
#Umamusume  cut_offset=(8,25,8,20)              ok

wincap = WindowCapture(window_name, delay=1, cut_offset=(8,25,8,20))
print("Engine detect:", wincap.detect_engine())
wincap.generate_image_dataset()
