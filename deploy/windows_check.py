"""Exercise the installed app using real Windows widgets and a synthetic frame."""

import faulthandler
from pathlib import Path
import sys

import numpy as np
from PyQt5.QtCore import QEvent
from PyQt5.QtWidgets import QApplication

from flake_searcher.main_window import MainWindow
from flake_searcher.local_detector import LocalDetector
from flake_searcher.paths import PROJECT_ROOT, MODELS_ROOT


def main():
    faulthandler.enable()
    assert sys.platform == "win32" and sys.maxsize > 2**32
    assert PROJECT_ROOT == Path(sys.argv[1]).resolve(), PROJECT_ROOT
    print("Checking the installed application in", PROJECT_ROOT, flush=True)
    from tensorflow import keras

    starters = sorted((PROJECT_ROOT / "models/starters").glob("*.flake.json"))
    networks = sorted(MODELS_ROOT.glob("*.h5"))
    assert len(starters) == 8 and len(networks) == 6, "Missing bundled models"
    for path in starters:
        LocalDetector.load(path)
    for path in networks:
        keras.models.load_model(str(path), compile=False)
    print("Loaded 8 colour models and 6 neural networks.", flush=True)
    app = QApplication([])
    assert app.platformName() == "windows"
    window = MainWindow()
    try:
        assert window.tab_widget.count() == 4
        for i in range(window.tab_widget.count()):
            window.tab_widget.setCurrentIndex(i)
            app.processEvents()
            assert window.tab_widget.currentWidget().isVisible()
        from flake_searcher.chip_dialog import ChipDialog
        from PyQt5.QtTest import QTest
        from PyQt5.QtCore import Qt
        edge = np.full((128, 240, 3), [200, 110, 152], np.uint8)
        edge[:, :50] = 10
        scan = window.autoscan_tab
        window.tab_widget.setCurrentWidget(scan)
        scan.smart_btn.click()
        app.processEvents()
        assert scan.boundary.isVisibleTo(scan) and not scan.x_multible.isVisibleTo(scan)
        scan.regular_btn.click()
        assert scan.x_multible.isVisibleTo(scan) and not scan.smart_box.isVisibleTo(scan)
        plan = ChipDialog(window, edge, "test")
        plan.show()
        app.processEvents()
        QTest.mouseClick(plan.image, Qt.LeftButton)
        assert plan.plan and not plan.start.isEnabled()
        plan.review.click()
        plan.confirm.setChecked(True)
        assert plan.start.isEnabled()
        plan.reject()
        plan.deleteLater()
        print("Chip calibration and travel confirmation passed.", flush=True)
        find = window.A_Eye_Tab
        window.tab_widget.setCurrentWidget(find)
        for slot, target in enumerate(("gr-monolayer-5x", "gr-good_for_gate-5x")):
            path = PROJECT_ROOT / "models/starters" / (target + ".flake.json")
            find.select_model(str(path), second=bool(slot))
            assert find.info.property("statusState") == "connected", find.info.text()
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
        print("PASS - All four tabs opened and both graphene detectors matched the test image.")
        print("No hardware was connected. Camera capture and stage movement still require lab checks.")
    finally:
        window.close()
        window.deleteLater()
        app.sendPostedEvents(None, QEvent.DeferredDelete)
        app.processEvents()
        print("Closed native Qt windows.", flush=True)


if __name__ == "__main__":
    main()
