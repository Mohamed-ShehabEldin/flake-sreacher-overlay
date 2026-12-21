"""Offline, per-photo review. Decisions save immediately, training is explicit."""

import json
from pathlib import Path

from PyQt5.QtCore import QPointF, QRectF, Qt, QThread, pyqtSignal
from PyQt5.QtGui import QColor, QImage, QPainter, QPen, QPolygonF
from PyQt5.QtWidgets import (
    QCheckBox, QComboBox, QDialog, QDoubleSpinBox, QFileDialog,
    QFormLayout, QHBoxLayout, QInputDialog, QLabel, QMessageBox, QProgressDialog,
    QPushButton, QVBoxLayout, QWidget,
)

from .local_detector import LocalDetector, version_name
from .library import library_root, display_name
from .training.review import (
    check_destination, compare, fit, make_review, outline, read_record,
    sample, save_model, save_review, short_name, suggest_pending, verify_samples,
)


class Job(QThread):
    progress = pyqtSignal(int, int)

    def __init__(self, fn):
        super().__init__()
        self.fn = fn
        self.error = None

    def update(self, current, total):
        if self.isInterruptionRequested():
            raise InterruptedError()
        self.progress.emit(current, total)

    def run(self):
        try:
            self.result = self.fn(self.update)
        except Exception as exc:
            self.error = exc


def run_job(parent, title, fn):
    dialog = QProgressDialog(title, "Cancel", 0, 0, parent)
    dialog.setWindowTitle("Local flake review")
    dialog.setMinimumDuration(0)
    dialog.setAutoClose(False)
    job = Job(fn)

    def update(current, total):
        dialog.setMaximum(total)
        dialog.setValue(current)

    job.progress.connect(update)
    job.finished.connect(dialog.accept)
    dialog.canceled.connect(job.requestInterruption)
    job.start()
    dialog.exec_()
    if job.isRunning():
        job.requestInterruption()
    job.wait()
    if job.error:
        raise job.error
    return job.result


class ImageView(QWidget):
    selected = pyqtSignal(list)

    def __init__(self):
        super().__init__()
        self.setMinimumSize(180, 160)
        self.setCursor(Qt.CrossCursor)
        self.image = None

    def display(self, image, rect, xy, points):
        self.image, self.source = image, rect
        self.xy, self.points = xy, points
        self.update()

    def viewport(self):
        scale = min(self.width()/self.source.width(), self.height()/self.source.height())
        w, h = self.source.width()*scale, self.source.height()*scale
        return QRectF((self.width()-w)/2, (self.height()-h)/2, w, h)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.fillRect(self.rect(), QColor("#19272e"))
        if self.image is None:
            return
        frame = self.viewport()
        painter.setRenderHint(QPainter.SmoothPixmapTransform)
        painter.drawImage(frame, self.image, self.source)
        if self.xy is None:
            return
        scale = frame.width()/self.source.width()
        painter.setClipRect(frame)
        painter.translate(frame.topLeft() - self.source.topLeft()*scale)
        painter.scale(scale, scale)
        painter.setRenderHint(QPainter.Antialiasing)
        for color, width in ((Qt.black, 3.5), (Qt.white, 1.6)):
            painter.setPen(QPen(color, width/scale))
            if self.points:
                painter.drawPolygon(QPolygonF([QPointF(*p) for p in self.points]))
            painter.drawEllipse(QPointF(*self.xy), 5/scale, 5/scale)

    def mousePressEvent(self, event):
        if self.image is None or event.button() != Qt.LeftButton:
            return
        frame = self.viewport()
        if frame.contains(event.localPos()):
            point = self.source.topLeft() + (event.localPos()-frame.topLeft()) * (
                self.source.width()/frame.width())
            self.selected.emit([min(self.image.width()-1, int(point.x())),
                                min(self.image.height()-1, int(point.y()))])


def button(text, fn):
    control = QPushButton(text)
    control.setAutoDefault(False)
    control.clicked.connect(fn)
    return control


