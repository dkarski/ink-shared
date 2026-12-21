"""Minimal device operations used by store_shots.py. Copy to your app's scripts/ and edit."""
import os
import re
import subprocess
import time

APP = 'com.example.app.test'
ACTIVITY = 'com.example.app.MainActivity'


def adb(*args, raw=False):
    command = ['adb', '-s', os.environ['ANDROID_SERIAL'], *args]
    out = subprocess.run(command, check=True, capture_output=True, timeout=60).stdout
    return out if raw else out.decode(errors='replace')


def wake():
    adb('shell', 'input', 'keyevent', 'KEYCODE_WAKEUP')
    adb('shell', 'wm', 'dismiss-keyguard')


def reset():
    adb('shell', 'pm', 'clear', APP)


def start():
    adb('shell', 'am', 'start', '-W', '-n', f'{APP}/{ACTIVITY}')
    time.sleep(2)


def kill():
    adb('shell', 'am', 'force-stop', APP)


def tap(text):
    adb('shell', 'uiautomator', 'dump', '/sdcard/ui.xml')
    for node in re.findall(r'<node [^>]*>', adb('shell', 'cat', '/sdcard/ui.xml')):
        if f' text="{text}"' in node or f' content-desc="{text}"' in node:
            left, top, right, bottom = map(int, re.findall(r'\d+', re.search(r' bounds="([^"]*)"', node)[1]))
            adb('shell', 'input', 'tap', str((left + right) // 2), str((top + bottom) // 2))
            time.sleep(1)
            return
    raise LookupError(f'not on screen: {text}')


def shot(path):
    with open(path + '.png', 'wb') as file:
        file.write(adb('exec-out', 'screencap', '-p', raw=True))
