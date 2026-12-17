# DidPong — App Specification

DidPong analyzes **table tennis videos** recorded with a phone. It finds the ball, draws its path (the **trail**) on the video, and counts **shots, serves and rally time** for each player.

- **Phone:** Android (Pixel 9 Pro XL). The app is built with **Flutter**.
- **AI part:** **Python** on the developer's **Windows PC** (NVIDIA RTX 5060). Later, the AI moves into the app.
- **When:** analysis **after** the game, not live.
- **Singles only.** Language: **English**. Style: **dark & sporty**.
- **Users:** the developer first. Friends later, when the AI runs on the phone (Phase 12).
- **Goals:** learn AI / computer vision, have fun with friends, a portfolio project (public GitHub repo).

**Main idea:** the hard part is the AI (finding a tiny, fast ball). We build and test it **first, on the PC**. The phone app comes after that.

---

## 1. How it works (version 1)

1. Put the phone on a tripod **at the side of the table, at the net line** (see §3).
2. Record with the **Pixel Camera app in slow motion**.
3. In DidPong: **New session** → pick the video from the gallery.
4. Choose **Match** or **Practice**. Type the **left** and **right** player's names (as seen in the video).
5. **Tap the 4 table corners** on a frame of the video. This tells the AI where the table is, so it works in any room.
6. DidPong **uploads the video over home Wi-Fi** to the DidPong server on the PC. The PC analyzes it and sends back a small **results file** (JSON).
7. The **Result screen** shows the video with the ball trail and the stats.

Version 1 has **no score**. The score comes in a later phase (§9).

---

## 2. Core concepts

| Term | Meaning |
|---|---|
| **Session** | One analyzed video. Type: `match` or `practice`. |
| **Left / right player** | As seen in the video. Players switch sides between games, so v1 = **one game (or one practice block) per video**. |
| **Shot** | A hit. The ball changes direction along the table (left ↔ right). The **hitter** is the player on that side. |
| **Serve** | The first shot of a rally. |
| **Rally** | From the serve until the ball is "dead" (out, in the net, missed, or not seen for a while). |
| **Rally time** | Real time from the serve to the last moment the ball is in play. |
| **Trail** | The last ~0.3 s (real time) of the ball's path, drawn over the video. |

### First rules for the analyzer
A starting point. Tune them with real videos, and explain every change to the developer.
- **Serve:** after the toss (mostly up/down movement), the ball starts moving toward the net from one side.
- **Shot:** the ball's left/right direction flips on one side of the net, not close to the net. (A ball that hits the net and drops is not a shot.)
- **Rally end:** the ball is not found for more than ~1 s of real time, falls below the table and stays there, or leaves the frame.
- **Real time** = frames ÷ capture fps. Don't use the file's playback time for stats (see §6).

---

## 3. Recording guide
Show this to the developer in Phase 1, and in the app's empty Home screen.
- Phone in **landscape**, on a tripod, **at the net line, about 3–4 m from the side** of the table.
  (At 2–3 m the main camera sees only about 3–5 m wide, so players who step back get cut off.)
- Camera **a bit higher than the table** (about 1.3–1.6 m), tilted slightly down, so the table surface is visible.
- The **whole table, both players, and the space above the table** must be in the frame.
- **Slow motion** in the Pixel Camera app (120 or 240 fps; Phase 1 tests which works better).
- **Good light.** High fps needs a lot of light: in dark halls, 120 fps may look better than 240. Avoid windows behind the table.
- If possible, lock focus and exposure on the table.
- Don't touch the phone while recording. **One game or one practice block per video.**

---

## 4. Screens (version 1)

**Style:** dark background, big bold condensed numbers, **left player = blue**, **right player = orange**. Fonts are bundled as assets.

### 4.1 Home
- Sessions, newest first: date, **Match/Practice** badge, "LEFT vs RIGHT", number of rallies, status (uploading / analyzing / done / failed).
- A big **+ New session** button.
- Empty state: the short recording guide (§3).
- Delete a session = delete its results. The video stays in the gallery.

### 4.2 New session
1. Pick a video (system picker).
2. Match or Practice.
3. Left name and right name. Suggest names used before.
4. → Table corners.

### 4.3 Table corners
- Shows a frame of the video. A slider picks a moment where the table is clearly visible.
- The developer taps the **4 table corners**. Corners can be dragged. A small zoom bubble helps to be precise.
- Draw the table outline and the net line so it's easy to check.
- Save the corners as **normalized coordinates (0–1)** of the upright video frame.

