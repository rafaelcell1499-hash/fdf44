"""Abre la ventana REAL de ReelForge (customtkinter) y la cierra sola: detecta errores al construir la interfaz."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from reelforge.gui import App

app = App()
app.update_idletasks()
app.update()
app.after(400, app.destroy)
app.mainloop()
print("GUI real OK")
