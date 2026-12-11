import flet as ft

cases = [
    ('two', (1, 'red')),
    ('four', (1, 'red', 1, 'blue')),
]
for name, args in cases:
    try:
        b = ft.border.Border(*args)
        print(name, 'ok', repr(b))
    except Exception as e:
        print(name, 'error', type(e).__name__, e)

# try kwargs
for kw in [{'left':1,'right':1,'top':1,'bottom':1,'color':'green'},{'all':(1,'black')}]:
    try:
        b = ft.border.Border(**kw)
        print('kw', kw, 'ok', repr(b))
    except Exception as e:
        print('kw', kw, 'error', type(e).__name__, e)
