# Copyright (c) 2025 Jifeng Wu
# Licensed under the MIT License. See LICENSE file in the project root for full license information.

from __future__ import division

import os
import sys
import cv2
import numpy as np
from typing import Optional, Tuple

from pyqtcompat import (
    QApplication, QWidget, QLabel, QPushButton, QSlider, QVBoxLayout,
    QHBoxLayout, QFileDialog, QCheckBox,
    QPixmap, QImage,
    QT_ALIGN_CENTER, QT_HORIZONTAL,
    QT_KEEP_ASPECT_RATIO, QT_SMOOTH_TRANSFORMATION,
    Format_RGB888,
    exec_qapplication,
)

def hwc_bgr_888_to_qpixmap(cv_img):
    # type: (np.ndarray) -> QPixmap
    """Convert OpenCV image to QPixmap."""
    rgb = cv2.cvtColor(cv_img, cv2.COLOR_BGR2RGB)
    qimg = QImage(rgb.data, rgb.shape[1], rgb.shape[0], rgb.strides[0], Format_RGB888)
    return QPixmap.fromImage(qimg)

def overlay_grid(img, grid_step=50, color=(0, 255, 0), thickness=1):
    # type: (np.ndarray, int, tuple, int) -> np.ndarray
    grid_img = img.copy()
    h, w = grid_img.shape[:2]
    for x in range(0, w, grid_step):
        cv2.line(grid_img, (x, 0), (x, h), color, thickness)
    for y in range(0, h, grid_step):
        cv2.line(grid_img, (0, y), (w, y), color, thickness)
    return grid_img

