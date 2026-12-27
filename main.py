import os
from config import config
from rich.console import Console
from rich.progress import (
    Progress,
    SpinnerColumn,
    TextColumn,
    BarColumn,
    TaskProgressColumn,
    TimeElapsedColumn,
)

os.environ["HF_HUB_OFFLINE"] = (
    "1" if config.offline_mode else "0"
)


from api.comm_backbone import CommBackbone
from comms.tailscale import Tailscale
from fastapi.staticfiles import StaticFiles
from audio.stt import STT
from audio.tts import TTS
from core.llm import LLM
from core.orchestrator import Orchestrator

console = Console()

console.print("\n[bold cyan]C I R C E[/bold cyan]")
console.print("[dim]Personal AI Assistant[/dim]\n")

with Progress(
    SpinnerColumn(),
    TextColumn("[progress.description]{task.description}"),
    BarColumn(),
    TaskProgressColumn(),
    TimeElapsedColumn(),
    console=console) as progress:

    task = progress.add_task("Loading STT...", total=6)
    stt = STT(
        model_name=config.stt.model_name,
        device=config.stt.device,
        compute_type=config.stt.compute_type,
    )

    progress.update(task, advance=1, description="Loading TTS...")
    tts = TTS(
        lang_code=config.tts.lang_code,
        repo_id=config.tts.repo_id,
        device=config.tts.device,
        voice=config.tts.voice,
        speed=config.tts.speed,
        sample_rate=config.tts.sample_rate,
    )

    progress.update(task, advance=1, description="Connecting to Ollama...")
    llm = LLM(config=config.llm)

    progress.update(task, advance=1, description="Initializing Orchestrator...")
    orchestrator = Orchestrator(llm=llm, config=config.orchestrator,)

    progress.update(task, advance=1, description="Initializing CommBackbone...")
    circe = CommBackbone(stt=stt, tts=tts, orchestrator=orchestrator, config=config.server)

    progress.update(task, advance=1, description="Mounting dashboard...")
    circe.mount("/dashboard", StaticFiles(directory=config.server.dashboard_dir), name="static")

    progress.update(task, advance=1, description="Initialization complete")

console.print("\n[bold green]CIRCE initialized successfully.[/bold green]")

if __name__ == "__main__":
    if config.enable_tailscale:
        Tailscale().serve(f"http://{config.server.host}:{config.server.port}")
    else:
        console.print("[dim]Offline mode enabled. Tailscale disabled.[/dim]")

    console.print("[bold cyan]Starting CIRCE server...[/bold cyan]")

    circe.run()