def open_review(parent, create, name=None):
    try:
        if create:
            source = QFileDialog.getExistingDirectory(parent, "Photos for one target and magnification")
            if not source:
                return
            target, ok = QInputDialog.getText(
                parent, "Name your model", "Material, layers and objective (e.g. Few-layer graphene 5×)",
                text=Path(source).name)
            if not ok:
                return
            folder = library_root()
            if parent.expert:
                folder = QFileDialog.getExistingDirectory(
                    parent, "Save reviews and models outside the photo folder", str(folder))
                if not folder:
                    return
            check_destination(folder, source)
            path = Path(folder) / f"{short_name(target)}-{version_name()}.review.json"
            project = run_job(parent, "Finding candidate flakes…",
                              lambda progress: make_review(source, target, progress=progress))
            save_review(path, project)
        else:
            if not name:
                name, _ = QFileDialog.getOpenFileName(
                    parent, "Open saved review", str(library_root()), "Reviews (*.review.json)")
            if not name:
                return
            path = Path(name)
            project = json.loads(path.read_text(encoding="utf-8"))
            if project.get("format") != "flake-review-v1" or not project["images"]:
                raise ValueError("Expected a .review.json file")
            if not Path(project["source"]).is_dir():
                source = QFileDialog.getExistingDirectory(parent, "Locate the original photo folder")
                if not source:
                    return
                project = run_job(parent, "Verifying photos…",
                                  lambda progress: make_review(source, project["target"], project, progress))
                save_review(path, project)
        review = ReviewDialog(path, project, parent, expert=parent.expert)
        review.exec_()
        review.deleteLater()
        return review.selected_model
    except InterruptedError:
        return
    except Exception as exc:
        QMessageBox.warning(parent, "Could not open review", str(exc))


