# OBD Pipeline

A lightweight Python-based pipeline that reads real-time telemetry data from a vehicle's OBD-II port and streams it over WebSockets.

## Features
- **Real-time Data Streaming**: Broadcasts live vehicle telemetry (RPM, Speed, Engine Load, Coolant Temperature) at 10Hz via a WebSocket server.
- **Auto-Detection**: Automatically connects to an ELM327 OBD-II adapter via Bluetooth or USB.
- **Simulation Mode**: If an OBD-II adapter or car is not present, the pipeline automatically falls back to a graceful simulation mode, generating mathematical mock data so you can continue building and testing client applications without needing a physical vehicle.

## Prerequisites
- Python 3.8+
- An ELM327 OBD-II adapter (optional, will use Simulation mode if missing)

## Installation

1. Navigate to the pipeline directory:
   ```bash
   cd obd_pipeline
   ```
2. Install the required dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

Start the pipeline by running:
```bash
python main.py
```

The WebSocket server will start on `ws://0.0.0.0:8765`. Any client application can connect to this endpoint to receive the live JSON telemetry stream.

### Example Data Payload
```json
{
  "rpm": 2341,
  "speed": 64,
  "engine_load": 42,
  "coolant_temp": 87,
  "status": "Connected"
}
```
