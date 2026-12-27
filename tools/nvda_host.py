"""Run an NVDA synth driver outside NVDA and catch what it says into WAV files.

The game's copy of the video maker's synths/nvda_host.py (delinquent_game/synths.py starts it,
with the game's Python, which is NVDA's own version). Its settings folder is tools/nvda_config,
kept out of Git.

NVDA's own synth machinery (synthDriverHandler, baseObject, autoSettingsUtils, driverHandler,
extensionPoints, speech.commands) is loaded from NVDA's library.zip, which is compiled for this
same Python. The rest of NVDA (config, log, audio, GUI) is faked: the audio player keeps the
samples instead of playing them. NVDA's real config is never touched: drivers that keep
settings get CONFIG below instead.

  python synths/nvda_host.py list <addon> <driver>
  python synths/nvda_host.py render <addon> <driver> <job.json>

job.json is {"settings": {"voice": ..., "variant": ..., "rate": 50, "pitch": 35, ...},
             "lines": [{"text": ..., "out": "path.wav", "settings": {...optional...}}]}
"""
import abc, builtins, ctypes, enum, importlib.abc, importlib.machinery, inspect, json, logging
import marshal, os, sys, threading, time, types, wave, zipfile

sys.dont_write_bytecode = True          # leave no files in the user's add-on folders
NVDA_DIR = r"C:\Program Files\NVDA"
ZIP = os.path.join(NVDA_DIR, "library.zip")
ADDONS = os.path.join(os.environ["APPDATA"], "nvda", "addons")
CONFIG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "nvda_config")
REAL = {"synthDriverHandler", "baseObject", "driverHandler", "autoSettingsUtils",
        "autoSettingsUtils.driverSetting", "autoSettingsUtils.autoSettings", "autoSettingsUtils.utils",
        "extensionPoints", "extensionPoints.util", "speech.commands"}
# The user's rules: no Mac voices (MacinTalk, outSPOKEN, Panthera, Classic Voices), no PC Talker
# (Hungarian), no Eloquence or OpenEVV (ReLoq C is for that).
FORBIDDEN = ("macintalk", "pctalker", "outspoken", "panthera", "classicvoices", "eloquence", "openevv")

for name in ("_", "gettext"):
    setattr(builtins, name, lambda s: s)
builtins.pgettext = lambda c, s: s
builtins.ngettext = lambda s, p, n: s if n == 1 else p
builtins.npgettext = lambda c, s, p, n: s if n == 1 else p


# ---- anything we don't fake by hand is a Stub: callable, subclassable, empty ----
class _Meta(abc.ABCMeta):
    def __getattr__(cls, name):
        if name.startswith("__"):
            raise AttributeError(name)
        return Stub()

class Stub(metaclass=_Meta):
    def __init__(self, *a, **k): pass
    def __getattr__(self, name):
        if name.startswith("__"):
            raise AttributeError(name)
        return Stub()
    def __call__(self, *a, **k): return Stub()
    def __getitem__(self, k): return Stub()
    def __setitem__(self, k, v): pass
    def __iter__(self): return iter(())
    def __len__(self): return 0
    def __bool__(self): return False
    def __int__(self): return 0
    def __index__(self): return 0
    def __float__(self): return 0.0
    def __str__(self): return ""
    def __enter__(self): return self
    def __exit__(self, *a): return False
    def __mro_entries__(self, bases): return (Stub,)

class StubModule(types.ModuleType):
    def __getattr__(self, name):
        if name.startswith("__"):
            raise AttributeError(name)
        return Stub()


# ---- the hand-made fakes ----
class Conf(dict):
    """config.conf: any section exists; unknown values are empty sections."""
    DEFAULTS = {"outputDevice": "default", "audioDuckingMode": 0, "autoLanguageSwitching": False,
                "autoDialectSwitching": False, "includeCLDR": False, "symbolLevel": 100,
                "trustVoiceLanguage": True, "useWASAPI": True, "soundVolume": 100,
                "soundVolumeFollowsVoice": False, "keepAudioAwakeTimeSeconds": 0,
                "whiteNoiseVolume": 0, "speechSilenceTime": 0, "debugLogging": False}
    def __missing__(self, key):
        if key in self.DEFAULTS:
            return self.DEFAULTS[key]
        self[key] = Conf()
        return self[key]
    def getConfigValidation(self, *a): return Stub()
    def save(self): pass
    def isSet(self, key): return key in self
    @property
    def spec(self):
        return self.setdefault("__spec__", Conf())
    @property
    def profiles(self):
        return [self]

