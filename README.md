# 🎨 Ascii-Pixel

<p align="center">
  <b>Turning pixels into colourful characters.</b>
  <br/>
  Transforming ordinary videos into colourful ASCII animations while preserving their original RGB colours.
</p>

![Colourful ASCII video running fullscreen](screenshots/ascii_fullscreen.png)

## 📸 Screenshots

| Original frame | Colour ASCII (fullscreen) | White ASCII |
| :---: | :---: | :---: |
| ![Original frame](screenshots/original_frame.png) | ![Colour ASCII](screenshots/ascii_fullscreen.png) | ![White ASCII](screenshots/ascii_white.png) |

## ✨ Features

- 🎨 Original RGB colour preservation
- 🔤 Pixel-to-ASCII conversion
- 🖥️ Borderless fullscreen playback that fills the display edge to edge
- ✂️ Automatically ignores black padding in the source video
- 🎬 Real-time video animation with seamless looping
- ⚙️ Crisp character grid sized to the screen resolution
- ⚡ Smooth frame rendering

## 🛠️ Built With

- Python
- OpenCV
- NumPy
- Pygame

## 📂 Project Structure

```
├── main.py             # Fullscreen colour ASCII player (recommended)
├── eye.py              # Original windowed white ASCII version
├── colour_eye.py       # Original windowed colour ASCII version
├── eye.mp4             # Sample video
├── screenshots/        # Project screenshots
├── requirements.txt    # Python dependencies
└── README.md
```

## 🚀 Run Locally

```bash
# 1. Create and activate a virtual environment
python -m venv .venv
.venv\Scripts\activate        # Windows

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run the fullscreen player
python main.py
```

Press **`Esc`** to exit fullscreen.

> `main.py` detects the real picture inside the video, center-crops it to the
> screen's aspect ratio (so nothing is stretched), and renders the ASCII grid
> at native screen resolution (240 × 90 cells on a 1920 × 1080 display).

---

<p align="center">
  <i>Every pixel tells a story, one character at a time.</i>
</p>
