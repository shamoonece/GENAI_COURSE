import pyautogui
import time
pyautogui.FAILSAFE = True
pyautogui.PAUSE = 1.0

def openTheTool(hotKey1, hotKey2, toolName):
    pyautogui.hotkey(hotKey1,hotKey2,interval=0.5)
    pyautogui.sleep(2)
    pyautogui.typewrite(toolName)
    pyautogui.sleep(2)
    pyautogui.press('enter')
    pyautogui.sleep(2)
    pyautogui.press('tab')
    pyautogui.sleep(2)
    pyautogui.press('enter')


print("Step 1: Open the chrome browser")
openTheTool('win','r','chrome')

print("Step 2: Go to Website")
pyautogui.hotkey('ctrl', 't', interval=0.5)
pyautogui.sleep(2)
pyautogui.typewrite('https://www.accuweather.com/en/in/bengaluru/204108/hourly-weather-forecast/204108', interval=0.5)
pyautogui.sleep(2)
pyautogui.press('enter')
pyautogui.sleep(2)

print("Step 3: Copy the content")
pyautogui.hotkey('ctrl','a', interval=0.5)
pyautogui.sleep(2)
pyautogui.hotkey('ctrl','c', interval=0.5)
pyautogui.sleep(2)

print("Step 4: Open the notepad")
openTheTool('win','r','notepad')
pyautogui.hotkey('ctrl', 't', interval=0.5)
pyautogui.sleep(2)

print("Step 5: Paste the content and save")
pyautogui.hotkey('ctrl', 'v', interval=0.5)
pyautogui.sleep(2)
pyautogui.hotkey('ctrl','s', interval=0.5)
pyautogui.sleep(2)
pyautogui.write(f'D:\Professional\GIT\Python\GENAI_COURSE\pyautogui\\todays_weatherDetails.txt',interval=0.5)
pyautogui.sleep(2)
pyautogui.press('enter')
pyautogui.sleep(2)