import io
from kokoro import KPipeline
import numpy as np
import platform
import re
import soundfile as sf
import torch

class TTS:
    def __init__(self, lang_code="a", repo_id="hexgrad/Kokoro-82M", device=None, trf=None, voice="bf_alice", speed=1.25,
                sample_rate=24000):
        
        self.voice = voice
        self.speed = speed
        self.sample_rate = sample_rate

        if device is None:
            if platform.system() == "Darwin":
                if torch.backends.mps.is_available():
                    device = "mps"
                else:
                    device = "cpu"
            elif platform.system() == "Linux":
                if torch.cuda.is_available():
                    device = "cuda"
                else:
                    device = "cpu"
            else:
                device = "cpu"

        self.model = KPipeline(lang_code=lang_code, repo_id=repo_id, device=device, trf=trf)

    def synthesize(self, full_text: str) -> io.BytesIO | None:
        cleaned_text = re.sub(r'[^a-zA-Z0-9\s\.\,\!\?]', '', full_text)
        audio_chunks_list = []
        if not cleaned_text.strip():
            return None
        
        generator = self.model(cleaned_text, voice=self.voice, speed=self.speed)

        for _, _, audio in generator:
            audio_chunks_list.append(audio)
        if not audio_chunks_list:
            return None
        
        full_audio = np.concatenate(audio_chunks_list)
        audio_out = io.BytesIO()
        sf.write(audio_out, full_audio, self.sample_rate, format="WAV")
        audio_out.seek(0)
        return audio_out