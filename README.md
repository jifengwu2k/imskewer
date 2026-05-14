# `imskewer`

A Qt GUI tool for interactively applying perspective warps to images by dragging each corner independently.

## Features

- **Open** common image formats (PNG, JPEG, BMP)
- **Adjust each corner** independently via X/Y sliders for Top-Left, Top-Right, Bottom-Right, and Bottom-Left
- **Real-time preview** — the warped result updates instantly as you move a slider
- **Grid overlay toggle** to help with alignment
- **Auto-scaling** display that maintains aspect ratio
- **Save** the warped image to disk (without the grid overlay)

## Example Use Cases

- Straightening skewed document photos or scans
- Correcting perspective distortion from off-angle photography
- Creating artistic perspective effects
- Aligning textures before compositing

## Requirements

- Python 2.7+
- [pyqtcompat](https://pypi.org/project/pyqtcompat/)
- A supported Qt binding:
  - [PyQt6](https://pypi.org/project/PyQt6/)
  - [PySide6](https://pypi.org/project/PySide6/)
  - [PyQt5](https://pypi.org/project/PyQt5/)
  - [PySide2](https://pypi.org/project/PySide2/)
  - [PyQt4](https://pypi.org/project/PyQt4/)
  - [PySide](https://pypi.org/project/PySide/)
- [OpenCV](https://pypi.org/project/opencv-python/)
- [NumPy](https://pypi.org/project/numpy/)

## Usage

```bash
python imskewer.py
```

1. Click **Open Image** and select an image file.
2. Use the **sliders** for each corner to adjust the perspective warp:
   - **Top-Left X/Y** — move the top-left corner
   - **Top-Right X/Y** — move the top-right corner
   - **Bottom-Right X/Y** — move the bottom-right corner
   - **Bottom-Left X/Y** — move the bottom-left corner
3. Toggle **Show Grid Overlay** to help with visual alignment (the grid is not included in the saved output).
4. Click **Save Skewed Image** to export the result.

### Slider Values

Each slider ranges from **-100 to +100**, representing a percentage of the maximum allowed shift (one-third of the smaller image dimension). This ensures sliders behave consistently across images of any size.

## How It Works

The tool uses OpenCV's `cv2.getPerspectiveTransform()` to compute a perspective transformation matrix from the four source corners (the original image bounds) to the four destination corners (offset by the slider values). The transformation is applied via `cv2.warpPerspective()`.

```
Source corners:                 Destination corners (sliders applied):
  (0, 0)    (w-1, 0)              (0+dx_tl, 0+dy_tl)    (w-1+dx_tr, 0+dy_tr)
    +-----------+                    +-----------+
    |           |                    |           |
    |   Image   |         →          |  Warped   |
    |           |                    |           |
    +-----------+                    +-----------+
  (0, h-1)  (w-1, h-1)           (0+dx_bl, h-1+dy_bl)  (w-1+dx_br, h-1+dy_br)
```

## Contributing

Contributions are welcome! Please submit pull requests or open issues on the GitHub repository.

## License

This project is licensed under the [MIT License](LICENSE).