def fake(name, **attrs):
    m = StubModule(name)
    m.__dict__.update(attrs)
    m.__path__ = []
    sys.modules[name] = m
    return m

class NVDALog(logging.Logger):
    def debugWarning(self, msg, *a, **k): self.debug(msg, *a, **k)
    def io(self, msg, *a, **k): pass
    def _log(self, level, msg, args, exc_info=None, codepath=None, **k):
        super()._log(level, msg, args, exc_info=exc_info)

logging.setLoggerClass(NVDALog)
log = logging.getLogger("nvda")
logging.basicConfig(level=logging.WARNING, stream=sys.stderr, format="%(levelname)s %(message)s")

PLAYERS = []

class WavePlayer:
    """nvwave.WavePlayer that keeps the audio."""
    def __init__(self, channels=1, samplesPerSec=22050, bitsPerSample=16, *a, **k):
        self.channels, self.rate, self.bits = int(channels), int(samplesPerSec), int(bitsPerSample)
        self.data = bytearray()
        self.fed = time.time()
        PLAYERS.append(self)
    def feed(self, data, size=None, onDone=None):
        if data is not None:
            if isinstance(data, (bytes, bytearray, memoryview)):
                chunk = bytes(data) if size is None else bytes(data)[:size]
            elif size is not None:
                chunk = ctypes.string_at(ctypes.addressof(data) if isinstance(data, ctypes.Array) else data, size)
            else:
                chunk = bytes(data)
            self.data += chunk
            self.fed = time.time()
        if onDone:
            onDone()
    def idle(self): pass
    def sync(self): pass
    def waitDone(self): pass
    def stop(self): pass
    def pause(self, switch): pass
    def close(self): pass
    def setVolume(self, *a, **k): pass
    def getVolume(self): return 1.0
    @staticmethod
    def _getDevices(*a, **k): return []

class AudioPurpose(enum.Enum):
    SPEECH = enum.auto()
    SOUNDS = enum.auto()

class Addon:
    def __init__(self, path):
        self.path = path
        self.name = os.path.basename(path)
        manifest = os.path.join(path, "manifest.ini")
        self.manifest = {"name": self.name, "summary": self.name, "version": "0"}
        if os.path.exists(manifest):
            for line in open(manifest, encoding="utf-8", errors="replace"):
                if "=" in line:
                    k, v = line.split("=", 1)
                    self.manifest[k.strip()] = v.strip().strip('"')
            self.name = self.manifest.get("name", self.name)
        self.isRunning = True
        self.isDisabled = False
    def getTranslationsInstance(self, *a):
        return types.SimpleNamespace(gettext=lambda s: s, pgettext=lambda c, s: s, ngettext=builtins.ngettext)

def _addons():
    return [Addon(os.path.join(ADDONS, d)) for d in sorted(os.listdir(ADDONS))
            if os.path.isdir(os.path.join(ADDONS, d)) and not d.endswith(".delete")]

def _code_addon(obj=None, frameDist=1):
    path = inspect.getfile(obj) if obj is not None else inspect.stack()[frameDist + 1].filename
    path = os.path.abspath(path)
    for a in _addons():
        if path.lower().startswith(os.path.abspath(a.path).lower() + os.sep):
            return a
    raise RuntimeError("not in an add-on")

os.makedirs(CONFIG, exist_ok=True)
fake("config", conf=Conf(), isAppX=False, isInstalledCopy=lambda: True,
     getUserDefaultConfigPath=lambda *a, **k: CONFIG, confDir=CONFIG)
fake("logHandler", log=log)
fake("nvwave", WavePlayer=WavePlayer, AudioPurpose=AudioPurpose, playWaveFile=lambda *a, **k: None,
     outputDeviceNameToID=lambda *a, **k: 0, decide_playWaveFile=Stub)
