"""small_main_frame_holder: one design, resized. build("device name") or build(size=(long, wide, tall))."""
from devices import DEVICES, SIZE
from parts import _holder
VARIANTS = [d[0] for d in DEVICES if d[1] == "small_main_frame_holder"]
def build(name=None, size=None):
    l, w, h = size or SIZE[name]
    return _holder.build(f"Holder: {name or 'custom'}", l, w, h, name=name, rim=None)
