
from dataclasses import dataclass, field
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent


@dataclass(frozen=True)
class STTConfig:
    model_name: str = "medium.en"
    device: str | None = None
    compute_type: str | None = None


@dataclass(frozen=True)
class TTSConfig:
    repo_id: str = "hexgrad/Kokoro-82M"
    lang_code: str = "a"
    device: str | None = None
    voice: str = "bf_alice"
    speed: float = 1.25
    sample_rate: int = 24000


@dataclass(frozen=True)
class LLMConfig:
    host: str = "http://localhost:11434"
    startup_attempts: int = 10
    retry_interval: float = 1.0


@dataclass(frozen=True)
class OrchestratorConfig:
    model: str = "llama3.2:latest"

    system_prompt: str = (
        "Your name is Circe. "
        "You are a helpful assistant. "
        "You can understand and generate natural language. "
        "You can also understand and generate audio. "
        "You can perform various tasks such as answering questions, "
        "providing information, and engaging in conversation. "
        "You can also perform tasks such as summarizing text, "
        "translating text, and creating text. "
        "You will have the ability to use tools soon. "
        "Do not use emojis or emoticons in your responses."
    )


@dataclass(frozen=True)
class ServerConfig:
    host: str = "0.0.0.0"
    port: int = 8000
    development: bool = False
    dashboard_dir: Path = BASE_DIR / "dashboard"


@dataclass(frozen=True)
class AppConfig:
    offline_mode: bool = True

    stt: STTConfig = field(default_factory=STTConfig)
    tts: TTSConfig = field(default_factory=TTSConfig)
    llm: LLMConfig = field(default_factory=LLMConfig)

    orchestrator: OrchestratorConfig = field(
        default_factory=OrchestratorConfig
    )

    server: ServerConfig = field(default_factory=ServerConfig)

    @property
    def enable_tailscale(self) -> bool:
        return not self.offline_mode


config = AppConfig()
