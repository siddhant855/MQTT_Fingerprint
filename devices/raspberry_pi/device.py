
import json
import os
import random
import time

import paho.mqtt.client as mqtt


BROKER = os.getenv("BROKER", "mosquitto")
DEVICE_VERSION = os.getenv("DEVICE_VERSION", "v1")


def version_profile(version):
    if version == "v1":
        return 0, 2
    if version == "v2":
        return 1, 5
    return 1, 4


def broker_topic(broker, version):
    if broker == "mosquitto":
        return f"sensor/{broker}/{version}/pi"
    if broker == "emqx":
        return f"sensor/{broker}/device/{version}/pi"
    if broker == "hivemq":
        return f"sensor/{broker}/{version}/lab/pi"
    return f"sensor/unknown/{version}/pi"


qos, delay = version_profile(DEVICE_VERSION)
client_id = f"raspberry_{BROKER}_{DEVICE_VERSION}"
client = mqtt.Client(client_id)
client.connect(BROKER, 1883, 60)


while True:
    payload = {
        "state": "ON",
        "temperature": round(random.uniform(20, 30), 2),
        "humidity": round(random.uniform(40, 70), 2),
        "power": random.choice(["battery", "usb"]),
        "device_version": DEVICE_VERSION,
        "broker": BROKER,
    }
    
    if DEVICE_VERSION == "v2":
        payload["mode"] = "eco"

    topic = broker_topic(BROKER, DEVICE_VERSION)
    client.publish(topic, json.dumps(payload), qos=qos)
    print(f"RaspberryPi[{DEVICE_VERSION}] -> {BROKER} qos={qos} delay={delay}:", payload)
    time.sleep(delay)