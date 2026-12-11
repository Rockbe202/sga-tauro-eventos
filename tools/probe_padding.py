import flet as ft
cases = [
    ('one', (40,)),
    ('two', (40,40)),
    ('four', (40,40,40,40)),
]
for name, args in cases:
    try:
        p = ft.padding.Padding(*args)
        print(name, 'ok', repr(p))
    except Exception as e:
        print(name, 'error', type(e).__name__, e)
# try kwargs
for kw in [{'left':40,'right':40,'top':40,'bottom':40}, {'left':40}]:
    try:
        p = ft.padding.Padding(**kw)
        print('kw', kw, 'ok', repr(p))
    except Exception as e:
        print('kw', kw, 'error', type(e).__name__, e)
