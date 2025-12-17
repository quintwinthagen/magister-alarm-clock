import time
import logging
import sys

import paho.mqtt.client as mqtt

from os import path
from contextlib import redirect_stdout

from speech import SpeechManager

with redirect_stdout(None):
    from pygame import mixer

RPI = False
if "--rpi" in sys.argv:
    from RPi import GPIO

    RPI = True

sm = SpeechManager()
client = mqtt.Client()

def on_connect(client, userdata, flags, rc):
    print("Connected with result code " +str(rc))

def on_disconnect(client, userdata, rc):
    print("Disconnected with result code " + str(rc))


client.on_connect = on_connect
client.on_disconnect = on_disconnect
client.connect("localhost")


class EventFunction:
    def __init__(self, fn, type: str):
        self.fn = fn
        self.type = type

    def __call__(self):
        time.sleep(0.1)
        self.fn()

def fan_on() -> None:
    client.publish("mqtt/fan", payload="on")


def fan_off() -> None:
    client.publish("mqtt/fan", payload="off")


def play_alarm() -> None:
    """Play alarm"""

    mixer.init()
    mixer.music.load(path.normpath(path.join(path.dirname(__file__), "../audio-files/alarm_sound.mp3")))

    if RPI:
        GPIO.setmode(GPIO.BOARD)
        GPIO.setup(10, GPIO.IN, pull_up_down=GPIO.PUD_DOWN)
        mixer.music.play(-1)
        GPIO.wait_for_edge(10, GPIO.FALLING)
        mixer.music.stop()
    else:
        mixer.music.play()
        print("Type 'stop' to cut the alarm")
        while input() != "stop":
            pass
        mixer.music.stop()

    time.sleep(2)
    # sm.play_good_morning() #Play good morning when alarm has just stopped
    # sm.play_inspirational_quote()

alarm_function = EventFunction(play_alarm, type='Alarm')
good_morning_function = EventFunction(sm.play_good_morning, type="Good morning")
fan_on_function = EventFunction(fan_on, type="Fan on")
fan_off_function = EventFunction(fan_off, type="Fan off")
available_functions = {"Alarm": alarm_function,
                       "Good morning": good_morning_function,
                       "Fan on" : fan_on_function, 
                       "Fan off" : fan_off_function}
