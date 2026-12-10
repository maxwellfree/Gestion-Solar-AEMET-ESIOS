"""Offline JSON interface: python -m battery input.json"""
import json
import sys
from . import optimize_battery, optimize_static


def main():
    if len(sys.argv)!=2:
        raise SystemExit('Usage: python -m battery input.json')
    with open(sys.argv[1], encoding='utf-8') as f:
        data=json.load(f)
    strategy=data.pop("strategy","dinamico")
    if strategy not in ("dinamico","estatico"): raise ValueError("Invalid strategy")
    print(json.dumps((optimize_static if strategy=="estatico" else optimize_battery)(**data),indent=2,allow_nan=False))

if __name__=='__main__': main()
