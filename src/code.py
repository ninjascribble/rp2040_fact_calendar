import alarm
import board
import displayio
import fourwire
import busio
import adafruit_ssd1683
import os
import random
import struct
import microcontroller
from adafruit_display_text import bitmap_label, wrap_text_to_pixels
from adafruit_datetime import date
from font_raleway_black_36 import FONT as RALEWAY_BLACK_36
from font_raleway_bold_18 import FONT as RALEWAY_BOLD_18
from font_league_spartan_black_24 import FONT as LEAGUE_SPARTAN_BLACK_24
from font_league_spartan_black_48 import FONT as LEAGUE_SPARTAN_BLACK_48

displayio.release_displays()

# Pack format: Year (H=2 bytes), Month (B=1), Day (B=1), Fact Index (H=2) -> 6 bytes total
NVM_FORMAT = "HBB"
NVM_SIZE = struct.calcsize(NVM_FORMAT)

MONTHS = {
    1: "JAN",
    2: "FEB",
    3: "MAR",
    4: "APR",
    5: "MAY",
    6: "JUN",
    7: "JUL",
    8: "AUG",
    9: "SEP",
    10: "OCT",
    11: "NOV",
    12: "DEC",
}

WEEKDAYS = {
    0: "MON",
    1: "TUE",
    2: "WED",
    3: "THU",
    4: "FRI",
    5: "SAT",
    6: "SUN",
}

# this pinout is for the Feather RP2040 ThinkInk
spi = busio.SPI(board.EPD_SCK, MOSI=board.EPD_MOSI, MISO=None)
epd_cs = board.EPD_CS
epd_dc = board.EPD_DC
epd_reset = board.EPD_RESET
epd_busy = board.EPD_BUSY
display_bus = fourwire.FourWire(
    spi, command=epd_dc, chip_select=epd_cs, reset=epd_reset, baudrate=1000000
)

background = displayio.OnDiskBitmap("/background.bmp")
display = adafruit_ssd1683.SSD1683(
    display_bus,
    width=400,
    height=300,
    highlight_color=0xFF0000,
    busy_pin=epd_busy,
    rotation=0,
    seconds_per_frame=60,
)

def saveDate(date):
    microcontroller.nvm[0:NVM_SIZE] = struct.pack(NVM_FORMAT, date.year, date.month, date.day)

def getDate():
    year, month, day = struct.unpack(NVM_FORMAT, microcontroller.nvm[0:NVM_SIZE])

    if int(os.getenv("USE_DEFAULT_STATE", 0)) == 1 or year == 0xFFFF:
        year = int(os.getenv("DEFAULT_YEAR", 1970))
        month = int(os.getenv("DEFAULT_MONTH", 1))
        day = int(os.getenv("DEFAULT_DAY", 1))

    return date(year, month, day)

def getFact():
    index = random.randint(0, 1690)
    x = 0
    with open("facts.txt", "r") as f:
        while x < index:
            f.readline()
            x += 1
        return f.readline()

def updateDisplay():
    global display

    g = displayio.Group()
    date = getDate()
    year = date.year
    month = date.month
    day = date.day
    weekday = date.weekday()

    t = displayio.TileGrid(background, pixel_shader=background.pixel_shader)
    g.append(t)

    txtDay = bitmap_label.Label(RALEWAY_BLACK_36, text=f"{WEEKDAYS[weekday]}", color=0x000000)
    txtDay.anchor_point = (.5, 1)
    txtDay.anchored_position = (42, 10)
    g.append(txtDay)

    txtDate = bitmap_label.Label(LEAGUE_SPARTAN_BLACK_48, text=f"{day}", color=0x000000)
    txtDate.anchor_point = (.5, 1)
    txtDate.anchored_position = (42, 57)
    g.append(txtDate)

    txtMonth = bitmap_label.Label(RALEWAY_BLACK_36, text=f"{MONTHS[month]}", color=0x000000)
    txtMonth.anchor_point = (.5, 1)
    txtMonth.anchored_position = (42, 195)
    g.append(txtMonth)

    txtYear = bitmap_label.Label(LEAGUE_SPARTAN_BLACK_24, text=f"{year}", color=0x000000)
    txtYear.anchor_point = (.5, 1)
    txtYear.anchored_position = (42, 270)
    g.append(txtYear)

    fact = getFact()
    lines = wrap_text_to_pixels(fact, 280, RALEWAY_BOLD_18)
    text = "\n".join(lines)

    txtFact = bitmap_label.Label(RALEWAY_BOLD_18, text=text, color=0x000000, line_spacing=0.9)
    txtFact.anchor_point = (0, .5)
    txtFact.anchored_position = (100, 140)
    g.append(txtFact)

    display.root_group = g
    display.refresh()

    tomorrow = date.fromordinal(date.toordinal() + 1)
    saveDate(tomorrow)

def goToSleep():
    # time alarm is expensive, so use a pin alarm and pushbutton instead
    # wake_alarm = alarm.time.TimeAlarm(monotonic_time=time.monotonic() + 20)
    wake_alarm = alarm.pin.PinAlarm(pin=board.D24, value=False, pull=True)
    alarm.exit_and_deep_sleep_until_alarms(wake_alarm)

while True:
    if display.busy == False:
        updateDisplay()
        goToSleep()
