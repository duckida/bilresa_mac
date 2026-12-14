#!/usr/bin/python3
# -*- coding: utf-8 -*-

import paho.mqtt.client as mqtt
from dotenv import load_dotenv, dotenv_values
from os import getenv

## details from env
BASE_URL = getenv("BASE_URL")
PORT = getenv("PORT")
USERNAME = getenv("USERNAME")
PASSWORD = getenv("PASSWORD")
TOPIC = getenv("TOPIC")

## callback functions
def on_connect(mqttc, obj, flags, reason_code, properties):
    print("reason_code: " + str(reason_code))

def on_message(mqttc, obj, msg):
    print(msg.topic + " " + str(msg.qos) + " " + str(msg.payload))

def on_subscribe(mqttc, obj, mid, reason_code_list, properties):
    print("Subscribed: " + str(mid) + " " + str(reason_code_list))

def on_log(mqttc, obj, level, string):
    print(string)

client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
client.username_pw_set(username, password)

client.on_message = on_message
client.on_connect = on_connect
client.on_subscribe = on_subscribe
# Uncomment to enable debug messages
client.on_log = on_log
client.connect(BASE_URL, PORT, 60)
client.subscribe(TOPIC)

client.loop_forever()
