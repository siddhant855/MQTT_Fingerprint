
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
    return 1, 3


def broker_topic(broker, version):
    if broker == "mosquitto":
        return f"hue/{broker}/{version}/light"
    if broker == "emqx":
        return f"hue/{broker}/device/{version}/light"
    if broker == "hivemq":
        return f"hue/{broker}/{version}/zone/livingroom/light"
    return f"hue/unknown/{version}/light"


qos, delay = version_profile(DEVICE_VERSION)
client_id = f"philips_{BROKER}_{DEVICE_VERSION}"
client = mqtt.Client(client_id)
client.connect(BROKER, 1883, 60)



while True:
    payload = {
        "state": "ON",
        "brightness": random.randint(0, 100),
        "device_version": DEVICE_VERSION,
        "broker": BROKER,
    }
    
    if DEVICE_VERSION == "v2":
        payload["mode"] = "eco"

    topic = broker_topic(BROKER, DEVICE_VERSION)
    client.publish(topic, json.dumps(payload), qos=qos)
    print(f"Philips[{DEVICE_VERSION}] -> {BROKER} qos={qos} delay={delay}:", payload)
    time.sleep(delay)