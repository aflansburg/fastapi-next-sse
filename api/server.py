import time
import asyncio
import json
import signal
from typing import Any, Dict, List

from fastapi import Request
from fastapi.responses import StreamingResponse

from config import AppConfig, get_logger, fastapi_app

log = get_logger(__name__)

app = fastapi_app
app_config = AppConfig()


# Credit: https://stackoverflow.com/a/79423537/5842023
class ConnectionManager:
    def __init__(self):
        self.active_connections: List[asyncio.Queue] = []

        loop = asyncio.get_event_loop()
        loop.add_signal_handler(signal.SIGINT, self.close)

    async def connect(self):
        queue = asyncio.Queue()
        self.active_connections.append(queue)
        while True:
            try:
                event = await queue.get()
                yield f"data: {json.dumps(event)}\n\n"
            except (asyncio.CancelledError, asyncio.QueueShutDown):
                print("Cancelled")
                self.active_connections.remove(queue)
                break

    async def broadcast(self, message: Dict[str, Any]):
        await asyncio.gather(*(queue.put(message) for queue in self.active_connections))

    async def simulate_long_task(self):
        codenames = [
            "Banana",
            "BMW",
            "Aeroplane",
            "Sock",
            "Dog",
            "Space",
            "Oceania",
            "Microbe",
            "Lattice",
            "Bark",
        ]
        for i in range(10):  # Simulate 10 steps
            codename = codenames[i % len(codenames)]
            await asyncio.sleep(2)  # 2 seconds between updates
            log.info(f"Processing step {i + 1}/10")
            await self.broadcast(
                {
                    "type": "progress",
                    "step": i + 1,
                    "total": 10,
                    "message": f"Processing step {i + 1}/10.",
                    "codename": codename,
                }
            )

            log.info(f"Processed step {i + 1}/10. Codename: {codename}")

        log.info("Task completed")
        await self.broadcast({"type": "complete", "message": "Task completed"})

    def close(self):
        for queue in self.active_connections:
            queue.shutdown()
        self.active_connections.clear()


connection_manager = ConnectionManager()


# simulate streaming route (SSE)
@app.get("/runs-stream")
async def get_runs_stream():
    # Start the long-running task when client connects
    asyncio.create_task(connection_manager.simulate_long_task())
    return StreamingResponse(
        connection_manager.connect(), media_type="text/event-stream"
    )


# boring routes
@app.get("/")
def read_root():
    return {"message": "Welcome to root..."}


@app.post("/process_runs")
async def process_run(request: Request):
    request_body = await request.json()

    log.info("Received request to process run with body...", request_body=request_body)
    log.info("Sleeping for 10 seconds to simulate a long running task...")

    time.sleep(10)

    log.info("Processed the following run: ", request_body=request_body)

    return {"runs": [run for run in request_body["runs"]]}


# non-streaming route (non SSE)
@app.get("/runs")
async def get_runs():
    sample_runs = [
        {"id": "1", "title": "Run 1"},
        {"id": "2", "title": "Run 2"},
        {"id": "3", "title": "Run 3"},
        {"id": "4", "title": "Run 4"},
        {"id": "5", "title": "Run 5"},
        {"id": "6", "title": "Run 6"},
    ]

    log.info(
        "Sleeping for 10 seconds to simulate a long running (non-streaming)task..."
    )
    time.sleep(10)

    log.info("Returning sample runs...")
    return {"runs": [run for run in sample_runs]}
