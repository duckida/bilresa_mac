# BILRESA Mac control
A Python app to control your Mac (or other computer) through an IKEA BILRESA scrolling remote. Each action of the remote maps to a key stroke or combination!

[▶️ video demo](https://drive.google.com/file/d/1xPbkFSowf4MyHYagfvgn8vnWM4QSFKjV/view?usp=sharing)

<img width="200" height="200" alt="image" src="https://github.com/user-attachments/assets/90e27d87-28fd-4cc1-b40d-dee176ec3f62" /><img width="298" height="200" alt="image" src="https://github.com/user-attachments/assets/32b877cb-2069-4650-b29b-79aaf31e027b" />


## how it works?
The Mac acts as an MQTT client which connects to Zigbee2MQTT (running on a Raspberry Pi / Home Assistant server with a Zigbee dongle) and polls for events from the remote. When it receives an event, it looks up the corresponding keys to press, and triggers them. This allows things such as the volume, scrolling, or clipboard to be controlled. 

You can choose what keys each action triggers using the GUI, which saves settings to a JSON file in the project directory.

## configuration
<img width="551" height="249" alt="Screenshot 2026-12-16 at 8 36 16 PM" src="https://github.com/user-attachments/assets/b87b378b-ce51-41a3-885d-5e14b167142a" />

The app UI (written in Toga) lets you type a key combination and assign it to an action by clicking one of the buttons.

## requirements
* Python installed (ideally using `uv`)
* Zigbee2MQTT server connected to MQTT broker
* Username/password for MQTT broker and URL/port (fill in .env)
* IKEA BILRESA scrolling remote paired with Zigbee2MQTT

## learning and ai use
This was my first time using the `pynput`, `paho-mqtt`, and `toga` libraries for input, MQTT connection, and GUI, so I learned a lot through this project!
AI was used to write small parts of the code such as converting Key entities to strings and vice-versa, but not used for the majority of the project.
