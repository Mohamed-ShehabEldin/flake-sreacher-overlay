"""Exercise the installed app using real Windows widgets and a synthetic frame."""

import os
from pathlib import Path
import sys

import numpy as np
from PyQt5.QtWidgets import QApplication

from flake_searcher.main_window import MainWindow
from flake_searcher.paths import PROJECT_ROOT


def main():
    assert sys.platform == "win32" and sys.maxsize > 2**32
    assert PROJECT_ROOT == Path(os.environ["APP_ROOT"]).resolve(), PROJECT_ROOT
    app = QApplication([])
    assert app.platformName() == "windows"
    window = MainWindow()
    try:
        for i in range(window.tab_widget.count()):
            window.tab_widget.setCurrentIndex(i)
            app.processEvents()
            assert window.tab_widget.currentWidget().isVisible()
        find = window.A_Eye_Tab
        window.tab_widget.setCurrentWidget(find)
        for slot, target in enumerate(("gr-monolayer-5x", "gr-good_for_gate-5x")):
            path = PROJECT_ROOT / "models/starters" / (target + ".flake.json")
            find.select_model(str(path), second=bool(slot))
        app.processEvents()
        assert find.pipeline.second_model is not None, find.info.text()
        image = np.full((401, 607, 3), [91, 108, 220], np.uint8)
        image[50:105, 100:140] = [93, 98, 217]
        image[250:320, 400:470] = [96, 98, 198]
        result = find.pipeline.test(image, ratio=5, radius=2)
        assert result[2]["matches"] == "AB", result[2]
        find._show_result(*result)
        app.processEvents()
        assert not find.graphicsView.grab().isNull()
        print("Native Qt tabs and dual detection passed", PROJECT_ROOT, result[2])
    finally:
        window.close()
        app.processEvents()


if __name__ == "__main__":
    main()
