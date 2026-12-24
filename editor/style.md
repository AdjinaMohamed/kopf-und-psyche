# Editing style - Kopf und Psyche

For Claude (video editor). Reference workflow: @arti.miller
reel https://www.instagram.com/reel/DfR0DFeo9xG/ (about
973,811 views when checked, 2026-12-24). Med: update
everything in the repo to match this style.

## Setup (once)
- Work in editor/: raw/ (new recordings and assets),
  references/ (style references, study only), done/
  (finished drafts).
- Tools to install and verify: FFmpeg with libass,
  faster-whisper (word-level subtitles), yt-dlp
  (references), Remotion, HyperFrames (npm hyperframes).
  Official installs only, Node.js 22+, Python packages in
  a .venv, Python 3.14 or older.
- Test each tool for real (burn a test subtitle, transcribe
  5 seconds) and show a table: tool, version, works or not.

## Exact style values
- Format: voiceover, bear narrator presenting. 1080x1920.
- Instagram/Facebook: 15-30 seconds. TikTok/YouTube:
  65-90 seconds with subscribe ending (tiktok/README.md).
- First 3 seconds: hook, big on screen, no greeting.
- Shot length: one scene per sentence, cut on the beat of
  the narration, no dead seconds.
- Subtitles: word-by-word, Poppins SemiBold, white text,
  orange keyword highlight, dark navy outline/shadow,
  lower third, synced with Whisper word timestamps.
  Ask Med about doubtful words before burning subtitles.
- Colours: dark navy background, orange accent, brown bear
  with orange scarf (channel/brand.md, style-guide.md).
- Music: quiet under voice, matching MUSIK in the brief,
  ducked about -18 dB under narration.
- Graphics only where they help: one object/icon per scene
  from BILDER, in the named animation style.
- Cuts: remove pauses, slips and bad takes, keep the last
  good take, keep meaningful pauses and breaths, never
  speed up the voice.

## Edit workflow per video
1. Script from ../scripts/YYYY-MM-DD-topic/brief.md,
   assets in raw/.
2. Transcribe voiceover with Whisper, word timestamps.
3. Cut and assemble per style values above.
4. Word-by-word subtitles, music under voice, graphics.
5. Export to done/ as draft-v1.mp4 plus edit-notes.md.
   Check the file yourself, then show Med. Edits in plain
   words become draft-v2, draft-v3, and so on.
6. Approved final: post per channel/claude-prompt.md
   schedule and log in ../published/log.md.
