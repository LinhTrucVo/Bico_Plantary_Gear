"""ONE command rebuilds every 3D part, both exploded views and all 2D sketch files:

    python build_enviroment\build_all.py

If FreeCAD is already running with the FreeCADMCP RPC server (port 9875) the build runs inside that window, so the
open documents refresh live.  Otherwise FreeCAD is started, builds everything and closes by itself.
Override the FreeCAD location with the FREECAD_EXE environment variable.
"""
import os
import subprocess
import sys
import time
import xmlrpc.client

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SCRIPT = os.path.join(HERE, "build_gui.py")
LOG = os.path.join(HERE, "build.log")
FREECAD_EXE = os.environ.get("FREECAD_EXE", r"C:\Program Files\FreeCAD 1.1\bin\FreeCAD.exe")
RPC = os.environ.get("FREECAD_RPC", "http://localhost:9875")

QUIT_WRAPPER = """
import FreeCAD, FreeCADGui
from PySide import QtCore
def _run():
    try:
        exec(compile(open(r"{script}", encoding="utf-8").read(), r"{script}", "exec"), {{"__name__": "__main__", "__file__": r"{script}"}})
    finally:
        FreeCADGui.getMainWindow().close()
QtCore.QTimer.singleShot(15000, _run)   # wait until the GUI is fully up (3 s crashed FreeCAD)
"""


def rpc_available():
    try:
        xmlrpc.client.ServerProxy(RPC, allow_none=True).ping()
        return True
    except Exception:
        return False


def build_in_running_gui():
    code = ('exec(compile(open(r"%s", encoding="utf-8").read(), r"%s", "exec"), '
            '{"__name__": "__main__", "__file__": r"%s"})' % (SCRIPT, SCRIPT, SCRIPT))
    res = xmlrpc.client.ServerProxy(RPC, allow_none=True).execute_code(code)
    if not res.get("success"):
        sys.exit("RPC error: %s" % res.get("error") or res.get("message"))


def build_with_new_gui():
    if not os.path.exists(FREECAD_EXE):
        sys.exit("FreeCAD not found: %s  (set FREECAD_EXE)" % FREECAD_EXE)
    wrapper = os.path.join(os.environ.get("TEMP", ROOT), "build_wrapper.py")
    with open(wrapper, "w", encoding="utf-8") as f:
        f.write(QUIT_WRAPPER.format(script=SCRIPT))
    subprocess.run([FREECAD_EXE, wrapper], check=False)


def main():
    if os.path.exists(LOG):
        os.remove(LOG)
    t0 = time.time()
    if rpc_available():
        print("FreeCAD is running -> building in the open window ...")
        build_in_running_gui()
    else:
        print("Starting FreeCAD (it closes itself when done) ...")
        build_with_new_gui()
    log = open(LOG, encoding="utf-8").read() if os.path.exists(LOG) else ""
    print(log)
    ok = "BUILD_RESULT OK" in log
    print("DONE in %.0fs: %s" % (time.time() - t0, "OK" if ok else "FAILED - see build.log"))
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()

