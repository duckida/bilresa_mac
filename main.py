#!/usr/bin/python3
# -*- coding: utf-8 -*-

import paho.mqtt.client as mqtt
from dotenv import load_dotenv
from os import getenv
import json
import toga
from toga import keys
from toga.constants import COLUMN, LEFT, RIGHT, ROW
from toga.style.pack import Pack
from pynput.keyboard import Key, Controller, Listener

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
listener = Listener()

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

    if data['action'] == "on_double" or data['action'] == "off_double": # button clicked
        print("button double clicked")
        press_key(Key.media_next)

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
class ConfigApp(toga.App):
    def startup(self):
        box = toga.Box(style=Pack(direction=COLUMN, gap=10, margin=10))

        self.label_text = "Type a key shortcut"
        self.label = toga.Label(self.label_text, text_align=LEFT)
        box.add(self.label)

        button = toga.Button("Hello world", on_press=self.set_value)
        box.add(button)

        self.main_window = toga.MainWindow(title=self.formal_name)
        self.main_window.content = box
        self.main_window.show()

    def update_label(self, new_text):
            if self.loop is not None:
                self.loop.call_soon_threadsafe(setattr, self.label, "text", new_text)
            else:
                self.label.text = new_text

    def set_value(self, widget):
        pass

# keyboard and APP
app = ConfigApp("BILRESA control", "com.duckida.bilresa")

keys_pressed = []

def on_press(key):
    if not key in keys_pressed: keys_pressed.append(key) # make sure it's not already there
    print(keys_pressed)
    app.update_label(str(keys_pressed))

def on_release(key):
    pass
#    keys_pressed.remove(key)
#    app.update_label(str(keys_pressed))

def main():
    global app, listener
    ## start mqtt functions
    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    client.username_pw_set(MQTT_USERNAME, MQTT_PASSWORD)

    client.on_message = on_message
    client.on_connect = on_connect
    client.on_subscribe = on_subscribe

    client.connect(MQTT_BASE_URL, MQTT_PORT, 60)
    client.subscribe(MQTT_TOPIC)

    client.loop_start()

    listener = Listener(on_press=on_press, on_release=on_release)
    listener.start()

    app.main_loop()

if __name__ == "__main__":
    main()
