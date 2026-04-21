import csv
import json
import os

import pyshark

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
pcap_path = os.path.join(BASE_DIR, "captures", "mqtt_capture.pcap")


capture = pyshark.FileCapture(pcap_path, display_filter="mqtt")
dataset = []
last_timestamp = None


def detect_device(topic, payload):
    _ = payload
    topic = topic.lower()

    if "hue" in topic:
        return "Philips"
    if "lg" in topic:
        return "LG"
    if "miot" in topic:
        return "Xiaomi"
    if "sonoff" in topic:
        return "Sonoff"
    if "sensor" in topic:
        return "RaspberryPi"
    return "Unknown"

def extract_version(payload):
    try:
        data = json.loads(payload)
        return data.get("device_version", "unknown")
    except Exception:
        return "unknown"


def extract_broker(topic):
    parts = topic.split("/")
    if len(parts) > 1:
        return parts[1]
    return "unknown"


def payload_type(payload):
    try:
        json.loads(payload)
        return "JSON"
    except Exception:
        return "TEXT"
    
   
def entropy(value):
    if not value:
        return 0.0

    probabilities = [float(value.count(c)) / len(value) for c in dict.fromkeys(list(value))]
    return -sum(p * math.log(p, 2) for p in probabilities if p > 0)  
    
for packet in capture:
    try:
        mqtt = packet.mqtt
        topic = str(mqtt.topic) if hasattr(mqtt, "topic") else ""
        qos = int(mqtt.qos) if hasattr(mqtt, "qos") else 0
        payload = str(mqtt.msg) if hasattr(mqtt, "msg") else ""
        payload_str = payload.lower()
        msg_type = int(mqtt.msgtype) if hasattr(mqtt, "msgtype") else -1

        timestamp = float(packet.sniff_timestamp)
        inter_arrival = 0.0 if last_timestamp is None else (timestamp - last_timestamp)
        last_timestamp = timestamp

        row = {
            "topic": topic,
            "device": detect_device(topic, payload),
            "device_version": extract_version(payload),
            "broker": extract_broker(topic),
            "qos": qos,
            "payload_type": payload_type(payload),
            "payload_len": len(payload),
            "payload_entropy": entropy(payload),
            "topic_depth": len(topic.split("/")) if topic else 0,
            "inter_arrival": inter_arrival,
            "has_temperature": int("temp" in payload_str or "temperature" in payload_str),
            "has_power": int("power" in payload_str),
            "msg_type": msg_type,
        }

        dataset.append(row)
        
    except Exception:
        continue
    
csv_path = os.path.join(BASE_DIR, "captures", "dataset.csv")
fieldnames = [
    "topic",
    "device",
    "device_version",
    "broker",
    "qos",
    "payload_type",
    "payload_len",
    "payload_entropy",
    "topic_depth",
    "inter_arrival",
    "has_temperature",
    "has_power",
    "msg_type",
]
    
with open(csv_path, "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(dataset)

print(f"Dataset created at {csv_path} with {len(dataset)} rows")

