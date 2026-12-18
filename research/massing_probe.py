"""Synthetic schematic geometry exercise; not an engineering or code check."""
from shapely.geometry import box
from shapely.ops import unary_union
import shapely

site = box(0, 0, 80, 60)
reserve = box(25, 20, 55, 40)
shapes = {
    "compact": box(10, 10, 70, 50),
    "parallel": unary_union([box(10, 4, 70, 24), box(10, 36, 70, 56)]),
    "ring": box(10, 5, 70, 55).difference(reserve),
}
print("shapely", shapely.__version__)
for name, g in shapes.items():
    assert g.is_valid and site.covers(g) and g.area == 2400
    print(name, "footprint", g.area, "gross_2fl", 2*g.area,
          "perimeter", g.length, "reserve_overlap", g.intersection(reserve).area,
          "coverage", g.area/site.area)
assert shapes["ring"].intersection(reserve).area == 0
assert shapes["compact"].intersection(reserve).area == 600
assert shapes["parallel"].intersection(reserve).area == 240
for g in [box(-1, 0, 59, 40), box(10, 10, 69, 50)]:
    assert not (site.covers(g) and g.area == 2400)
assert shapes["ring"].intersection(box(30, 20, 60, 40)).area == 100
print("3 options, 3 negative checks PASS")
