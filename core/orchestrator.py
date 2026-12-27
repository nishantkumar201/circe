from core.llm import LLM
from config import OrchestratorConfig

class Orchestrator:
    def __init__(self, llm: LLM, config: OrchestratorConfig):
        self.llm = llm
        self.config = config
        self.message = [
            {
                "role": "system",
                "content": (self.config.system_prompt),
            }
        ]


    async def orchestration_layer (self, user_query):
            yield {"type": "start", "content": None}
            self.message.append({"role": "user", "content": user_query})
            ## Here is where router logic goes/other agents that have full chat
            full_text = ""
            async for chunks in self.llm.stream_chat(model= self.config.model, messages = self.message):
                # Modify messages to the end result of the end prodcut of the router logic
                yield {"type": "token", "content": chunks}
                full_text+=chunks
            self.message.append({"role": "assistant", "content": full_text})
            yield {"type": "end", "content": None}