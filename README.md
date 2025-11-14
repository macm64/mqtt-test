# 🚚 IoT Real-Time Vehicle Monitoring  
**Desarrollo de Caso Técnico – Gauss Control**

Este proyecto implementa un sistema simple pero robusto para el procesamiento en tiempo real de datos enviados por vehículos mediante MQTT, generando alertas automáticas de seguridad y persistiendo información cruda para análisis posterior.

El objetivo es demostrar la capacidad de diseñar y construir soluciones de IoT orientadas a seguridad vial, en línea con la misión de Gauss Control: **transformar datos en acciones que salvan vidas.**

---

# 🧱 Arquitectura General
```mermaid
flowchart LR
    A[Vehículos (simulados)] -->|publica| B((Broker MQTT))
    B -->|topic: vehicles/speed| C[MS-Consumer (Python)]
    C -->|alertas en consola| D[Consola / Logs]
    C -->|bonus: publica alerta| E((MQTT topic: vehicles/alerts))
    C -->|persistencia cruda| F[(raw_messages.csv)]
```

🧩 Componentes Principales
1️⃣ Broker MQTT (Mosquitto en Docker)

Se utiliza eclipse-mosquitto como broker local para recibir mensajes en el tópico:
```mermaid
vehicles/speed
```

2️⃣ MS-Consumer (Python)

Microservicio que:

Se conecta al broker MQTT.

Se suscribe a vehicles/speed.

Procesa mensajes en tiempo real.

Valida formato JSON y campos requeridos.

Genera:

Alertas simples (speed > 80 km/h)

Alertas críticas (3 excesos consecutivos)

Maneja errores sin detener el flujo.

Persiste datos crudos en CSV.

(Bonus) Publica alertas en vehicles/alerts.

3️⃣ Persistencia

Los mensajes originales (crudos) se guardan en:

raw_messages.csv

Ideal para análisis posterior con Excel, Pandas o PowerBI.

🐳 Levantar el Broker MQTT con Docker
📁 Archivos necesarios:
```mermaid
mqtt-test/
 ├── docker-compose.yml
 └── mosquitto.conf
```

mosquitto.conf
```mermaid
listener 1883
allow_anonymous true
```
docker-compose.yml
```mermaid
services:
  mosquitto:
    image: eclipse-mosquitto:2.0
    container_name: mqtt-broker
    ports:
      - "1883:1883"
    volumes:
      - ./mosquitto.conf:/mosquitto/config/mosquitto.conf
```

🚀 Levantar el broker:
```mermaid
docker-compose up -d
```

```mermaid
docker ps
```

🐍 Ejecutar el Microservicio en Python
1. Crear entorno virtual

```mermaid
python3 -m venv venv
source venv/bin/activate
```
2. Instalar dependencias
```mermaid
pip install paho-mqtt
```

3. Ejecutar el consumer
```mermaid 
python3 consumer.py
```

Deberías ver:
```mermaid 
Connected to MQTT broker
Subscribed to topic: vehicles/speed
Starting MQTT loop...
```

📡 Probar los Mensajes MQTT

Suscriptor MQTT (opcional)
```mermaid 
mosquitto_sub -h localhost -t vehicles/speed
```

```mermaid
mosquitto_pub -h localhost -t vehicles/speed -m '{"vehicle_id":"VEH001","timestamp":"2025-08-14T11:01:00Z","speed":75}'
```

```mermaid
mosquitto_pub -h localhost -t vehicles/speed -m '{"vehicle_id":"VEH001","timestamp":"2025-08-14T11:01:00Z","speed":75}'
```

🚨 Reglas de Alertas

✔ Alerta simple

Si speed > 80:

```mermaid
ALERT: VEH001 exceeded speed at 95.0 km/h at 2025-08-14T11:01:05Z
```


✔ Alerta crítica
```mermaid
Si el vehículo supera el límite en 3 mensajes consecutivos:

```

✔ Manejo de errores

JSON inválido

Campos faltantes

speed no numérico

El sistema se mantiene estable y en ejecución.

🗂 Persistencia en CSV

Archivo generado automáticamente:
```mermaid
raw_messages.csv
```

```mermaid
vehicle_id,timestamp,speed,raw_payload,received_at
VEH001,2025-08-14T11:01:05Z,95.0,"{...}",2025-11-13T17:56:09Z
VEH001,2025-08-14T11:01:10Z,100.0,"{...}",2025-11-13T17:56:37Z
```

⭐ Posibles Mejoras Futuras

Persistencia en base de datos relacional o time-series.

API REST para consultar el historial.

Dashboard en tiempo real con websockets.

Integración con colas como SQS/Kafka.

Despliegue en Docker/Kubernetes.