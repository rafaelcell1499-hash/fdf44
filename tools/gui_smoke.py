import sys, types, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

class W:
    def __init__(self, *a, **k): pass
    def __getattr__(self, n):
        if n.startswith("__"): raise AttributeError(n)
        return lambda *a, **k: W()
    def curselection(self): return ()

class Var:
    def __init__(self, value=None): self._v = value; self._cb = []
    def set(self, v):
        self._v = v
        for cb in self._cb: cb()
    def trace_add(self, mode, cb): self._cb.append(lambda: cb())
class StringVar(Var):
    def __init__(self, value=""): super().__init__(value)
    def get(self): return str(self._v)
class DoubleVar(Var):
    def __init__(self, value=0.0): super().__init__(float(value))
    def get(self): return float(self._v)          # como tkinter: ValueError si no es numerico
class IntVar(DoubleVar):
    def get(self): return int(float(self._v))
class BooleanVar(Var):
    def __init__(self, value=False): super().__init__(bool(value))
    def get(self): return bool(self._v)

class CTkSlider(W):
    def __init__(self, parent=None, from_=0, to=1, variable=None, **k):
        assert isinstance(variable, (DoubleVar, IntVar)), "CTkSlider necesita DoubleVar/IntVar, recibio %s" % type(variable).__name__
        v = variable.get()                          # igual que ctk: self.set(self._variable.get())
        assert not (v > to), "valor %s > to %s" % (v, to)
        assert not (v < from_), "valor %s < from %s" % (v, from_)
class CTkSwitch(W):
    def __init__(self, parent=None, variable=None, **k):
        assert isinstance(variable, BooleanVar), "CTkSwitch necesita BooleanVar, recibio %s" % type(variable).__name__
class CTkOptionMenu(W):
    def __init__(self, parent=None, values=None, variable=None, **k):
        assert isinstance(variable, StringVar), "OptionMenu necesita StringVar"
        assert all(isinstance(x, str) for x in values), "values deben ser str"
class CTkEntry(W):
    def __init__(self, parent=None, textvariable=None, **k):
        if textvariable is not None:
            assert isinstance(textvariable, StringVar), "Entry necesita StringVar"

class Mod(types.ModuleType):
    def __getattr__(self, n):
        if n.startswith("__"): raise AttributeError(n)
        return W
ctk = Mod("customtkinter"); ctk.CTk = W
ctk.CTkSlider, ctk.CTkSwitch, ctk.CTkOptionMenu, ctk.CTkEntry = CTkSlider, CTkSwitch, CTkOptionMenu, CTkEntry
ctk.set_appearance_mode = lambda *a: None; ctk.set_default_color_theme = lambda *a: None
sys.modules["customtkinter"] = ctk
tk = types.ModuleType("tkinter")
tk.BooleanVar, tk.DoubleVar, tk.StringVar, tk.IntVar = BooleanVar, DoubleVar, StringVar, IntVar
tk.Listbox = W; tk.Tk = W
sys.modules["tkinter"] = tk
for sub in ("colorchooser", "filedialog", "messagebox"):
    m = Mod("tkinter." + sub); setattr(tk, sub, m); sys.modules["tkinter." + sub] = m

import reelforge.gui as gui
from reelforge.config import Settings, STYLE_PRESETS

app = gui.App()                      # aqui fallaba en Windows (slider con StringVar)
print("construccion de la interfaz OK")
for name in STYLE_PRESETS:
    app._apply_preset(name); app.collect()
# ida y vuelta de ajustes guardados (incluye valores del preset y tipos mezclados)
js = app.collect().to_json()
app2 = gui.App(); app2._apply_loaded(json.loads(js)); s2 = app2.collect()
assert s2.to_json() == js, "ajustes no sobreviven al guardar/cargar"
# cargar ajustes viejos / valores raros no debe romper
app2._apply_loaded({"text_size": 140, "fps": "60", "seed": 5, "base_speed": 1.4, "look": "Noir contraste"})
assert app2.collect().text_size == 140 and app2.collect().seed == 5
# sliders con valores fuera de rango guardados antes: solo no debe lanzar al construir de nuevo
print("presets + guardar/cargar OK")
