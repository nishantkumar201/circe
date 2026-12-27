import io
import os
from collections.abc import Iterator
from faster_whisper import WhisperModel
import platform
import torch

class STT:
    def __init__(self, model_name="medium.en", device=None, compute_type=None):
        if device is None:
            if platform.system() == "Darwin":
                device = "cpu"
            elif platform.system() == "Linux":
                if torch.cuda.is_available():
                    device = "cuda"
                else:
                    device = "cpu"
            else:
                device = "cpu"

        if compute_type is None:
            if device == "cuda":
                compute_type = "float16"
            else:
                compute_type = "int8"

        self.model = WhisperModel(
                    model_name,
                    device=device,
                    compute_type=compute_type,
                    local_files_only=os.environ.get("HF_HUB_OFFLINE") == "1"
                )

    def transcribe(self, chunks: list[bytes]) -> Iterator[str]:
        if not chunks:
            return
        buf = io.BytesIO(b"".join(chunks))
        segments, _ = self.model.transcribe(buf)
        for segment in segments:
            yield segment.text