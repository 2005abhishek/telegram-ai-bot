import sys, traceback
sys.path.insert(0, r'C:\Users\Abhishek M S\Desktop\telegram_ai_bot')
try:
    import logging_config as m
    print('module file:', getattr(m, '__file__', None))
    print('names:', [n for n in dir(m) if not n.startswith('__')])
    print('has_setup_logger=', hasattr(m, 'setup_logger'))
    if hasattr(m, 'setup_logger'):
        print('setup_logger type:', type(m.setup_logger))
except Exception:
    traceback.print_exc()
