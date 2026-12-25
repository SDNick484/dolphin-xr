"""Unit tests for the parts of dolphin-xr that need no display: python3 -m pytest -q"""

import importlib.machinery
import importlib.util
import os

_path = os.path.join(os.path.dirname(__file__), "dolphin-xr")
_loader = importlib.machinery.SourceFileLoader("dolphin_xr", _path)
_spec = importlib.util.spec_from_loader("dolphin_xr", _loader)
dx = importlib.util.module_from_spec(_spec)
_loader.exec_module(dx)


XRANDR = """Screen 0: minimum 320 x 200, current 5760 x 1200, maximum 16384 x 16384
eDP connected primary 1920x1200+0+0 (normal left inverted right x axis y axis) 302mm x 188mm
DisplayPort-0 connected 3840x1080+1920+0 (normal left inverted right x axis y axis) 120mm x 70mm
"""


def test_parse_xrandr_and_pick():
    outs = dx.parse_xrandr(XRANDR)
    assert dx.pick_output(outs, None) == ("DisplayPort-0", 3840, 1080, 1920, 0)
    assert dx.pick_output(outs[:1], None) is None


def test_driver_state():
    st = dx.parse_driver_state("heartbeat=100\nsbs_mode_supported=true\nsbs_mode_enabled=false\n")
    assert dx.driver_sbs_problem(st, 102) is None
    assert "not running" in dx.driver_sbs_problem(st, 200)


def test_session_kind():
    assert dx.session_kind({"DISPLAY": ":0"}) == "x11"
    assert dx.session_kind({"GAMESCOPE_WAYLAND_DISPLAY": "gamescope-0"}) == "gamescope"
    assert dx.session_kind({"XDG_SESSION_TYPE": "wayland", "DISPLAY": ":0"}) == "wayland"


def test_overrides_always_set_the_stereo_fit():
    v = dict(dx.stereo_overrides(None, None, None, 2, "auto"))
    assert v == {
        "Graphics.Stereoscopy.StereoMode": "1",
        "Graphics.Stereoscopy.StereoPerEyeResolutionFull": "True",
        "Graphics.Settings.AspectRatio": "0",
        "Graphics.Settings.InternalResolution": "2",
        "Dolphin.Display.Fullscreen": "True",
    }


def test_overrides_optional_settings():
    v = dict(dx.stereo_overrides(30, 150, True, 3, "16:9"))
    assert v["Graphics.Stereoscopy.StereoDepth"] == "30"
    assert v["Graphics.Stereoscopy.StereoConvergencePercentage"] == "150"
    assert v["Graphics.Stereoscopy.StereoSwapEyes"] == "True"
    assert v["Graphics.Settings.InternalResolution"] == "3"
    assert v["Graphics.Settings.AspectRatio"] == "1"
    v = dict(dx.stereo_overrides(None, None, False, 2, "4:3"))
    assert v["Graphics.Stereoscopy.StereoSwapEyes"] == "False"
    assert v["Graphics.Settings.AspectRatio"] == "2"
    assert "3" not in dx.ASPECTS.values()  # stretch halves each eye's height


def test_build_command():
    o = [("A.B.C", "1"), ("D.E.F", "True")]
    assert dx.build_command(["dolphin-emu"], "/g.iso", o) == [
        "dolphin-emu", "-b", "-e", "/g.iso", "-C", "A.B.C=1", "-C", "D.E.F=True"]
    assert dx.build_command(["flatpak", "run", "x"], None, o[:1]) == [
        "flatpak", "run", "x", "-C", "A.B.C=1"]


def test_parse_release():
    assert dx.parse_release("Dolphin 2609b\n") == 2609
    assert dx.parse_release("Dolphin 2409") == 2409
    assert dx.parse_release("Dolphin 2606a-120-g0123abc") == 2606
    assert dx.parse_release("Dolphin 5.0-21264") is None
    assert dx.parse_release("") is None


def _fake(tmp_path, body):
    exe = tmp_path / "dolphin-emu"
    exe.write_text("#!/bin/sh\n" + body)
    exe.chmod(0o755)
    return str(exe)


def test_run_passes_the_overrides(tmp_path, monkeypatch):
    log = tmp_path / "args"
    exe = _fake(tmp_path, f'[ "$1" = --version ] && echo "Dolphin 2609b" && exit 0\n'
                          f'printf "%s\\n" "$@" > {log}\n')
    game = tmp_path / "game.iso"
    game.write_text("")
    monkeypatch.setenv("XRD_XRDRIVER_DIR", str(tmp_path / "nodriver"))
    assert dx.main(["--no-place", "--dolphin", exe, "--depth", "25", str(game)]) == 0
    args = log.read_text().splitlines()
    assert args[:3] == ["-b", "-e", str(game)]
    assert "Graphics.Stereoscopy.StereoPerEyeResolutionFull=True" in args
    assert "Graphics.Stereoscopy.StereoDepth=25" in args


def test_old_dolphin_is_refused(tmp_path, monkeypatch, capfd):
    exe = _fake(tmp_path, 'echo "Dolphin 2407"\n')
    monkeypatch.setenv("XRD_XRDRIVER_DIR", str(tmp_path / "nodriver"))
    assert dx.main(["--no-place", "--dolphin", exe]) == 2
    assert "needs 2409 or later" in capfd.readouterr().err
