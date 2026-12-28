"""Kannada narration with AI4Bharat Indic-TTS (MIT licence; FastPitch + HiFi-GAN), fully offline. Runs in .venv-tts.
usage: kn_speak.py jobs.json, where jobs = [{text, speaker: male|female, out}]"""
import json, sys, tempfile, os; from pathlib import Path
import numpy as np, soundfile as sf, torch
K = Path(__file__).resolve().parent.parent/"models/kn/kn"
from TTS.utils.synthesizer import Synthesizer
c = json.load(open(K/"fastpitch/config.json")); sp = str(K/"fastpitch/speakers.pth"); c["speakers_file"] = sp; c["model_args"]["speakers_file"] = sp; f = Path(tempfile.mkdtemp())/"config.json"; f.write_text(json.dumps(c))
torch.set_num_threads(4); S = Synthesizer(tts_checkpoint=str(K/"fastpitch/best_model.pth"), tts_config_path=str(f), tts_speakers_file=sp, vocoder_checkpoint=str(K/"hifigan/best_model.pth"), vocoder_config=str(K/"hifigan/config.json"), use_cuda=False)
if __name__ == "__main__":
    for j in json.load(open(sys.argv[1])):
        x = np.asarray(S.tts(j["text"], speaker_name=j["speaker"], split_sentences=False), "f4"); sf.write(j["out"], x, S.output_sample_rate); print(j["out"], round(len(x)/S.output_sample_rate, 2), "s", flush=True)
