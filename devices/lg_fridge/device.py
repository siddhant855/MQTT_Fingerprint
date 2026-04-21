
import json
import os
import random
import time

import paho.mqtt.client as mqtt


BROKER = os.getenv("BROKER", "hivemq")
DEVICE_VERSION = os.getenv("DEVICE_VERSION", "v1")

def version_profile(version):
    if version == "v1":
        return 0, 2
    if version == "v2":
        return 1, 5
    return 1, 4


def broker_topic(broker, version):
    if broker == "mosquitto":
        return f"lg/{broker}/{version}/fridge/status"
    if broker == "emqx":
        return f"lg/{broker}/device/{version}/fridge/status"
    if broker == "hivemq":
        return f"lg/{broker}/{version}/kitchen/fridge/status"
    return f"lg/unknown/{version}/fridge/status"


qos, delay = version_profile(DEVICE_VERSION)
client_id = f"lg_{BROKER}_{DEVICE_VERSION}"
client = mqtt.Client(client_id)
client.connect(BROKER, 1883, 60)

while True:
    payload = {
        "state": "ON",
        "temp": random.randint(2, 8),
        "door": random.choice(["open", "closed"]),
        "status": "running",
        "power": random.choice(["low", "normal"]),
        "device_version": DEVICE_VERSION,
        "broker": BROKER,
    }
    
    if DEVICE_VERSION == "v2":
        payload["mode"] = "eco"

    topic = broker_topic(BROKER, DEVICE_VERSION)
    client.publish(topic, json.dumps(payload), qos=qos)
    print(f"LG[{DEVICE_VERSION}] -> {BROKER} qos={qos} delay={delay}:", payload)
    time.sleep(delay)