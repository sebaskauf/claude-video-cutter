"""Windows-Regressionstest. Laeuft auf macOS/Linux, ohne Windows-Rechner.

Hintergrund: Der Produktions-Cutter wird auf macOS entwickelt und regelmaessig
in dieses Repo synchronisiert. Am 23.09.2026 hat so ein Sync den Windows-Zweig
(pywinpty, Encoder-Weiche) still ueberschrieben, das Cockpit startete auf
Windows nicht mehr (ModuleNotFoundError: fcntl). Dieser Test faellt um, sobald
das wieder passiert. Nach JEDEM Sync laufen lassen:

    .venv312/bin/python -m unittest discover -s tests -v
"""
import ast
import os
import subprocess
import sys
import textwrap
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "scripts"
POSIX_ONLY = {"fcntl", "pty", "termios", "resource", "grp", "pwd"}
PY_FILES = sorted(p for p in SCRIPTS.glob("*.py") if not p.name.startswith("test_"))


def tree(path):
    return ast.parse(path.read_text(encoding="utf-8"), filename=str(path))


class StaticChecks(unittest.TestCase):
    def test_no_unguarded_posix_imports(self):
        """fcntl/pty/termios nur innerhalb eines if-Zweigs (IS_WINDOWS-Weiche)."""
        bad = []
        for path in PY_FILES:
            for node in tree(path).body:  # nur Modul-Ebene, if-Bloecke sind ok
                names = []
                if isinstance(node, ast.Import):
                    names = [a.name.split(".")[0] for a in node.names]
                elif isinstance(node, ast.ImportFrom) and node.module:
                    names = [node.module.split(".")[0]]
                for name in names:
                    if name in POSIX_ONLY:
                        bad.append("%s:%d import %s" % (path.name, node.lineno, name))
        self.assertEqual(bad, [], "POSIX-Module ohne Windows-Weiche importiert")

    def test_no_vsync_flag(self):
        """ffmpeg >= 8 kennt -vsync nicht mehr. -fps_mode gibt es seit 5.1."""
        bad = []
        for path in PY_FILES:
            for node in ast.walk(tree(path)):
                if isinstance(node, ast.Constant) and node.value == "-vsync":
                    bad.append("%s:%d" % (path.name, node.lineno))
        self.assertEqual(bad, [], "-vsync durch -fps_mode ersetzen")

    def test_videotoolbox_only_behind_darwin_check(self):
        """h264_/hevc_videotoolbox gibt es nur auf macOS."""
        bad = []
        for path in PY_FILES:
            lines = path.read_text(encoding="utf-8").splitlines()
            for node in ast.walk(tree(path)):
                if isinstance(node, ast.Constant) and node.value in ("h264_videotoolbox", "hevc_videotoolbox"):
                    window = "\n".join(lines[max(0, node.lineno - 5):node.lineno + 3])
                    if "darwin" not in window:
                        bad.append("%s:%d %s" % (path.name, node.lineno, node.value))
        self.assertEqual(bad, [], "VideoToolbox-Encoder ohne sys.platform-Weiche")

    def test_no_macos_open_command(self):
        """`open` / `open -R` gibt es nur auf macOS -> cutter_platform.open_path."""
        bad = []
        for path in PY_FILES:
            if path.name == "cutter_platform.py":
                continue
            for node in ast.walk(tree(path)):
                if isinstance(node, ast.List) and node.elts:
                    first = node.elts[0]
                    if isinstance(first, ast.Constant) and first.value == "open":
                        bad.append("%s:%d" % (path.name, node.lineno))
        self.assertEqual(bad, [], "macOS-open ohne Plattform-Weiche")

    def test_pyav_pinned_below_19(self):
        req = (ROOT / "requirements.txt").read_text(encoding="utf-8")
        pins = [l.strip() for l in req.splitlines() if l.strip().startswith("av==")]
        self.assertEqual(len(pins), 1, "av muss gepinnt sein (19.x bricht faster-whisper 1.2.1)")
        self.assertLess(int(pins[0].split("==")[1].split(".")[0]), 19)

    def test_wav_extract_keeps_audio_start(self):
        skill = (ROOT / "skills/video-cut-transkription/SKILL.md").read_text(encoding="utf-8")
        for rate in ("16000", "48000"):
            lines = [l for l in skill.splitlines() if "-ar %s -c:a pcm_s16le" % rate in l]
            self.assertTrue(lines, "Extrakt %s fehlt" % rate)
            self.assertTrue(all("aresample=async=1:first_pts=0" in l for l in lines),
                            "WAV-Extrakt %s ohne first_pts=0 -> Schnitte um audio start_time zu frueh" % rate)


