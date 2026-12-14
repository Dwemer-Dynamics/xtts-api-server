"""Smoke test for ddistro_component: the server imports and the installed XTTS checkpoint loads on CPU."""
import fastapi  # noqa: F401
import torchaudio  # noqa: F401
import uvicorn  # noqa: F401
import xtts_api_server  # noqa: F401
from TTS.tts.configs.xtts_config import XttsConfig
from TTS.tts.models.xtts import Xtts

model_dir = "xtts_models/v2.0.2"
config = XttsConfig()
config.load_json(f"{model_dir}/config.json")
model = Xtts.init_from_config(config)
model.load_checkpoint(config, checkpoint_dir=model_dir, use_deepspeed=False)
print("XTTS checkpoint loads.")
