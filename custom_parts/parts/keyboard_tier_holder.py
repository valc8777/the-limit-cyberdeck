"""keyboard_tier_holder: one design, resized. build("device name") or build(size=(long, wide, tall))."""
from devices import DEVICES, SIZE
from parts import _holder
VARIANTS = [d[0] for d in DEVICES if d[1] == "keyboard_tier_holder"]
def build(name=None, size=None):
    l, w, h = size or SIZE[name]
    return _holder.build(f"Holder: {name or 'custom'}", l, w, h, name=name, rim=h if name == "trackpad" else None)
