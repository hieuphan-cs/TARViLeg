import sys
print("Python:", sys.version)
for pkg in ['numpy', 'torch', 'transformers', 'sentence_transformers', 'sklearn']:
    try:
        __import__(pkg)
        print(pkg, 'AVAILABLE')
    except ImportError:
        print(pkg, 'NOT installed')