### 4.4 Upload & analyze
- Progress: upload % → analysis %. The developer can leave this screen; the status is saved.
- If the PC can't be reached, show simple tips: same Wi-Fi? Server running? Correct address?

### 4.5 Result screen (the main screen)
```
+------------------------------+
| ALEX         vs          SAM |
+------------------------------+
|                              |
|     video + ball trail       |
|                              |
+------------------------------+
| Rally 5/19   1.6 s   2 shots |
|------------------------------|
| ALEX     shots 8   serves 2  |
| SAM      shots 7   serves 3  |
+------------------------------+
| 19 rallies                   |
| Longest: 14 shots, 8.9 s     |
| Average: 4.1 shots, 3.2 s    |
+------------------------------+
```
- **Video on top**, with the trail. Trail color = color of the player who hit last.
- **Current rally:** number, rally time, shots.
- **Player stats count up while the video plays**, like a TV broadcast. At the end they show the totals.
- **Controls:** play/pause, ◀ previous rally / next rally ▶, speed **1× / 0.5× / 0.25×** (1× = real speed), trail on/off, **Rallies only** (skip the breaks between rallies).
- Session summary at the bottom.

### 4.6 Settings
- PC server address (e.g. `192.168.1.20:8000`) and pairing token. A **Test connection** button.
- Trail length.
- About: version, licenses and credits (OpenTTGames and others).

---

## 5. Data on the phone
- Local database only, like Didaily. No account, no cloud.
- **Session:** id, createdAt, type, leftName, rightName, video URI, table corners, status, results file path, analyzer version, and summary numbers (for the Home list).
- The **results JSON** is saved as a file in app storage.
- The video is **not copied** into the app. It stays in the gallery. If it's deleted, the stats stay, and the replay shows "Video not found".
- The pairing token is kept in **secure storage** (Android Keystore), not in the database.

---

## 6. Results JSON (the contract between the PC and the app)

Two kinds of time:
- `fileMs` = time inside the video file (what the video player shows). Used for seeking and for the trail.
- `realMs` = real-world time. Used for stats.

They are different if the Pixel saves slow motion "stretched". **Phase 1 finds out** how the Pixel saves slow motion and writes it in `docs/video-format.md`. If it's not a simple constant `slowFactor`, update this format.

```json
{
  "schemaVersion": 1,
  "analyzerVersion": "0.1.0",
  "video": {
    "width": 1920, "height": 1080, "rotation": 0,
    "frameCount": 43200, "fileDurationMs": 180000,
    "captureFps": 240, "slowFactor": 1
  },
  "table": {
    "corners": [[412, 610], [1508, 606], [1702, 790], [221, 798]],
    "netLine": [[960, 590], [962, 802]]
  },
  "ball": [[5000, 812, 433, 0.94, false], [5004, 819, 429, 0.91, false]],
  "rallies": [
    {
      "index": 1,
      "startFileMs": 5000, "endFileMs": 6600, "realMs": 1600,
      "shots": [
        { "fileMs": 5000, "by": "left", "serve": true },
        { "fileMs": 5900, "by": "right", "serve": false }
      ]
    }
  ],
  "summary": {
    "rallies": 19,
    "left":  { "shots": 8, "serves": 2 },
    "right": { "shots": 7, "serves": 3 },
    "longestRally": { "index": 3, "shots": 14, "realMs": 8900 },
    "avgShots": 4.1, "avgRealMs": 3200
  }
}
```
- `ball` items: `[fileMs, x, y, confidence, interpolated]`. Only frames where the ball was found, or filled in (`interpolated: true`).
- Pixel coordinates are in the **upright** frame (after rotation).
- Players are `"left"` / `"right"`. Names live only in the app.
- When the format changes, bump `schemaVersion`. The app shows a clear error for versions it doesn't know.

---

## 7. PC server (version 1)
- **FastAPI** on the Windows PC, home network only. One job at a time (simple queue).
- Every endpoint needs `Authorization: Bearer <token>`:
  - `GET /health` → `{ "ok": true, "version": "0.1.0" }`
  - `POST /jobs` (video file + `meta` JSON: type, table corners) → `{ "jobId": "..." }`
  - `GET /jobs/{id}` → `{ "status": "queued|running|done|failed", "progress": 0.42, "error": null }`
  - `GET /jobs/{id}/result` → results JSON (§6)
  - `DELETE /jobs/{id}` → deletes the job's files on the PC

