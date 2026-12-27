import os
import sys
from api.comm_backbone import CommBackbone
from comms.tailscale import Tailscale
from fastapi.staticfiles import StaticFiles
from audio.stt import STT
from audio.tts import TTS

conda_prefix = os.environ.get("CONDA_PREFIX", sys.prefix)
cublas_lib = os.path.join(
    conda_prefix,
    f"lib/python{sys.version_info.major}.{sys.version_info.minor}",
    "site-packages/nvidia/cublas/lib",
)
os.environ["LD_LIBRARY_PATH"] = cublas_lib + ":" + os.environ.get("LD_LIBRARY_PATH", "")
os.environ["HF_HUB_OFFLINE"] = "1"


stt = STT()
tts = TTS()
circe = CommBackbone(stt=stt, tts=tts)
circe.mount("/dashboard", StaticFiles(directory="dashboard"), name="static")


if __name__ == "__main__":
    if os.environ.get("HF_HUB_OFFLINE") == "1":
        print("HF_HUB_OFFLINE is offline, no tailscale serving will be done.")
        pass
    else:
        Tailscale().serve("http://0.0.0.0:8000")
        pass

    circe.run()