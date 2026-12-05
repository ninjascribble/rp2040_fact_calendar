# SPDX-FileCopyrightText: 2017 Scott Shawcroft, written for Adafruit Industries
# SPDX-FileCopyrightText: Copyright (c) 2023 Jose D. Montoya
#
# SPDX-License-Identifier: Unlicense

'''Simple test for the Adafruit 2.13" Tri-Color eInk Display
with the Feather RP2040 ThinkInk'''

import alarm
import time
import board
import displayio
import fourwire
import busio
import adafruit_ssd1683
import terminalio
import os
import struct
import microcontroller
from adafruit_display_text import label

displayio.release_displays()

# Pack format: Year (H=2 bytes), Month (B=1), Day (B=1), Fact Index (H=2) -> 6 bytes total
NVM_FORMAT = "HBB"
NVM_SIZE = struct.calcsize(NVM_FORMAT)

# this pinout is for the Feather RP2040 ThinkInk
spi = busio.SPI(board.EPD_SCK, MOSI=board.EPD_MOSI, MISO=None)
epd_cs = board.EPD_CS
epd_dc = board.EPD_DC
epd_reset = board.EPD_RESET
epd_busy = board.EPD_BUSY
display_bus = fourwire.FourWire(
    spi, command=epd_dc, chip_select=epd_cs, reset=epd_reset, baudrate=1000000
)

foo = displayio.OnDiskBitmap("/display-ruler.bmp")
bar = displayio.OnDiskBitmap("/astrographix_visuals-explosion-1497200_400.bmp")
display = adafruit_ssd1683.SSD1683(
    display_bus,
    width=400,
    height=300,
    highlight_color=0xFF0000,
    busy_pin=epd_busy,
    rotation=0,
    seconds_per_frame=5,
)

def saveDate(year: int, month: int, day: int):
    microcontroller.nvm[0:NVM_SIZE] = struct.pack(NVM_FORMAT, year, month, day)

def getDate():
    year, month, day = struct.unpack(NVM_FORMAT, microcontroller.nvm[0:NVM_SIZE])

    if os.getenv("USE_DEFAULT_STATE", 0) == 1 or year == 0xFFFF:
        year = os.getenv("DEFAULT_YEAR", 1970)
        month = os.getenv("DEFAULT_MONTH", 1)
        day = os.getenv("DEFAULT_DAY", 1)

    return year, month, day

def updateDisplay():
    global display

    cycle = alarm.sleep_memory[0]

    if cycle == None:
        cycle = 0

    g = displayio.Group()
    pic = foo if cycle % 2 == 0 else bar
    t = displayio.TileGrid(pic, pixel_shader=pic.pixel_shader)
    g.append(t)

    year, month, day = getDate()
    text = f"{year}-{month}-{day}"
    font = terminalio.FONT
    color = 0x000000
    text_area = label.Label(font, text=text, color=color)
    text_area.x = 100
    text_area.y = 80
    g.append(text_area)

    display.root_group = g
    display.refresh()
    alarm.sleep_memory[0] = cycle + 1

    saveDate(int(year), int(month), int(day) + 1)

def goToSleep():
    # time alarm is expensive, so use a pin alarm and pushbutton instead
    # wake_alarm = alarm.time.TimeAlarm(monotonic_time=time.monotonic() + 20)
    wake_alarm = alarm.pin.PinAlarm(pin=board.D24, value=False, pull=True)
    alarm.exit_and_deep_sleep_until_alarms(wake_alarm)

while True:
    if display.busy == False:
        updateDisplay()
        goToSleep()
