import json
import csv
import os
from datetime import datetime

import paho.mqtt.client as mqtt

BROKER_HOST = "localhost"
BROKER_PORT = 1883
TOPIC_SPEED = "vehicles/speed"
TOPIC_ALERTS = "vehicles/alerts"  # bonus

CSV_PATH = "raw_messages.csv"

# contador de excesos consecutivos por vehículo
consecutive_over_speed = {}


def init_csv():
    """
    Crea el archivo CSV con cabecera si no existe.
    """
    file_exists = os.path.isfile(CSV_PATH)
    if not file_exists:
        with open(CSV_PATH, mode="w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["vehicle_id", "timestamp", "speed", "raw_payload", "received_at"])


def save_raw_message(vehicle_id, ts, speed, raw_payload):
    """
    Guarda el mensaje crudo en un archivo CSV.
    """
    with open(CSV_PATH, mode="a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow([
            vehicle_id,
            ts,
            speed,
            raw_payload,
            datetime.utcnow().isoformat()
        ])


def process_speed_message(client, vehicle_id, ts, speed):
    # Persistimos siempre el crudo
    save_raw_message(
        vehicle_id,
        ts,
        speed,
        json.dumps({
            "vehicle_id": vehicle_id,
            "timestamp": ts,
            "speed": speed
        })
    )

    # Regla de alertas
    if speed > 80:
        # alerta simple
        print(f"ALERT: {vehicle_id} exceeded speed at {speed} km/h at {ts}")

        # aumentamos contador consecutivo
        current = consecutive_over_speed.get(vehicle_id, 0) + 1
        consecutive_over_speed[vehicle_id] = current

        if current >= 3:
            msg = (
                f"CRITICAL ALERT: {vehicle_id} exceeded speed consecutively "
                f"{current} times"
            )
            print(msg)

            # bonus: publicar alerta en otro tópico
            alert_payload = json.dumps({
                "vehicle_id": vehicle_id,
                "timestamp": ts,
                "speed": speed,
                "type": "CRITICAL",
                "consecutive_count": current,
            })
            client.publish(TOPIC_ALERTS, alert_payload)
    else:
        # si baja la velocidad, reseteamos el contador
        consecutive_over_speed[vehicle_id] = 0


# Callbacks MQTT
def on_connect(client, userdata, flags, reason_code, properties=None):
    if reason_code == 0:
        print("Connected to MQTT broker")
        client.subscribe(TOPIC_SPEED)
        print(f"Subscribed to topic: {TOPIC_SPEED}")
    else:
        print(f"Failed to connect, reason_code={reason_code}")


def on_message(client, userdata, msg):
    payload_str = msg.payload.decode("utf-8", errors="ignore")
    print(f"Received message on {msg.topic}: {payload_str}")

    # Manejo de mensajes malformados
    try:
        data = json.loads(payload_str)
    except json.JSONDecodeError:
        print("ERROR: Invalid JSON message")
        return

    # Validar campos requeridos
    vehicle_id = data.get("vehicle_id")
    ts = data.get("timestamp")
    speed = data.get("speed")

    if vehicle_id is None or ts is None or speed is None:
        print("ERROR: Missing required fields (vehicle_id, timestamp, speed)")
        return

    # Validar tipo numérico
    try:
        speed = float(speed)
    except (TypeError, ValueError):
        print("ERROR: speed must be a number")
        return

    # Procesar mensaje válido
    process_speed_message(client, vehicle_id, ts, speed)


def main():
    init_csv()

    client = mqtt.Client()

    client.on_connect = on_connect
    client.on_message = on_message

    client.connect(BROKER_HOST, BROKER_PORT, keepalive=60)

    print("Starting MQTT loop...")
    client.loop_forever()


if __name__ == "__main__":
    main()