fake("languageHandler", getLanguage=lambda: "en", getLanguageDescription=lambda c: c,
     normalizeLanguage=lambda c: (c or "").replace("-", "_"), LCID_NONE=0,
     windowsLCIDToLocaleName=lambda l: "en_US", localeNameToWindowsLCID=lambda n: 1033)
fake("addonHandler", initTranslation=lambda: None, getRunningAddons=_addons, getAvailableAddons=_addons,
     getCodeAddon=_code_addon, Addon=Addon)
fake("globalVars", appArgs=types.SimpleNamespace(secure=False, configPath=CONFIG, launcher=False,
     minimal=False, disableAddons=False), appDir=NVDA_DIR, appPid=os.getpid())
sys.modules["globalVars"].__class__ = types.ModuleType   # drivers ask it getattr(..., None) and must get None
fake("speech")
fake("synthDrivers")
for name in ("wx", "gui", "ui", "winUser", "tones", "NVDAState", "garbageHandler", "inputCore",
             "speechDictHandler", "synthSettingsRing", "queueHandler", "core", "winKernel",
             "winVersion", "buildVersion", "versionInfo", "braille", "api", "scriptHandler",
             "globalPluginHandler", "synthDrivers.silence", "gui.settingsDialogs", "gui.guiHelper",
             "gui.nvdaControls", "winBindings", "winBindings.kernel32", "keyboardHandler", "audio"):
    fake(name)
class TrackedObject:
    pass
sys.modules["garbageHandler"].TrackedObject = TrackedObject
sys.modules["winVersion"].getWinVer = lambda: Stub()
sys.modules["buildVersion"].version = "2026.3.3"
sys.modules["buildVersion"].version_year = 2026
sys.modules["buildVersion"].version_major = 3
sys.modules["versionInfo"].version = "2026.3.3"


class FromNVDA(importlib.abc.MetaPathFinder, importlib.abc.Loader):
    """REAL modules come from NVDA's compiled library.zip; other NVDA modules are stubs."""
    def __init__(self):
        self.zip = zipfile.ZipFile(ZIP)
        self.names = set()
        for n in self.zip.namelist():
            if n.endswith(".pyc"):
                n = n[:-4].replace("/", ".")
                self.names.add(n[:-9] if n.endswith(".__init__") else n)
    def find_spec(self, name, path=None, target=None):
        if name in REAL:
            pkg = (name.replace(".", "/") + "/__init__.pyc") in self.zip.namelist()
            return importlib.machinery.ModuleSpec(name, self, is_package=pkg)
        if name in self.names and name.split(".")[0] != "synthDrivers" and not self._findable(name, path):
            return importlib.machinery.ModuleSpec(name, self, is_package=True)
        return None
    def _findable(self, name, path):
        """The zip holds Python's own library too: anything Python or the add-on has wins."""
        for finder in (importlib.machinery.BuiltinImporter, importlib.machinery.FrozenImporter,
                       importlib.machinery.PathFinder):
            try:
                if finder.find_spec(name, path):
                    return True
            except Exception:
                pass
        return False
    def create_module(self, spec):
        return None if spec.name in REAL else StubModule(spec.name)
    def exec_module(self, module):
        name = module.__spec__.name
        if name not in REAL:
            module.__path__ = []
            return
        path = name.replace(".", "/")
        try:
            raw = self.zip.read(path + ".pyc")
        except KeyError:
            raw = self.zip.read(path + "/__init__.pyc")
            module.__path__ = []
        exec(marshal.loads(raw[16:]), module.__dict__)

sys.meta_path.insert(0, FromNVDA())
import synthDriverHandler                              # noqa: E402
from speech.commands import IndexCommand              # noqa: E402
sys.modules["speech"].commands = sys.modules["speech.commands"]


def load(addon, driver):
    if any(f in (addon + driver).lower() for f in FORBIDDEN):
        raise SystemExit(f"{addon} is off limits")
    root = os.path.join(ADDONS, addon)
    sys.modules["synthDrivers"].__path__ = [os.path.join(root, "synthDrivers")]
    sys.path.insert(0, os.path.join(root, "synthDrivers"))
    module = __import__("synthDrivers." + driver, fromlist=["SynthDriver"])
    cls = module.SynthDriver
    if hasattr(cls, "check") and not cls.check():
        raise SystemExit(f"{driver}: check() says it can't run")
    synth = cls()
    return synth