class ReviewDialog(QDialog):
    def __init__(self, path, project, parent=None, expert=False):
        super().__init__(parent)
        self.path, self.project = Path(path), project
        self.expert = expert
        self.saved_model = self.selected_model = None
        check_destination(self.path.parent, project["source"])
        self.setWindowTitle("Review · " + display_name(path))
        self.resize(1010, 650)
        root = QVBoxLayout(self)
        root.setContentsMargins(18, 16, 18, 16)
        root.setSpacing(12)
        nav = QHBoxLayout()
        root.addLayout(nav)
        self.files = QComboBox()
        self.files.activated.connect(self.go)
        nav.addWidget(button("Previous", lambda: self.go(self.index-1)))
        nav.addWidget(self.files, 1)
        nav.addWidget(button("Next", lambda: self.go(self.index+1)))
        self.counter = QLabel()
        nav.addWidget(self.counter)
        if expert:
            nav.addWidget(button("Refresh folder", self.refresh_folder))
        note = QLabel("Select the intended flake in either view to correct the suggestion. "
                      "Confirm its identity only. The outline is approximate.")
        note.setWordWrap(True)
        root.addWidget(note)
        views = QHBoxLayout()
        root.addLayout(views, 1)
        self.field, self.detail = ImageView(), ImageView()
        for view in (self.field, self.detail):
            views.addWidget(view)
            view.selected.connect(self.select)
        options = QHBoxLayout()
        root.addLayout(options)
        self.marks = QCheckBox("Outline and sample point")
        self.marks.setChecked(True)
        self.marks.toggled.connect(self.render)
        options.addWidget(self.marks)
        self.colors = QLabel()
        self.colors.setVisible(expert)
        options.addStretch()
        options.addWidget(self.colors)
        actions = QHBoxLayout()
        root.addLayout(actions)
        self.yes = button("Confirm flake", lambda: self.decide("yes"))
        self.yes.setStyleSheet("background:#086759;color:white;padding:7px 14px;border-radius:4px")
        actions.addWidget(self.yes)
        if expert:
            actions.addWidget(button("Reject this patch", lambda: self.decide("no")))
        actions.addWidget(button("Skip photo", lambda: self.decide("unsure")))
        actions.addWidget(button("Clear photo labels", self.clear_labels))
        actions.addStretch()
        self.status = QLabel()
        actions.addWidget(self.status)
        tools = QHBoxLayout()
        root.addLayout(tools)
        if expert:
            tools.addWidget(button("Suggest for pending…", self.suggest))
            tools.addWidget(button("Compare methods", self.compare_methods))
        self.train_button = button("Train new version…" if expert else "Train and save", self.train)
        tools.addWidget(self.train_button)
        self.use_button = button("Use in Find", self.use_saved)
        self.use_button.hide()
        tools.addWidget(self.use_button)
        tools.addStretch()
        tools.addWidget(button("Close", self.accept))
        self.info = QLabel("Confirm at least one flake, then train and save. "
                           "Each run creates a separate model.")
        self.info.setWordWrap(True)
        self.info.setTextFormat(Qt.PlainText)
        self.info.setTextInteractionFlags(Qt.TextSelectableByMouse)
        root.addWidget(self.info)
        self.index = 0
        self.load_first()

    def load_first(self):
        self.rows = self.project["images"]
        self.files.clear()
        self.files.addItems([r["name"] for r in self.rows])
        self.load(next((i for i, r in enumerate(self.rows) if r["decision"] == "pending"), 0))

    def use_saved(self):
        self.selected_model = self.saved_model
        self.accept()

    def load(self, index):
        index %= len(self.rows)
        record = self.rows[index]
        bgr = read_record(self.project, record)
        self.index, self.row, self.bgr = index, record, bgr
        self.files.setCurrentIndex(index)
        h, w = bgr.shape[:2]
        self.image = QImage(bgr.data, w, h, bgr.strides[0], QImage.Format_BGR888)
        self.xy = record["xy"]
        self.render()

    def go(self, index):
        try:
            self.load(index)
        except Exception as exc:
            self.files.setCurrentIndex(self.index)
            QMessageBox.warning(self, "Cannot display this photo", str(exc))

    def select(self, xy):
        self.xy = xy
        self.render()

    def render(self):
        h, w = self.bgr.shape[:2]
        points = outline(self.bgr, self.xy, self.row["bg"]) if self.marks.isChecked() else []
        xy = self.xy if self.marks.isChecked() else None
        self.field.display(self.image, QRectF(0, 0, w, h), xy, points)
        size = max(1, min(w, h)//5)
        x, y = self.xy
        detail = QRectF(max(0, min(w-size, x-size//2)), max(0, min(h-size, y-size//2)), size, size)
        self.detail.display(self.image, detail, xy, points)
        self.colors.setText(f"Patch RGB {sample(self.bgr, self.xy)}    Border RGB {self.row['bg']}")
        state = self.row["decision"] if self.xy == self.row["xy"] else "unconfirmed"
        labels = {"yes": "Confirmed", "no": "Rejected", "unsure": "Skipped",
                  "pending": "Awaiting review", "unconfirmed": "Confirm this change"}
        self.status.setText(labels[state] + (f" · {len(self.row['rejected'])} rejected" if self.expert else ""))
        yes = sum(r["decision"] == "yes" for r in self.rows)
        self.train_button.setEnabled(yes > 0 and state != "unconfirmed")
        self.counter.setText(f"{self.index+1} / {len(self.rows)}  ·  {yes} confirmed")

    def commit(self, new):
        records = self.rows.copy()
        records[self.index] = new
        try:
            save_review(self.path, dict(self.project, images=records))
        except Exception as exc:
            QMessageBox.warning(self, "Could not save decision", str(exc))
            return False
        self.rows[self.index] = self.row = new
        if self.saved_model is not None:
            self.saved_model = None
            self.use_button.hide()
            self.info.setText("Review updated. Train again to include these changes in a new model.")
        self.render()
        return True

    def clear_labels(self):
        self.commit(dict(self.row, decision="pending", rejected=[]))

    def decide(self, decision):
        rgb = sample(self.bgr, self.xy)
        rejected = [p for p in self.row["rejected"] if p["xy"] != self.xy]
        if decision == "no":
            rejected.append(dict(xy=self.xy, rgb=rgb))
        new = dict(self.row, decision=decision, xy=self.xy, rgb=rgb, rejected=rejected)
        if decision == "no" and self.row["decision"] == "yes" and self.xy != self.row["xy"]:
            new = dict(self.row, rejected=rejected)
            self.xy = self.row["xy"]
        if self.commit(new) and decision != "no":
            pending = [(self.index+j) % len(self.rows) for j in range(1, len(self.rows))]
            for index in pending:
                if self.rows[index]["decision"] == "pending":
                    self.go(index)
                    break

    def refresh_folder(self):
        try:
            current = self.project
            updated = run_job(self, "Checking original photos and proposing new ones…",
                              lambda progress: make_review(current["source"], current["target"],
                                                           current, progress))
            save_review(self.path, updated)
            self.project = updated
            self.load_first()
        except InterruptedError:
            pass
        except Exception as exc:
            QMessageBox.warning(self, "Could not refresh", str(exc))

    def suggest(self):
        name, _ = QFileDialog.getOpenFileName(
            self, "Suggest only for pending photos", str(self.path.parent), "Local model (*.flake.json)")
        if not name:
            return
        try:
            model = LocalDetector.load(name)
            updated, count = run_job(self, "Looking for matching regions…",
                                     lambda progress: suggest_pending(self.project, model, progress))
            save_review(self.path, updated)
            self.project = updated
            self.load_first()
            self.info.setText(f"{count} pending suggestions updated using {Path(name).name}. "
                              "Photos without a match kept their previous suggestion.")
        except InterruptedError:
            pass
        except Exception as exc:
            QMessageBox.warning(self, "Could not suggest candidates", str(exc))

    def compare_methods(self):
        try:
            results = run_job(self, "Leaving one confirmed image out per test…",
                              lambda progress: compare(self.project, progress))
            lines = []
            for mode in ("rgb", "contrast"):
                hits = sum(row[mode]["largest_hit"] for row in results)
                regions = sum(row[mode]["regions"] for row in results)
                lines.append(f"{mode.upper()}   {hits}/{len(results)} largest-region hits, {regions} total regions")
            self.info.setText("   •   ".join(lines) + "\nHeld out by photo at grid 5, without size filters. "
                              "Other regions are unreviewed. This cannot establish accuracy.")
        except InterruptedError:
            pass
        except Exception as exc:
            QMessageBox.warning(self, "Could not compare models", str(exc))

    def train(self):
        if not self.expert:
            self.train_version("rgb", 0, 0, 0)
            return
        dialog = QDialog(self)
        dialog.setWindowTitle("New local model version")
        form = QFormLayout(dialog)
        form.addRow("Target", QLabel(self.project["target"]))
        mode = QComboBox()
        mode.addItems(["RGB", "Contrast relative to frame border"])
        form.addRow("Colour features", mode)
        note = QLabel("Optional size filter on region bounding boxes. Leave at zero to disable. "
                      "Use calibration for the actual image or capture resolution.")
        note.setWordWrap(True)
        form.addRow(note)
        sizes = []
        for name in ("Calibration (µm/px)", "Minimum width (µm)", "Minimum height (µm)"):
            spin = QDoubleSpinBox()
            spin.setDecimals(5)
            spin.setRange(0, 1e6)
            form.addRow(name, spin)
            sizes.append(spin)
        form.addRow(button("Cancel", dialog.reject), button("Train and save", dialog.accept))
        if dialog.exec_() != QDialog.Accepted:
            dialog.deleteLater()
            return
        self.train_version(("rgb", "contrast")[mode.currentIndex()], *(s.value() for s in sizes))
        dialog.deleteLater()

    def train_version(self, mode, calibration, width, height):
        try:
            run_job(self, "Verifying source photos…", lambda progress: verify_samples(self.project, progress))
            model = fit(self.project, mode, calibration, width, height)
            root = self.path.parent if self.expert else library_root()
            path = save_model(root / "models", self.project, model)
            self.saved_model = path
            self.use_button.show()
            self.info.setText(f"Saved {display_name(path)}. Your active model is unchanged.\n{path}")
        except InterruptedError:
            return
        except Exception as exc:
            QMessageBox.warning(self, "Could not train model", str(exc))
