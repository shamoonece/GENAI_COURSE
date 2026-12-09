import requests
import time
import webbrowser

# print("Assalamu Alaikum")
# time.sleep(10)
# print("Wa Alaikum Assalam")
# webbrowser.open("https://www.google.com")

output = requests.get("https://www.google.com")
print(output)