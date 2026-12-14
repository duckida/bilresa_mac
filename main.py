#!/usr/bin/python3
# -*- coding: utf-8 -*-

import paho.mqtt.client as mqtt
from dotenv import load_dotenv
from os import getenv
import json
import toga
from toga.constants import COLUMN, LEFT, RIGHT, ROW
from toga.style.pack import Pack
from pynput.keyboard import Key, Controller

## init variables
app = None

## details from env
load_dotenv()

MQTT_BASE_URL = getenv("MQTT_BASE_URL")
MQTT_PORT = int(getenv("MQTT_PORT"))
MQTT_USERNAME = getenv("MQTT_USERNAME")
MQTT_PASSWORD = getenv("MQTT_PASSWORD")
MQTT_TOPIC = getenv("MQTT_TOPIC")

## keyboard control function
keyboard = Controller()

def press_key(key):
    keyboard.press(key)
    keyboard.release(key)


## callback functions
# this is called when connected
def on_connect(mqttc, obj, flags, reason_code, properties):
    print("reason_code: " + str(reason_code))

prev_dial_value = -1
# this is called when a message comes from the device
def on_message(mqttc, obj, msg):
    global prev_dial_value

    data = json.loads(msg.payload)
    print(data)

    if data['action'] == "on" or data['action'] == "off": # button clicked
        print("button clicked")
        press_key(Key.media_play_pause)

    elif data['action'] == "brightness_move_to_level": # dial turned
        if prev_dial_value == -1: # not yet initialized the starting value
            pass

        elif prev_dial_value < data['action_level']: # value went up
            print("dial went up")
            press_key(Key.media_volume_up)

        elif prev_dial_value > data['action_level']: # value went down
            print("dial went down")
            press_key(Key.media_volume_down)

        prev_dial_value = data['action_level']

# this is called when the topic is subscribed to
def on_subscribe(mqttc, obj, mid, reason_code_list, properties):
    print("Subscribed: " + str(mid) + " " + str(reason_code_list))

## gui layout
def button_handler(widget):
    print("hello")

def build(app):
    box = toga.Box(style=Pack(direction=COLUMN, gap=10, margin=10))

    up_box = toga.Box()
    click_box = toga.Box()
    down_box = toga.Box()

    up_action = toga.TextInput()
    click_action = toga.TextInput()
    down_action = toga.TextInput()

    for item in [up_action, click_action, down_action]:
        item.style.margin = 50
        item.style.flex = 1

    button = toga.Button("Hello world", on_press=button_handler)
    button.style.margin = 50
    button.style.flex = 1

    up_box.add(up_action)
    click_box.add(click_action)
    down_box.add(down_action)

    for unit_box in [up_box, click_box, down_box]:
        unit_box.style.update(direction=ROW, margin=10, gap=10)
        box.add(unit_box)

    return box

def main():
    global app
    ## start mqtt functions
    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    client.username_pw_set(MQTT_USERNAME, MQTT_PASSWORD)

    client.on_message = on_message
    client.on_connect = on_connect
    client.on_subscribe = on_subscribe

    client.connect(MQTT_BASE_URL, MQTT_PORT, 60)
    client.subscribe(MQTT_TOPIC)

    client.loop_start()

    app = toga.App("BILRESA control", "com.duckida.bilresa", startup=build)
    app.main_loop()

if __name__ == "__main__":
    main()
