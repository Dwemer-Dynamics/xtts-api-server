"""Finish an XTTS install made by DwemerDistro's ddistro_component; runs with the new venv's Python.

Does what ddistro_install.sh did after pip: lets coqui-tts 0.24 load full checkpoints under newer
torch, adds the unversioned CUDA 13 library names some loaders look for, and copies the narrator
voice sample when it is missing.
"""
import glob
import inspect
import os
import shutil
import site

site_packages = site.getsitepackages()[0]

# torch 2.6+ defaults torch.load to weights_only=True, which rejects the XTTS checkpoint in coqui-tts 0.24.
# coqui-tts 0.25 loads through trainer.io, which already sets weights_only; passing it again is an error.
from TTS.tts.models import xtts as xtts_module

xtts_model = os.path.join(site_packages, "TTS", "tts", "models", "xtts.py")
old = 'checkpoint = load_fsspec(model_path, map_location=torch.device("cpu"))["model"]'
new = 'checkpoint = load_fsspec(model_path, map_location=torch.device("cpu"), weights_only=False)["model"]'
if os.path.isfile(xtts_model) and "weights_only" not in inspect.getsource(xtts_module.load_fsspec):
    with open(xtts_model, encoding="utf-8") as handle:
        source = handle.read()
    if old in source:
        # Venv files are hardlinks into uv's shared cache: write a new file and rename it over the old
        # one, so the cached copy and other venvs keep the original.
        replacement = xtts_model + ".ddistro-new"
        with open(replacement, "w", encoding="utf-8") as handle:
            handle.write(source.replace(old, new))
        os.replace(replacement, xtts_model)
        print("Patched coqui-tts to load the XTTS checkpoint with weights_only=False.")

# The CUDA 13 wheels ship only versioned .so files.
for library in glob.glob(os.path.join(site_packages, "nvidia", "cu13", "lib", "lib*.so.*")):
    link = library.split(".so.", 1)[0] + ".so"
    if not os.path.lexists(link):
        os.symlink(os.path.basename(library), link)

narrator = "/home/dwemer/TheNarrator.wav"
target = os.path.join("speakers", "TheNarrator.wav")
if os.path.isfile(narrator) and not os.path.exists(target):
    os.makedirs("speakers", exist_ok=True)
    shutil.copyfile(narrator, target)
