# Photo credits (all from Wikimedia Commons)

| File in video | Source file | Author | License |
|---|---|---|---|
| img/altman.jpg | [Sam Altman TechCrunch SF 2019 Day 2 Oct 3 (cropped).jpg](https://commons.wikimedia.org/wiki/File:Sam_Altman_TechCrunch_SF_2019_Day_2_Oct_3_(cropped).jpg) | TechCrunch | CC BY 2.0 |
| img/dario1.jpg | [Dario Amodei at TechCrunch Disrupt 2023 01.jpg](https://commons.wikimedia.org/wiki/File:Dario_Amodei_at_TechCrunch_Disrupt_2023_01.jpg) | TechCrunch | CC BY 2.0 |
| img/gpu.png | [NVIDIA H100 (极客湾Geekerwan) 001.png](https://commons.wikimedia.org/wiki/File:NVIDIA_H100_(极客湾Geekerwan)_001.png) | 极客湾 Geekerwan | CC BY 3.0 |
| img/racks.jpg | [Datacenter Server Racks (22370909788).jpg](https://commons.wikimedia.org/wiki/File:Datacenter_Server_Racks_(22370909788).jpg) | Carl Lender | CC BY 2.0 |
| img/sf.jpg | [San Francisco skyline - dusk.JPG](https://commons.wikimedia.org/wiki/File:San_Francisco_skyline_-_dusk.JPG) | Basil D Soufi | CC BY-SA 4.0 |

Photos were darkened, cropped and zoomed for the video. If you post it, keep these credits (in the video's end card and/or the description).

# Music and sound effects

Original, made for this video by `audio/make_audio.py` (synthesized from scratch, no samples), so they're free to use.
It's modelled on the reference's sound: a dark ~90 BPM cinematic hip-hop beat with heavy sub-bass, plus whooshes, impacts, glitches and digital blips on the edits.

# Voice

- `renders/example-with-voice-chatterbox.mp4` (current): narration by [Chatterbox](https://github.com/resemble-ai/chatterbox) from Resemble AI (open-source, MIT), built-in default voice.
- `renders/example-with-voice.mp4` (earlier): narration by [Kokoro-82M](https://huggingface.co/hexgrad/Kokoro-82M) (Apache 2.0), voice `am_michael`. Its voice track is `audio/vo_kokoro.wav`.

`audio/build_vo.py` makes the narration, checks every line with Whisper speech recognition, and times every caption, card and hit to the real spoken words (`audio/timing.json`, `example/timing.js`).
Note: Chatterbox audio carries Resemble AI's inaudible "Perth" watermark, which marks it as AI-generated.
