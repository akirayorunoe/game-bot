from WindowCapture import WindowCapture

window_name = "Umamusume"
#NoxPlayer(1) Arknight cut_offset=(8,40,40,3)   ok
#EXILIUM cut_offset=(8,32,8,15)                 ok
#Wuthering Waves cut_offset=(8,32,8,20)         ok
#Umamusume  cut_offset=(8,32,8,15)              ok

wincap = WindowCapture(window_name, delay=1, cut_offset=(8,32,8,15))
wincap.generate_image_dataset()