# Simulierter Windows-Start: POSIX-Module gesperrt, os.name = "nt", gefaktes
# msvcrt + winpty. Prueft Import UND den ConPTY-Terminalpfad des Cockpits.
SIMULATION = textwrap.dedent(r'''
    import os, sys, types, subprocess
    sys.path.insert(0, SCRIPTS)
    OWN = {p[:-3] for p in os.listdir(SCRIPTS) if p.endswith(".py")}
    MODULES = ["cutter_platform", "cutter_provider", "cutter_render_jobs", "sf_project",
               "cutter_broll_jobs", "cutter_claude_resume", "cutter_session_lifecycle",
               "cutter_broll_session", "broll_auftrag", "broll_contract", "sf_audio",
               "cockpit_server"]
    for name in MODULES:          # 1) POSIX-Import, laedt alle Fremd-Bibliotheken
        __import__(name)
    for name in list(sys.modules):  # 2) eigene Module vergessen
        if name in OWN:
            del sys.modules[name]
    for name in ("fcntl", "pty", "termios"):
        sys.modules[name] = None    # import fcntl -> ImportError wie auf Windows
    msvcrt = types.ModuleType("msvcrt")
    msvcrt.LK_NBLCK, msvcrt.LK_UNLCK = 2, 0
    msvcrt.calls = []
    msvcrt.locking = lambda fd, mode, n: msvcrt.calls.append(mode)
    sys.modules["msvcrt"] = msvcrt

    class FakePty:
        spawned = []
        def __init__(self, argv):
            self.argv, self.pid, self.exitstatus, self.written = argv, 4242, 0, []
            self.chunks = ["Claude bereit\r\n"]
        @classmethod
        def spawn(cls, argv, cwd=None, env=None, dimensions=(24, 80)):
            inst = cls(list(argv)); inst.cwd, inst.dims = cwd, dimensions
            cls.spawned.append(inst); return inst
        def read(self, size):
            if self.chunks:
                return self.chunks.pop(0)
            raise EOFError
        def write(self, s): self.written.append(s)
        def setwinsize(self, rows, cols): self.dims = (rows, cols)
        def close(self, force=False): pass
    winpty = types.ModuleType("winpty"); winpty.PtyProcess = FakePty
    sys.modules["winpty"] = winpty
    for flag in ("CREATE_NEW_PROCESS_GROUP", "DETACHED_PROCESS"):
        if not hasattr(subprocess, flag):
            setattr(subprocess, flag, 0)
    # 3) Windows-Zweige erzwingen. os.name nur fuer cutter_platform kippen:
    #    pathlib baut sonst WindowsPath-Objekte, die es auf macOS nicht gibt.
    #    Alle anderen Module leiten IS_WINDOWS aus cutter_platform ab.
    os.name = "nt"
    try:
        import cutter_platform
    finally:
        os.name = "posix"
    for name in MODULES:
        __import__(name)

    import cutter_platform as cpl, cutter_provider as cp, tempfile, time
    assert cpl.IS_WINDOWS and cp.IS_WINDOWS and cp.winpty is winpty
    assert "start_new_session" not in cpl.detached_process_options()
    with tempfile.TemporaryDirectory() as wd:
        with cp.file_lock(os.path.join(wd, "x.lock")):
            pass
        assert msvcrt.calls == [2, 0], msvcrt.calls
        launch = lambda workdir, project, provider, shortform=False: cp.Launch(
            ("claude", "--agent", "video-cutter"), wd, dict(os.environ), provider)
        manager = cp.TerminalManager(wd, wd, launch_builder=launch)
        session = manager.start("claude", cols=100, rows=30)
        assert FakePty.spawned and FakePty.spawned[-1].argv[0] == "claude"
        assert session.write(b"hallo") and FakePty.spawned[-1].written == ["hallo"]
        for _ in range(50):
            if not session.alive:
                break
            time.sleep(0.02)
        assert b"Claude bereit" in session.buf, session.buf
        assert not session.alive and session.wproc is None
        try:
            cp.terminal_launch(wd, wd, "codex")
            raise AssertionError("Codex muss auf Windows klar abgelehnt werden")
        except RuntimeError as error:
            assert "Windows" in str(error)
    print("WINDOWS-SIMULATION OK")
''')


class SimulatedWindows(unittest.TestCase):
    def test_modules_import_and_conpty_terminal(self):
        code = "SCRIPTS = %r\n" % str(SCRIPTS) + SIMULATION
        result = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True,
                                cwd=str(ROOT), timeout=180)
        self.assertEqual(result.returncode, 0, result.stdout[-3000:] + result.stderr[-3000:])
        self.assertIn("WINDOWS-SIMULATION OK", result.stdout)


if __name__ == "__main__":
    unittest.main()
