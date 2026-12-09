import pyautogui
import time
pyautogui.FAILSAFE = True
pyautogui.PAUSE = 1.0

pyautogui.moveTo(100, 100, duration=1)
pyautogui.moveTo(200, 200, duration=1)
pyautogui.moveTo(300, 300, duration=1)
pyautogui.moveTo(900, 700, duration=1)
# pyautogui.click(100, 100)
# pyautogui.rightClick(100, 100)
# pyautogui.leftClick(200,200)
pyautogui.scroll(1500)
pyautogui.sleep(4)
pyautogui.scroll(-1500)