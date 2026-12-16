# explained477-videos

Tools and scripts for the TikTok account **@explained477**: 60–90 second AI-narrated videos explaining computer facts, posted four times a day (8 AM, 12 PM, 4 PM and 7 PM US Eastern) through Buffer.

## Layout

- `tools/make_video.py`: renders an episode JSON into a 1080x1920 MP4 (voice, beat, captions, animated drawings, camera moves).
  Usage: `python3 tools/make_video.py episodes/epNN_slug.json OUT.mp4`
- `tools/devices.py`: the animated hardware drawings. Each returns named parts the camera can zoom into.
- `tools/gallery.py`: contact sheet of every drawing, for checking new ones: `python3 tools/gallery.py tools out.png`
- `tools/setup.sh`: installs the voice model (Kokoro, voice `am_michael`) and Python packages. Run once per fresh machine.
- `episodes/`: every episode script made so far.
- `TOPICS.md`: topics already made, and a backlog of ideas.

Never commit `.mp4` files to `main`. They go on temporary `queue-NNN` branches (see below).

## Episode JSON

```json
{"voice": "am_michael", "speed": 1.15, "brand": "> @EXPLAINED477", "scenes": [
  {"draw": "pc_tower", "cam": ["wide", "cpu"], "labels": {"cpu": "HOT!"}, "show": "HEAT", "sub": "OPTIONAL TAG",
   "fx": "shake", "say": "Narration for this scene."}
]}
```

- `hook` (top level, required): 2 short lines separated by `\n`, e.g. `"WHY DO F AND J\nHAVE BUMPS?"`. It sits in a big box at the top from the very first frame through the first scene, and is the video's cover. Make it a question or a bold claim that makes people stop scrolling (viewers decide in about 1 second; early videos lost people at 2 seconds).
- The first scene's `say` must land the hook in under 2 seconds: one short claim or question, no slow setup. The first scene starts fully drawn and zoomed in.
- `draw`: a key of `DEVICES` in `tools/devices.py`. `big_text` (with `big` and optional `sub`) shows large text with no drawing.
- `cam`: shots in order, each `wide` or a part name the drawing returns. The scene's time is split evenly across them.
- Device-specific keys: `screen` (monitor, retro_pc), `disk_label`, `hdd_label`, `chip_label`, `label`, `watts`, `mode` (dram_cell: refresh, leak, off), `moth` (relay), `alarm` (room_computer), `msg` and `title` (error_window), `from`, `to` and `caption` (storage_bar), `open` (gpu: bare board with cores), `hl` (flow: boxes to light up, in order storage, ram, cpu, gpu, screen; netpath: you, wifi, isp, site), `incognito`, `url`, `title` (browser), `level`, `charging`, `screen` (phone), `from`, `to`, `heat`, `label` (battery), `state`: file, deleted, overwritten, trim (disk_blocks), `checked`, `trail` (captcha), `level` (coffee_pot), `damage`, `scan`, `ok` (qr_code), `press` (keyboard: list of key labels that light up in order; every key, plus `homerow` and `combo`, is a camera part).
- Pronunciation: the voice spells out all-caps words and guesses at words spelled the same but said two ways. `make_video.py` has a `SAY_FIX` list (RAM said "ram", VRAM "vee ram", PCs/CPUs/GPUs/SSDs with their s, "live on/in" said "liv"); add to it when a new word comes out wrong. Before rendering, run `python3 tools/check_say.py episodes/epNN_slug.json` and read every line it prints: each acronym and two-way word with how it will be said. If one is wrong, add it to `SAY_FIX`, or give that scene a `tts` field holding the spoken version (captions keep `say`). Also proofread every `say` for grammar.
- Write numbers and years as words in `say` ("nineteen eighty three") so the voice reads them well.
- Voice: speed 1.15 (the user asked for a smoother voice on 2026-12-05; `make_video.py` also softens it with fades, EQ and de-essing unless `"smooth": false`). Non-`big_text` scenes should have a `show` label.
- New drawings: `bars` (`items`: [[label, value, text], ...], `title`, `log`), `airflow` (case fans; `bad`), `sizes` (motherboard sizes to scale), `phone_back` (`taps`, `label`). Also `usb_plug` (`state`: wrong/right/usbc), `runes` (`mode`: H/B/both/merge), `router` (`label`), `brick_phone` (`screen`, `label`), `mic_phone` (`listening`, `label`).
- Aim for 11–13 scenes and about 200–230 words. The video must come out between 60 and 90 seconds; `make_video.py` prints the length.
- Change drawing or camera every scene. Use `fx: shake` on one or two dramatic lines.
- End every episode with: `{"draw": "big_text", "big": "FOLLOW", "sub": "FOR MORE COMPUTER SECRETS", "say": "Follow for more computer secrets hiding in plain sight."}`
- If a topic needs hardware that has no drawing yet, add a new function to `devices.py` in the same neon-blueprint style, register it in `DEVICES`, and check it with `gallery.py` before rendering.

