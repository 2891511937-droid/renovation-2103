"""Washer return revised to the owner's confirmed dry-basin side. Units are mm."""

def apply(spec):
    items = spec["furniture"]
    def find(prefix):
        rows = [f for f in items if f.get("name", "").startswith(prefix)]
        if len(rows) != 1:
            raise ValueError((prefix, len(rows)))
        return rows[0]

    tower = next(f for f in items if f["key"] == "washerTower")
    fridge = next(f for f in items if f["key"] == "fridgeFrench")
    cabinet = find("洗烘 · 侧板支承顶柜")
    panel = next(f for f in items if f["name"] in
                 ("洗烘 · 侧板间上柜背衬", "洗烘 · 餐厅侧胡桃木饰面封板"))
    south = find("洗烘 · 靠过道支撑侧板")
    north = find("洗烘 · 中柜侧支撑板")
    service = find("洗烘 · 中柜电源检修门")
    walnut = cabinet.get("color", "#704b37")
    # West-facing drums and matching overhead doors. E05 actual body, not the clearance box.
    tower.update(at=[4370, 3760], w=595, d=600, h=1704, rot=90, z=0, color="#e4e7e8")
    fridge.update(rot=270, color="#eeefef")
    cabinet.update(at=[4395, 3760], w=700, d=650, h=550, z=1750, rot=90)
    # Both jambs span the full depth. Finished clear opening is 650 mm wide.
    for side, ypos in ((north, 3422.5), (south, 4097.5)):
        side.update(at=[4395, ypos], w=650, d=25, z=0, h=1750, rot=0)
    # Existing removable service door remains on the dining side of the 260 mm utility bay.
    service.update(at=[4731, 3280], w=18, d=260, rot=0)
    # Replace the old western infill. Outer face aligns with refrigerator at X 4740.
    panel.clear()
    panel.update(key="freeBox", name="洗烘 · 餐厅侧胡桃木饰面封板",
                 at=[4730, 3760], w=20, d=700, h=2300, z=0, rot=0, color=walnut,
                 opt={"mat":"wood", "walnut2103":True, "laundrySkin2103": True})
    return spec