### Security (explain each rule to the developer)
- **Pairing token:** a long random secret, created on the first start and saved outside git. Shown once in the terminal. Compare tokens in constant time. Never log it.
- **Network:** home Wi-Fi only. Windows Firewall rule for **Private** networks only. Never open a port to the internet.
- **Uploads are untrusted input:** size limit (e.g. 4 GB), video files only, ignore the sent file name (use random IDs), check the file with `ffprobe` before analysis, and stream it to disk (never the whole file in RAM).
- **Privacy:** delete the uploaded video after analysis (`KEEP_UPLOADS=false` by default). Videos show friends' faces.
- **Known limitation in v1:** plain HTTP on home Wi-Fi. A later phase adds HTTPS with a certificate **pinned** in the app.

---

## 8. Not in version 1
Score · bounce map · ball speed · shot types and spin · doubles · live mode · recording inside the app · cloud, accounts, sync · player profiles · sharing and export · switching sides inside one video · iPhone.

---

## 9. Phases
Each phase ends with something the developer can **run and see**, a short explanation, a few lines in `docs/LEARNING.md`, and a git commit. **Wait for the developer's OK before starting the next phase.**

### Version 1
0. **Setup:** public GitHub repo with `.gitignore`, a secret scan and a big-file check; a Python venv on the PC with PyTorch (CUDA), OpenCV and ffmpeg, plus a GPU check; a Flutter app skeleton that runs on the Pixel; choose a license (see CLAUDE.md).
1. **Videos 101:** the developer records 3–5 short test clips (§3). Find out how the Pixel saves slow motion (fps, timestamps, rotation, codec) → `docs/video-format.md`. Python: open a video, read frames, save some. A click tool for the 4 table corners → `table.json`. Draw the table and the net line.
2. **Classic ball finder (no training):** find small, moving, round things with OpenCV (frame difference or background subtraction, then filters for size, shape and position). Draw them on the video. Check by hand how often it's right, and explain why it fails.
3. **Labels + your own AI model:** a small labeling tool that shows the Phase 2 guess (**Enter** = OK, **click** = fix, **N** = no ball). Label a few hundred frames from your own videos, from different places, and add OpenTTGames. Train a small **YOLO** detector on the RTX 5060. Test it on a clip it has never seen (precision and recall), and compare with Phase 2. If fast, blurry balls are missed, try a **TrackNet-style** model (3 frames in → heatmap out).
4. **Tracking, rallies and shots:** connect detections over time (remove false ones, fill small gaps). Find serves, shots and rally ends (§2). Write the results JSON (§6). Render a debug video with the trail. Add an `eval` script that compares results with hand-counted clips.
5. **PC server:** §7, with tests (wrong token, file too big, not a video).
6. **Phone app:** §4 and §5: theme, Home, New session, Table corners, Upload & analyze, Result screen (trail in sync with the video), Settings.
7. **Real test + release:** record at the club, fix problems, app icon, signed release APK, README with a short demo GIF (only people who agreed), finish `docs/LEARNING.md`.

### Accuracy targets for v1 (adjust after Phase 3)
- The ball is found in **≥ 90%** of frames where a person can see it.
- Shots per player are within **±5%** of a hand count on test clips.
- **≥ 90%** of rallies are split correctly.

### Later (in this order; each one is optional)
8. **Bounces + bounce map:** find bounces and show dots on a table drawing. Needed for Phase 9.
9. **Automatic score + quick fix:** the AI decides who won each rally; the developer taps to fix mistakes. Rules: games to 11, win by 2, serve changes every 2 points (every point from 10–10).
10. **Ball speed:** a rough km/h, using the table length (2.74 m) for scale.
11. **Shot type + spin guess (experimental):** forehand/backhand and topspin/backspin, guessed from the player's body pose and swing direction. Extended OpenTTGames has shot type labels that can help.
12. **AI on the phone:** export the model (LiteRT/TFLite) and run it in the app. No PC needed, so **friends can use DidPong** on their own phones (check what slow-motion fps their phones have).
13. **Recording inside the app:** one button, plus a "Whole table visible?" check.
14. **Security upgrade:** HTTPS with a pinned certificate, and pairing by QR code.
