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
# create config file if it doesn't exist
with open("config.json", "a") as file:
    pass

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

    with open("config.json", "r") as f:
        settings = json.load(f) # load the settings file

    if data['action'] == "on" or data['action'] == "off": # button clicked
        print("button clicked")
        for key in settings["click"]:
            press_key(key)

    if data['action'] == "on_double" or data['action'] == "off_double": # button clicked
        print("button double clicked")
        for key in settings["doubleclick"]:
            press_key(key)

    elif data['action'] == "brightness_move_to_level": # dial turned
        if prev_dial_value == -1: # not yet initialized the starting value
            pass

        elif prev_dial_value < data['action_level']: # value went up
            print("dial went up")
            for key in settings["right"]:
                press_key(key)


        elif prev_dial_value > data['action_level']: # value went down
            print("dial went down")
            for key in settings["left"]:
                press_key(key)

        prev_dial_value = data['action_level']

# this is called when the topic is subscribed to
def on_subscribe(mqttc, obj, mid, reason_code_list, properties):
    print("Subscribed: " + str(mid) + " " + str(reason_code_list))

## gui layout
class ConfigApp(toga.App):
    def setup_buttons(self):
        grid = toga.Box(
            style=Pack(direction=ROW, gap=10, margin=10)
        )

        label = toga.Label("Set as", text_align=LEFT)
        self.btn1 = toga.Button("left turn", on_press=self.set_action)
        self.btn2 = toga.Button("right turn", on_press=self.set_action)
        self.btn3 = toga.Button("click", on_press=self.set_action)
        self.btn4 = toga.Button("double click", on_press=self.set_action)

        grid.add(label, self.btn1, self.btn2, self.btn3, self.btn4)

        return grid

    def startup(self):
        self.keys_pressed = []

        box = toga.Box(style=Pack(direction=COLUMN, gap=10, margin=10))

        keys_box = toga.Box(style=Pack(direction=ROW, gap=10, margin=10))

        self.label_text = "Type a key shortcut"
        self.label = toga.Label(self.label_text, text_align=LEFT)

        clear_button = toga.Button("clear", on_press=self.clear_pressed)
        keys_box.add(self.label, clear_button)

        button_box = self.setup_buttons()

        box.add(keys_box, button_box)

        self.main_window = toga.MainWindow(title=self.formal_name)
        self.main_window.content = box
        self.main_window.show()

    def update_label(self):
        # make a list of the friendly names
        keys_display_list = []
        keys_display_text = ""
        for key in self.keys_pressed:
            if hasattr(key, "name"):
                keys_display_list.append(key.name)
            elif hasattr(key, "char"):
                keys_display_list.append(key.char)

        # order them so modifiers are first:
        keys_display_list.sort(key=len, reverse=True)

        # make them into a nice text
        for key in keys_display_list:
            if len(keys_display_text) > 0: keys_display_text += "+"
            keys_display_text += key

        if self.loop is not None:
            self.loop.call_soon_threadsafe(setattr, self.label, "text", f"Keys: {str(keys_display_text)}")
        else:
            self.label.text = f"Keys: {str(keys_display_text)}"

    def set_action(self, widget):
        with open("config.json", "r") as f:
            settings = json.load(f) # load the settings file

        if widget.text == "left turn":
            settings["left"] = self.keys_pressed
        elif widget.text == "right turn":
            settings["right"] = self.keys_pressed
        elif widget.text == "click":
            settings["click"] = self.keys_pressed
        elif widget.text == "double click":
            settings["doubleclick"] = self.keys_pressed

        json_str = json.dumps(settings, indent=4)
        with open("config.json", "w") as file:
            file.write(json_str)

        self.keys_pressed = []
        self.update_label()


    def clear_pressed(self, widget):
        self.keys_pressed = []
        self.update_label()

# keyboard and APP
app = ConfigApp("BILRESA control", "com.duckida.bilresa")

# key input handlers
def on_press(key):
    if not key in app.keys_pressed: app.keys_pressed.append(key) # make sure it's not already there
    app.update_label()
    print(app.keys_pressed)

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