def settings_of(synth):
    out = {}
    for s in getattr(synth, "supportedSettings", []):
        out[s.id] = getattr(synth, s.id, None)
    return out


def apply(synth, wanted):
    ids = [s.id for s in getattr(synth, "supportedSettings", [])]
    order = ["language", "voice", "variant"] + [k for k in wanted if k not in ("language", "voice", "variant")]
    for key in order:
        if key in wanted and key in ids:
            setattr(synth, key, wanted[key])
        elif key in wanted:
            print(f"note: no setting {key}", file=sys.stderr)


def say(synth, text, out, timeout=60.0):
    for p in PLAYERS:
        p.data = bytearray()
    done = threading.Event()
    index = 31337

    def reached(synth=None, index=None, **k):
        if index == 31337:
            done.set()
    def finished(synth=None, **k):
        done.set()
    synthDriverHandler.synthIndexReached.register(reached)
    synthDriverHandler.synthDoneSpeaking.register(finished)
    start = time.time()
    synth.speak([text, IndexCommand(index)])
    while not done.is_set() and time.time() - start < timeout:
        heard = [p for p in PLAYERS if p.data]
        if heard and time.time() - max(p.fed for p in heard) > 2.5:
            break                                   # it's gone quiet: some drivers never say done
        time.sleep(0.01)
    # "Done" can come before the last audio does (Orpheus does this): wait until nothing new
    # has come for half a second.
    settle = time.time()
    while time.time() - settle < 15:
        heard = [p for p in PLAYERS if p.data]
        last = max((p.fed for p in heard), default=start)
        if time.time() - last > 0.5:
            break
        time.sleep(0.02)
    synthDriverHandler.synthIndexReached.unregister(reached)
    synthDriverHandler.synthDoneSpeaking.unregister(finished)
    heard = [p for p in PLAYERS if p.data]
    if not heard:
        raise RuntimeError("no audio came out")
    p = max(heard, key=lambda p: len(p.data))
    with wave.open(out, "wb") as w:
        w.setnchannels(p.channels); w.setsampwidth(p.bits // 8); w.setframerate(p.rate)
        w.writeframes(bytes(p.data))
    return len(p.data) / (p.rate * p.channels * p.bits // 8)


REPLY = "@@SYNTH "   # drivers and their helpers may print too: only lines with this are answers


def serve(synth, settings_now=None):
    """One line of JSON in ({"text", "out", "settings"}), one answer out, until stdin ends."""
    answers = sys.stdout
    sys.stdout = sys.stderr
    settings_now = {}
    for raw in sys.stdin:
        if not raw.strip():
            continue
        line = json.loads(raw)
        try:
            wanted = line.get("settings", {})
            if wanted != settings_now:
                apply(synth, wanted)
                settings_now = wanted
            seconds = say(synth, line["text"], line["out"])
            answer = {"out": line["out"], "seconds": round(seconds, 3)}
        except Exception as e:
            answer = {"error": f"{type(e).__name__}: {e}"}
        answers.write(REPLY + json.dumps(answer) + "\n")
        answers.flush()


def main():
    mode, addon, driver = sys.argv[1:4]
    synth = load(addon, driver)
    try:
        if mode == "list":
            info = {"settings": {k: str(v) for k, v in settings_of(synth).items()}}
            for what in ("availableVoices", "availableVariants", "availableLanguages"):
                try:
                    found = getattr(synth, what)
                    info[what] = {str(k): str(getattr(v, "displayName", v)) for k, v in found.items()}
                except Exception as e:
                    info[what] = f"({type(e).__name__})"
            print(json.dumps(info, indent=1))
        elif mode == "serve":
            serve(synth)
        else:
            job = json.load(open(sys.argv[4], encoding="utf-8"))
            apply(synth, job.get("settings", {}))
            for line in job["lines"]:
                if line.get("settings"):
                    apply(synth, line["settings"])
                seconds = say(synth, line["text"], line["out"])
                print(json.dumps({"out": line["out"], "seconds": round(seconds, 2)}), flush=True)
    finally:
        try:
            synth.terminate()
        except Exception:
            pass
    sys.stdout.flush(); sys.stderr.flush()
    os._exit(0)                                     # some drivers leave threads running


if __name__ == "__main__":
    main()