def perspective_warp(img, tl, tr, br, bl):
    # type: (np.ndarray, Tuple[float, float], Tuple[float, float], Tuple[float, float], Tuple[float, float]) -> np.ndarray
    """Apply a perspective warp to *img* using four corner (dx, dy) offsets."""
    h, w = img.shape[:2]
    src = np.float32([[0, 0], [w - 1, 0], [w - 1, h - 1], [0, h - 1]])
    dst = np.float32([
        [        tl[0],         tl[1]],
        [w - 1 + tr[0],         tr[1]],
        [w - 1 + br[0], h - 1 + br[1]],
        [        bl[0], h - 1 + bl[1]],
    ])
    M = cv2.getPerspectiveTransform(src, dst)
    warped = cv2.warpPerspective(img, M, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    return warped

class ImSkewer(QWidget):
    __slots__ = (
        'image', 'display_image',
        'label', 'open_button', 'save_button', 'reset_button',
        'checkbox_grid',
        'sld_tl_x', 'sld_tl_y',
        'sld_tr_x', 'sld_tr_y',
        'sld_br_x', 'sld_br_y',
        'sld_bl_x', 'sld_bl_y',
    )

    def __init__(self):
        # type: () -> None
        super(ImSkewer, self).__init__()
        self.setWindowTitle("Image Skewer")
        self.resize(900, 700)
        self.image = None  # Original loaded image (BGR)
        self.display_image = None

        # Main Image Display
        self.label = QLabel("Open an image to begin.")
        self.label.setAlignment(QT_ALIGN_CENTER)
        self.label.setMinimumHeight(360)
        self.open_button = QPushButton("Open Image")
        self.save_button = QPushButton("Save Skewed Image")
        self.save_button.setEnabled(False)
        self.reset_button = QPushButton("Reset")

        self.checkbox_grid = QCheckBox("Show Grid Overlay")
        self.checkbox_grid.setChecked(False)

        # Corner sliders: for each corner, two sliders (x/y)
        self.sld_tl_x = QSlider(QT_HORIZONTAL)
        self.sld_tl_x.setMinimum(-100); self.sld_tl_x.setMaximum(100); self.sld_tl_x.setValue(0)
        self.sld_tl_y = QSlider(QT_HORIZONTAL)
        self.sld_tl_y.setMinimum(-100); self.sld_tl_y.setMaximum(100); self.sld_tl_y.setValue(0)

        self.sld_tr_x = QSlider(QT_HORIZONTAL)
        self.sld_tr_x.setMinimum(-100); self.sld_tr_x.setMaximum(100); self.sld_tr_x.setValue(0)
        self.sld_tr_y = QSlider(QT_HORIZONTAL)
        self.sld_tr_y.setMinimum(-100); self.sld_tr_y.setMaximum(100); self.sld_tr_y.setValue(0)

        self.sld_br_x = QSlider(QT_HORIZONTAL)
        self.sld_br_x.setMinimum(-100); self.sld_br_x.setMaximum(100); self.sld_br_x.setValue(0)
        self.sld_br_y = QSlider(QT_HORIZONTAL)
        self.sld_br_y.setMinimum(-100); self.sld_br_y.setMaximum(100); self.sld_br_y.setValue(0)

        self.sld_bl_x = QSlider(QT_HORIZONTAL)
        self.sld_bl_x.setMinimum(-100); self.sld_bl_x.setMaximum(100); self.sld_bl_x.setValue(0)
        self.sld_bl_y = QSlider(QT_HORIZONTAL)
        self.sld_bl_y.setMinimum(-100); self.sld_bl_y.setMaximum(100); self.sld_bl_y.setValue(0)

        # Layouts
        layout = QVBoxLayout()
        layout.addWidget(self.label)
        layout.addWidget(self.checkbox_grid)

        # Top-Left controls
        tl_layout = QHBoxLayout()
        tl_layout.addWidget(QLabel("Top-Left X:"))
        tl_layout.addWidget(self.sld_tl_x)
        tl_layout.addWidget(QLabel("Y:"))
        tl_layout.addWidget(self.sld_tl_y)
        layout.addLayout(tl_layout)

        # Top-Right controls
        tr_layout = QHBoxLayout()
        tr_layout.addWidget(QLabel("Top-Right X:"))
        tr_layout.addWidget(self.sld_tr_x)
        tr_layout.addWidget(QLabel("Y:"))
        tr_layout.addWidget(self.sld_tr_y)
        layout.addLayout(tr_layout)

        # Bottom-Right controls
        br_layout = QHBoxLayout()
        br_layout.addWidget(QLabel("Bottom-Right X:"))
        br_layout.addWidget(self.sld_br_x)
        br_layout.addWidget(QLabel("Y:"))
        br_layout.addWidget(self.sld_br_y)
        layout.addLayout(br_layout)

        # Bottom-Left controls
        bl_layout = QHBoxLayout()
        bl_layout.addWidget(QLabel("Bottom-Left X:"))
        bl_layout.addWidget(self.sld_bl_x)
        bl_layout.addWidget(QLabel("Y:"))
        bl_layout.addWidget(self.sld_bl_y)
        layout.addLayout(bl_layout)

        # Open/Save Buttons
        btns_layout = QHBoxLayout()
        btns_layout.addWidget(self.open_button)
        btns_layout.addWidget(self.save_button)
        btns_layout.addWidget(self.reset_button)
        layout.addLayout(btns_layout)

        self.setLayout(layout)

        # Signals
        self.open_button.clicked.connect(self.open_image)
        self.save_button.clicked.connect(self.save_image)
        self.reset_button.clicked.connect(self.reset_sliders)
        # Connect all sliders
        for sld in [
            self.sld_tl_x, self.sld_tl_y,
            self.sld_tr_x, self.sld_tr_y,
            self.sld_br_x, self.sld_br_y,
            self.sld_bl_x, self.sld_bl_y
        ]:
            sld.valueChanged.connect(self.update_image)
        self.checkbox_grid.stateChanged.connect(self.update_image)

    def open_image(self):
        # type: () -> None
        fname, _ = QFileDialog.getOpenFileName(self, "Open image file", "", "Images (*.png *.jpg *.jpeg *.bmp)")
        if fname:
            self.image = cv2.imread(fname)
            self.reset_sliders()
            self.save_button.setEnabled(True)
            self.update_image()

    def reset_sliders(self):
        # type: () -> None
        self.sld_tl_x.setValue(0)
        self.sld_tl_y.setValue(0)
        self.sld_tr_x.setValue(0)
        self.sld_tr_y.setValue(0)
        self.sld_br_x.setValue(0)
        self.sld_br_y.setValue(0)
        self.sld_bl_x.setValue(0)
        self.sld_bl_y.setValue(0)

    def get_processed_image(self, with_grid=True):
        # type: (bool) -> Optional[np.ndarray]
        if self.image is None:
            return None

        max_shift = min(self.image.shape[1], self.image.shape[0]) // 3
        tl = (self.sld_tl_x.value() * max_shift / 100, self.sld_tl_y.value() * max_shift / 100)
        tr = (self.sld_tr_x.value() * max_shift / 100, self.sld_tr_y.value() * max_shift / 100)
        br = (self.sld_br_x.value() * max_shift / 100, self.sld_br_y.value() * max_shift / 100)
        bl = (self.sld_bl_x.value() * max_shift / 100, self.sld_bl_y.value() * max_shift / 100)
        out = perspective_warp(self.image, tl, tr, br, bl)
        if with_grid:
            out = overlay_grid(out)
        return out

    def update_image(self):
        # type: () -> None
        if self.image is None:
            return
        out = self.get_processed_image(self.checkbox_grid.isChecked())
        self.display_image = out
        pixmap = hwc_bgr_888_to_qpixmap(out)
        scaled = pixmap.scaled(self.label.size(), QT_KEEP_ASPECT_RATIO,
                               QT_SMOOTH_TRANSFORMATION)
        self.label.setPixmap(scaled)

    def save_image(self):
        # type: () -> None
        if self.display_image is not None:
            fname, selected_filter = QFileDialog.getSaveFileName(
                self, "Save image", "", "PNG Image (*.png);;JPEG Image (*.jpg *.jpeg)"
            )
            if fname:
                img_to_save = self.get_processed_image(False)

                # Handle missing extension
                ext = os.path.splitext(fname)[1]
                if ext == "":
                    # Map selected filter to extension:
                    if "PNG" in selected_filter:
                        fname += ".png"
                    elif "JPEG" in selected_filter:
                        fname += ".jpg"
                    else:
                        fname += ".png"

                # Write image (OpenCV needs BGR, but your image is already in BGR)
                cv2.imwrite(fname, img_to_save)

    def resizeEvent(self, event):  # type: (object) -> None
        self.update_image()
        super(ImSkewer, self).resizeEvent(event)

if __name__ == '__main__':
    app = QApplication(sys.argv)
    win = ImSkewer()
    win.show()
    sys.exit(exec_qapplication(app))