"""X11 integration. Run via tests/window, or under a private Xvfb + Openbox."""
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import os
import subprocess as sp
import time
import wave


def x(*args):
    return sp.check_output(["xdotool", *map(str, args)], timeout=12, text=True).strip()


def state(path):
    data = json.loads(path.read_text())
    layout = json.loads(data["layout"])
    return data, json.loads(layout["docked"])[2], json.loads(layout["floating"])["windows"]


def run(work, variant):
    config = work / "alsoft.conf"
    audio = work / "studio.wav"
    metrics = work / (variant + ".metrics")
    log = work / (variant + ".log")
    config.write_text("[general]\nsample-type=int16\nchannels=stereo\nfrequency=48000\n"
                      f"dither=false\n[wave]\nfile={audio}\n")
    env = dict(os.environ, XDG_STATE_HOME=str(work), ALSOFT_DRIVERS="wave",
               ALSOFT_CONF=str(config), FERRON_NATIVE_HANDLE_METRICS_PATH=str(metrics))
    args = ["target/studio"]
    if variant != "edit":
        args.append("--mute")
    if variant == "floating":
        args += ["--floating", "--system-frame"]
    if variant == "discard":
        args += ["--no-save"]
    if variant == "reset":
        args += ["--reset-layout"]
    with log.open("wb") as output:
        proc = sp.Popen(args, stdout=output, stderr=output, env=env)
        try:
            w = x("search", "--sync", "--onlyvisible", "--all", "--pid", proc.pid,
                  "--limit", 1, "--name", "^Ferrebar Studio$")
            x("windowfocus", w)
            # Window visibility precedes swapchain and first glyph upload.
            time.sleep(1.25)

            def capture(name):
                time.sleep(.29)
                sp.run(["import", "-window", w, f"target/{name}.png"], check=True, timeout=6)
                return sp.check_output(["import", "-window", w, "-depth", "8", "rgb:-"], timeout=6)

            def move(px, py):
                x("mousemove", "--window", w, px, py, "sleep", .12)

            def click(px, py, button=1):
                move(px, py)
                x("click", button)
                time.sleep(.2)

            def drag(a, b, c, d, preview=None, cancel=False):
                move(a, b)
                x("mousedown", 1)
                move(c, d)
                if preview:
                    capture(preview)
                if cancel:
                    x("key", "Escape")
                x("mouseup", 1)
                time.sleep(.25)

            if variant == "edit":
                base = capture("studio")
                assert len(base) == 932 * 636 * 3 and len(set(base)) > 128
                click(442, 480)  # play through OpenAL Soft's wave device
                time.sleep(.6)
                click(494, 480)  # second track
                time.sleep(.6)
                click(442, 480)
                assert capture("track") != base
                click(167, 74)
                assert capture("settings") != base
                click(278, 74)
                capture("game")
                click(64, 74)
                click(885, 74)
                capture("code")
                click(714, 128)
                click(714, 128, 3)
                capture("menu")
                x("key", "Escape")
                drag(227, 350, 261, 350)
                resized = capture("resize")
                x("key", "ctrl+z")
                drag(720, 128, 440, 540, "split-guide")
                assert capture("split") != resized
                x("key", "ctrl+z")
                drag(720, 128, 440, 350, cancel=True)
                click(767, 617)
                capture("free")
                click(880, 617)
                drag(720, 128, 440, 350, "dock-guide")
                merged = capture("merged")
                click(278, 128)
                assert capture("tabs") != merged
            elif variant == "restore":
                capture("restored")
                x("windowsize", "--sync", w, 360, 580)
                assert len(capture("compact")) == 360 * 580 * 3
                x("windowsize", "--sync", w, 932, 636)
                capture("wide")
            elif variant == "floating":
                # Flood one floating header with motion. A release in the same
                # batch must use the final position, including after snapping.
                move(71, 154)
                x("mousedown", 1)
                burst = []
                for i in range(300):
                    burst.extend(["mousemove", "--window", w, 110 + i, 154 + i % 60])
                x(*burst, "mousemove", "--window", w, 440, 350, "mouseup", 1)
                capture("floating")
                click(905, 22)
                capture("dark")
            elif variant == "discard":
                click(878, 616)
                click(280, 75)
            elif variant == "reset":
                time.sleep(.7)
            x("key", "ctrl+q")
            assert proc.wait(timeout=8) == 0
        finally:
            if proc.poll() is None:
                proc.kill()
                proc.wait()
            report = log.read_text()
            print(variant, report, flush=True)
        assert "Validation Error" not in report and "VUID-" not in report
        if variant == "reset":
            assert int(report.split("frames=")[1].split()[0]) <= 6, "unexpected idle redraw loop"
        if variant == "corrupt":
            assert "Layout rejected" in report
        assert "live_handles=0" in metrics.read_text().splitlines()
        if variant == "edit":
            assert "track=1" in report
            with wave.open(str(audio), "rb") as wav:
                assert wav.getnchannels() == 2 and wav.getframerate() == 48000
                assert max(memoryview(wav.readframes(wav.getnframes())).cast("h")) > 1000
    print("PASS", variant, "live_handles=0", flush=True)


if __name__ == "__main__":
    with TemporaryDirectory() as tmp:
        work = Path(tmp)
        path = work / "ferrebar" / "studio.json"
        run(work, "edit")
        data, tree, windows = state(path)
        assert tree[0] == "x" and tree[1] == .236, tree
        assert tree[3][2] == ["tabs", "sample", ["sample", "look"]], tree
        assert tree[3][3] == ["tabs", "source", ["source"]], tree
        run(work, "restore")
        assert state(path)[1] == tree
        saved = path.read_bytes()
        run(work, "discard")
        assert path.read_bytes() == saved
        run(work, "floating")
        prefs, layout, windows = state(work / "ferrebar" / "floating.json")
        assert layout is None and prefs["dark"]
        assert windows[-1]["key"] == "parts" and windows[-1]["x"] == 393
        assert path.read_bytes() == saved
        run(work, "reset")
        assert state(path)[1][3][3] == ["tabs", "look", ["look", "source"]]
        path.write_text("not valid JSON")
        run(work, "corrupt")
        assert state(path)[1][3][3] == ["tabs", "look", ["look", "source"]]
