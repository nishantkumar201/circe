from fastapi import APIRouter
from fastapi.responses import FileResponse
from fastapi import WebSocket, WebSocketDisconnect

from config import config

router = APIRouter()

@router.get("/")
async def dashboard():
    return FileResponse(config.server.dashboard_dir/"index.html")

@router.get("/status")
async def status():
    return {"status": "ok"}

@router.websocket("/ws/text")
async def text_websocket(websocket: WebSocket):
    backbone = websocket.app

    await websocket.accept()
    print("Client connected to text websocket")

    try:
        while True:
            data = await websocket.receive_text()
            print(f"Received text: {data}")
            await backbone.handle_text(websocket, data)

    except WebSocketDisconnect:
        print("Client disconnected from text websocket")

@router.websocket("/ws/audio")
async def audio_websocket(websocket: WebSocket):
    backbone = websocket.app

    await websocket.accept()
    print("Client connected to audio websocket")

    chunks = []
    try:
        while True:
            data = await websocket.receive()
            if data["type"] == "websocket.disconnect":
                print("Client disconnected from audio websocket")
                break
            if "bytes" in data:
                chunks.append(data["bytes"])
            elif "text" in data:
                if data["text"] == "End of Recording":
                    await backbone.handle_audio(websocket, chunks)
                    chunks.clear()
                else:
                    print(f"Received text: {data['text']}")

    except WebSocketDisconnect:
        print("Client disconnected from audio websocket")






    