"""Smoke test for ddistro_component: the server imports and the installed XTTS checkpoint loads on CPU."""
import os
import sys

# Run as scripts/ddistro_smoke.py, so put the repository root, which holds xtts_api_server, on the path.
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import fastapi  # noqa: E402,F401
import torchaudio  # noqa: E402,F401
import uvicorn  # noqa: E402,F401
import xtts_api_server  # noqa: E402,F401
from TTS.tts.configs.xtts_config import XttsConfig  # noqa: E402
from TTS.tts.models.xtts import Xtts  # noqa: E402

model_dir = "xtts_models/v2.0.2"
config = XttsConfig()
config.load_json(f"{model_dir}/config.json")
model = Xtts.init_from_config(config)
model.load_checkpoint(config, checkpoint_dir=model_dir, use_deepspeed=False)
print("XTTS checkpoint loads.")
