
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
        return f"sonoff/{broker}/{version}/power"
    if broker == "emqx":
        return f"sonoff/{broker}/device/{version}/power"
    if broker == "hivemq":
        return f"sonoff/{broker}/{version}/switch/power"
    return f"sonoff/unknown/{version}/power"


qos, delay = version_profile(DEVICE_VERSION)
client_id = f"sonoff_{BROKER}_{DEVICE_VERSION}"
client = mqtt.Client(client_id)
client.connect(BROKER, 1883, 60)


while True:
   
    payload = {
        "state": random.choice(["ON", "OFF"]),
        "power": random.randint(5, 50),
        "device_version": DEVICE_VERSION,
        "broker": BROKER,
    }
    if DEVICE_VERSION == "v2":
        payload["mode"] = "eco"

    topic = broker_topic(BROKER, DEVICE_VERSION)
    client.publish(topic, json.dumps(payload), qos=qos)
    print(f"Sonoff[{DEVICE_VERSION}] -> {BROKER} qos={qos} delay={delay}:", payload)
    time.sleep(delay)
