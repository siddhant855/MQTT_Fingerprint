
import json
import os
import random
import time

import paho.mqtt.client as mqtt


BROKER = os.getenv("BROKER", "emqx")
DEVICE_VERSION = os.getenv("DEVICE_VERSION", "v1")


def version_profile(version):
    if version == "v1":
        return 0, 2
    if version == "v2":
        return 1, 5
    return 1, 4


def broker_topic(broker, version):
    if broker == "mosquitto":
        return f"miot/{broker}/{version}/device/control"
    if broker == "emqx":
        return f"miot/{broker}/device/{version}/control"
    if broker == "hivemq":
        return f"miot/{broker}/{version}/home/device/control"
    return f"miot/unknown/{version}/device/control"


qos, delay = version_profile(DEVICE_VERSION)
client_id = f"xiaomi_{BROKER}_{DEVICE_VERSION}"
client = mqtt.Client(client_id)
client.connect(BROKER, 1883, 60)



while True:
    payload = {
        "state": "ON",
        "id": random.randint(1000, 9999),
        "method": "set_power",
        "params": [random.choice(["on", "off"])],
        "device_version": DEVICE_VERSION,
        "broker": BROKER,
    }
    
    if DEVICE_VERSION == "v2":
        payload["mode"] = "eco"

    topic = broker_topic(BROKER, DEVICE_VERSION)
    client.publish(topic, json.dumps(payload), qos=qos)
    print(f"Xiaomi[{DEVICE_VERSION}] -> {BROKER} qos={qos} delay={delay}:", payload)
    time.sleep(delay)