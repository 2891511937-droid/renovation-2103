"""2103 V3. The appliance and plumbing reservations remain unmodified."""


def apply(spec):
    items = spec['furniture']
    tub = next(f for f in items if f['key'] == 'bathtub')
    tub['color'] = '#f1f1ed'
    tub.setdefault('opt', {})['tub2103'] = True
    if any(f.get('opt', {}).get('peg2103') for f in items):
        return
    desk = next(f for f in items if f['key'] == 'deskBench2')
    back = desk['at'][1] - desk['d'] / 2
    # A 24 mm panel and its shallow accessories together project 120 mm.
    # Clearance to the nearest V2 monitor back is 17 mm, to the bare board 113 mm.
    items.append(dict(key='freeBox', name='电竞房 · 双人桌后洞洞板与浅层架（尺寸暂估）',
                      at=[desk['at'][0], back + 60], w=desk['w'] - 52, d=120, h=1040,
                      z=820, rot=0, color='#56534d', opt={'mat': 'metal', 'peg2103': True}))

