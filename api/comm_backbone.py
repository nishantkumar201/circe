import uvicorn
import json
from fastapi import FastAPI, WebSocket
from fastapi.responses import FileResponse
from api.endpoints import router

from core.llm import LLM
from audio.stt import STT
from audio.tts import TTS

llm = LLM()

class CommBackbone(FastAPI):
    def __init__(self, stt: STT, tts: TTS):
        super().__init__()
        self._stt = stt
        self._tts = tts

        self._register_endpoints()
        self._development = False

    def _register_endpoints(self):
        self.include_router(router)
        self.websocket("/ws/audio")(self.audio_websocket)

    async def _STT(self, websocket: WebSocket, chunks):
        text_chunks = []

        segments = self._stt.transcribe(chunks)

        for segment in segments:
            print(segment)
            text_chunks.append(segment)
            await websocket.send_text(f"USER: {segment}")

        full_text = " ".join(text_chunks)
        return full_text

    async def _TTS(self, websocket: WebSocket, full_text,):
        audio_out = self._tts.synthesize(full_text)
        if audio_out is None:
            await websocket.send_text("No audio generated.")
        else:
            await websocket.send_bytes(audio_out.read())

    async def audio_websocket(self, websocket: WebSocket):
        chunks = []

        await websocket.accept()
        print("Client connected")
        try:
            while True:
                data = await websocket.receive()
                if "bytes" in data:
                    chunks.append(data["bytes"])
                elif "text" in data:
                    if data["text"] == "End of Recording":
                        text = await self._STT(websocket, chunks)
                        chunks.clear()
                        content = await self._orchestration_layer_handler(text, websocket)
                        await self._TTS(websocket, content)
                    else:
                        await websocket.send_text(data["text"])
        except Exception as e:
            print(f"Disconnected: {e}")

    async def handle_text(self, websocket: WebSocket, text: str):
        await self._orchestration_layer_handler(text, websocket)

    async def handle_audio(self, websocket: WebSocket, chunks: list[bytes]):
        user_text = await self._STT(websocket, chunks)
        response_text = await self._orchestration_layer_handler(user_text, websocket)
        await self._TTS(websocket, response_text)

    async def _orchestration_layer_handler(self, text, websocket):
        full_text = ""
        async for event in llm.orchestration_layer(text):
            await websocket.send_text(json.dumps(event))
            if event["type"] == "token":
                full_text += event["content"]
            elif event["type"] == "end":
                break
        return full_text
    
    def run(self):
        if self._development:
            uvicorn.run("main:circe", host="0.0.0.0", port=8000, reload=True)
        else:
            uvicorn.run(self, host="0.0.0.0", port=8000)