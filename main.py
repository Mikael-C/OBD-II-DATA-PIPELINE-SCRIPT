import asyncio
import json
import obd
import websockets
import time
import math

class OBDPipeline:
    def __init__(self, port=None):
        print("Initializing OBD connection...")
        # obd.Async runs queries in a background thread
        # Fast=False because some ELM327 clones struggle with fast mode
        self.simulating = False
        self.connection = None
        try:
            self.connection = obd.Async(port, fast=False) 
            if not self.connection.is_connected():
                print("WARNING: Could not connect to OBD adapter. Falling back to SIMULATION mode.")
                self.simulating = True
            else:
                print(f"Connected to OBD adapter: {self.connection.status()}")
                # Watch specific PIDs
                self.connection.watch(obd.commands.RPM)
                self.connection.watch(obd.commands.SPEED)
                self.connection.watch(obd.commands.ENGINE_LOAD)
                self.connection.watch(obd.commands.COOLANT_TEMP)
                self.connection.start()
        except Exception as e:
            print(f"WARNING: OBD connection error: {e}")
            print("Falling back to SIMULATION mode.")
            self.simulating = True

        self.clients = set()

    def get_data(self):
        if self.simulating:
            # Simulate some changing car data
            t = time.time()
            return {
                "rpm": int(2000 + 1000 * math.sin(t)),
                "speed": int(60 + 20 * math.sin(t / 2)),
                "engine_load": int(50 + 20 * math.cos(t)),
                "coolant_temp": 85 + int(5 * math.sin(t / 10)),
                "status": "Simulating"
            }
        else:
            # Retrieve latest values from the async thread
            rpm = self.connection.query(obd.commands.RPM)
            speed = self.connection.query(obd.commands.SPEED)
            load = self.connection.query(obd.commands.ENGINE_LOAD)
            temp = self.connection.query(obd.commands.COOLANT_TEMP)

            return {
                "rpm": rpm.value.magnitude if not rpm.is_null() else 0,
                "speed": speed.value.magnitude if not speed.is_null() else 0,
                "engine_load": load.value.magnitude if not load.is_null() else 0,
                "coolant_temp": temp.value.magnitude if not temp.is_null() else 0,
                "status": "Connected"
            }

    async def broadcast_data(self):
        while True:
            data = self.get_data()
            if self.clients:
                message = json.dumps(data)
                # Broadcast to all connected clients
                await asyncio.gather(
                    *[client.send(message) for client in self.clients],
                    return_exceptions=True
                )
            await asyncio.sleep(0.1) # 10Hz update rate

    async def handler(self, websocket): # path argument removed in newer websockets versions for simple serve
        print(f"Client connected: {websocket.remote_address}")
        self.clients.add(websocket)
        try:
            # Keep connection open until client disconnects
            await websocket.wait_closed()
        finally:
            print(f"Client disconnected: {websocket.remote_address}")
            self.clients.remove(websocket)

async def main():
    pipeline = OBDPipeline()
    
    # Start the broadcast loop
    asyncio.create_task(pipeline.broadcast_data())
    
    # Start the WebSocket server
    print("Starting WebSocket server on ws://0.0.0.0:8765")
    async with websockets.serve(pipeline.handler, "0.0.0.0", 8765):
        await asyncio.Future()  # run forever

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("Shutting down...")
