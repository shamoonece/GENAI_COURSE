import pyautogui
import pyscreeze
import time
# pyautogui.sleep(3)
# pyautogui.typewrite("Assalamu Alaikum", interval=0.2)
 
# #hot keys
# pyautogui.sleep(2)
# pyautogui.hotkey('ctrl', 'a')

#single press
# pyautogui.sleep(2)
# pyautogui.press('enter')
# pyautogui.sleep(2)
# pyautogui.press('tab')
# pyautogui.sleep(2)
# pyautogui.press('esc')

#holding down keys
# pyautogui.sleep(2)
# pyautogui.keyDown('shift')
# pyautogui.typewrite('assalamu alaikum')
# pyautogui.keyUp('shift')
# pyautogui.sleep(2)
# pyautogui.press('enter')
# pyautogui.typewrite('assalamu alaikum')

screenshot = pyautogui.screenshot()
screenshot.save("final.png")

