#!/usr/bin/python3
# -*- coding: utf-8 -*-

import paho.mqtt.client as mqtt
from dotenv import load_dotenv
from os import getenv
import json

## details from env
load_dotenv()

MQTT_BASE_URL = getenv("MQTT_BASE_URL")
MQTT_PORT = int(getenv("MQTT_PORT"))
MQTT_USERNAME = getenv("MQTT_USERNAME")
MQTT_PASSWORD = getenv("MQTT_PASSWORD")
MQTT_TOPIC = getenv("MQTT_TOPIC")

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
    elif data['action'] == "brightness_move_to_level": # dial turned
        if prev_dial_value == -1: # not yet initialized the starting value
            pass

        elif prev_dial_value < data['action_level']: # value went up
            print("dial went up")

        elif prev_dial_value > data['action_level']: # value went down
            print("dial went down")

        prev_dial_value = data['action_level']

# this is called when the topic is subscribed to
def on_subscribe(mqttc, obj, mid, reason_code_list, properties):
    print("Subscribed: " + str(mid) + " " + str(reason_code_list))

client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
client.username_pw_set(MQTT_USERNAME, MQTT_PASSWORD)

client.on_message = on_message
client.on_connect = on_connect
client.on_subscribe = on_subscribe

client.connect(MQTT_BASE_URL, MQTT_PORT, 60)
client.subscribe(MQTT_TOPIC)

client.loop_forever()