## Daily run

1. `bash tools/setup.sh`
2. Research topics before picking them (the user requires this for every batch):
   - Pull per-post metrics from Buffer (`list_posts` with `includeMetrics: true` on sent posts) and note which past videos got the most views, shares and watch time.
   - Web-search what tech, phone and internet topics are trending or heavily searched right now (TikTok trend roundups, Exploding Topics, "most searched" lists, viral hidden-feature videos), and anything seasonal for the date.
   - Favor topics that reveal a hidden secret or a common myth about something almost everyone uses every day (a phone, Wi-Fi, apps, the internet), framed with a contrarian or "you've been doing it wrong" hook. Avoid slow, broad explainers.
   - Pick 4 from the top of the Priority list in `TOPICS.md`, swapping in anything more timely you found. Update the Priority list with what you learned and move finished topics to Made. Check every fact with a web search; drop or reword anything you can't confirm.
3. Write `episodes/epNN_slug.json` for each, with the next episode numbers.
4. Run `tools/check_say.py` on each episode and fix anything said wrong. Render all four (two at a time in parallel is fine). Grab a few frames with ffmpeg and look at them: fix overlapping text, cropped labels, or blank shots, then re-render.
5. Commit only the episode JSONs, any new drawings and the `TOPICS.md` update to `main`, and push. Do this before step 6 so the working tree is clean: never run `git checkout -f` with uncommitted changes, it silently throws them away.
6. Upload the four MP4s (`git add -f`, since `.gitignore` excludes `*.mp4`) on a new orphan branch `queue-NNN` (next number after the existing ones), push it, and check that each `https://raw.githubusercontent.com/jmorel03/explained477-videos/queue-NNN/FILE.mp4` returns 200. A fresh branch can take a minute or two to show up there; retry before giving up.
7. In Buffer (organization "My organization", TikTok channel "explained477"), list the scheduled posts. Schedule the four videos in the earliest free 08:00, 12:00, 16:00 and 19:00 America/New_York slots that are still in the future (fill gaps first), one video per slot, with `mode: customScheduled`, `schedulingType: automatic` and `metadata.tiktok.isAiGenerated: true` (posts with the AI label off were blocked by TikTok as spam on Dec 11-15, 2026; with it on they go through). Set the video's `metadata.thumbnailOffset` to 300 so the cover shows the hook. Caption: one punchy line, one emoji, then 5 hashtags ending with `#learnontiktok`. The free plan holds at most 10 scheduled posts; if it would go over, schedule as many as fit, leave the rest on their queue branch, and say which ones still need a slot.
8. Clean up every `queue-NNN` branch whose videos all show as sent in Buffer (or whose posts no longer exist). Never touch a branch whose posts are still scheduled. Claude sessions cannot delete GitHub branches (a delete push is dropped and the refs API is blocked), so empty the branch instead: `git checkout --orphan tmp-empty && git rm -rq --cached . ; git commit --allow-empty -m "Batch posted; videos removed" && git push -f origin tmp-empty:queue-NNN`, then confirm the raw video URL returns 404. Emptied branches can be deleted by hand on github.com later.
