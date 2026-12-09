import pyautogui
import time
from datetime import datetime, date
pyautogui.FAILSAFE = True
pyautogui.PAUSE = 1.0

def openTheTool(hotKey1, hotKey2, toolName):
    pyautogui.hotkey(hotKey1,hotKey2,interval=0.1)
    pyautogui.sleep(1)
    pyautogui.typewrite(toolName)
    pyautogui.sleep(1)
    pyautogui.press('enter')
    pyautogui.sleep(1)
    pyautogui.press('tab')
    pyautogui.sleep(1)
    pyautogui.press('enter')
    pyautogui.sleep(1)
    pyautogui.hotkey('ctrl','t')
    pyautogui.sleep(1)

print("Step 1: Open chrome browser and navigate to stock price site")
openTheTool('win','r','chrome')
pyautogui.write('https://www.bseindia.com/markets', interval=0.1)
pyautogui.sleep(1)
pyautogui.press('enter')
pyautogui.sleep(2)


print("step 2: Copy the important piece of information")
pyautogui.moveTo(1000,600, duration=0.5)
pyautogui.sleep(1)
pyautogui.dragTo(1750,1020,duration=0.5)
pyautogui.sleep(1)
pyautogui.hotkey('ctrl', 'c')
pyautogui.sleep(1)


print("Step 3: Open Microsoft Excel")
pyautogui.press('win',interval=0.5)
pyautogui.sleep(1)
pyautogui.typewrite('excel')
pyautogui.sleep(2)
pyautogui.press('enter')
pyautogui.sleep(2)
pyautogui.press('enter')
pyautogui.sleep(2)

print("Step 4: Paste the contents in excel")
now = date.today()
pyautogui.sleep(2)
pyautogui.write(str(now))
pyautogui.sleep(2)
pyautogui.press('right', interval=0.5)
pyautogui.press('right', interval=0.5)
pyautogui.press('right', interval=0.5)
pyautogui.typewrite("Today's Stock Details")
pyautogui.press('enter')
pyautogui.press('left', interval=0.5)
pyautogui.press('left', interval=0.5)
pyautogui.press('left', interval=0.5)
pyautogui.sleep(2)
pyautogui.hotkey('ctrl', 'v',interval=0.5)
pyautogui.sleep(2)


print("Step 5: Save the excel file")
pyautogui.press('f12')
pyautogui.sleep(1)
pyautogui.write(f"D:\Professional\GIT\Python\GENAI_COURSE\pyautogui\daily_report_{now}.xlsx", interval=0.3)
pyautogui.sleep(1)
pyautogui.press('enter')
pyautogui.sleep(1)


print("Step 6: Take the screenshot")
screenshot = pyautogui.screenshot()
pyautogui.sleep(1)
screenshot.save(f'D:\Professional\GIT\Python\GENAI_COURSE\pyautogui\daily_report_{now}.png')
pyautogui.sleep(1)