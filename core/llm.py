import ollama
import json
import subprocess
import time
import httpx

from config import LLMConfig

class LLM:
    def __init__(self, config: LLMConfig):
        self.config = config
        self.client = ollama.AsyncClient(host= self.config.host)

        self._start_ollama()
        
    
    def _start_ollama(self):
        try:
            httpx.get(self.config.host).raise_for_status
            print("Ollama already running")
            return
        except httpx.ConnectError:
            pass
            if self.config.host not in ("http://localhost:11434","http://127.0.0.1:11434"):
                raise RuntimeError(
                    "Cannot connect to configured Ollama server"
                )
            
            subprocess.Popen(["ollama", "serve"], stdout=subprocess.DEVNULL, 
                             stderr=subprocess.DEVNULL)
            
            for _ in range(10):
                try:
                    httpx.get(self.config.host).raise_for_status()
                    print("Ollama ready")
                    return
                except httpx.ConnectError:
                    time.sleep(self.config.retry_interval)
            raise RuntimeError("Ollama failed to start")

    async def stream_chat(self, model, messages):
        response = await self.client.chat(model = model,
                        messages= messages,
                        stream = True
                        )
        async for chunk in response:
            if not chunk.message.content:
                continue
            yield chunk.message.content

