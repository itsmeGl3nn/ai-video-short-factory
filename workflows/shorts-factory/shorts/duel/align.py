from faster_whisper import WhisperModel
import json,sys
from pathlib import Path
folder=Path(sys.argv[1])/'assets/audio'
m=WhisperModel(str(Path(__file__).resolve().parents[4]/'.factory/models/faster-whisper-base.en'),device='cpu',compute_type='int8',cpu_threads=4,local_files_only=True)
rows,_=m.transcribe(str(folder/'voice.wav'),language='en',word_timestamps=True,beam_size=3,condition_on_previous_text=False)
(folder/'whisper.json').write_text(json.dumps([dict(word=w.word.strip(),start=w.start,end=w.end) for row in rows for w in row.words],indent=2),encoding='utf8')
