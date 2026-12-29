#!/usr/bin/env python3
"""Upgrade the existing Android Edition foundation or an already-randomised copy.
Only nurse script/message bytes are changed. Never overwrites input.
"""
from pathlib import Path
import argparse, importlib.util, struct, hashlib, json
spec = importlib.util.spec_from_file_location('old_builder', Path(__file__).parent / 'rom-source/source/build.py')
builder = importlib.util.module_from_spec(spec); spec.loader.exec_module(builder)

def upgrade(data):
    out = bytearray(data)
    assert len(out) == 0x1000000 and out[0xac:0xb0] == b'BPRE' and out[0xbc] == 1
    assert out[0x755380:0x75538b] == bytes.fromhex('69190140098015ca700302'), 'Expected Faster 1.3.2 nurse script not found'
    assert out[0x755440:0x755452] == bytes.fromhex('4f0100e4661a080f0076e671080904250000')
    # Preserve lock and copyvar VAR_TEMP_1, VAR_LAST_TALKED; skip all poison checks.
    out[0x755386:0x75538b] = b'\x05' + struct.pack('<I', 0x08755440)
    old = builder.enc('This nurse can only heal Pokemon\nthat are not poisoned!')
    assert out[0x754bc9:0x754bc9+len(old)] == old
    new = builder.enc('This nurse heals your Pokemon\nand cures poison, too!')
    assert len(new) <= len(old)
    out[0x754bc9:0x754bc9+len(old)] = new.ljust(len(old), b'\xff')
    # Shorten the inherited truncated heal message without touching adjacent movement data.
    assert out[0x71e676:0x71e680] == bytes.fromhex('c2d9d5e0d9d800ede3ff')
    out[0x71e676:0x71e680] = builder.enc('Healed!').ljust(10, b'\xff')
    # Map headers: both Rock Tunnel floors already have requires_flash = 0 in VS.
    for header in (0x34fb60, 0x34fb7c):
        assert out[header+23] == 4, 'Expected underground Rock Tunnel map'
        assert out[header+22] == 0, 'Unexpected lighting; re-audit before patching'
    return bytes(out)

if __name__ == '__main__':
    p=argparse.ArgumentParser();p.add_argument('input');p.add_argument('output');a=p.parse_args()
    inp=Path(a.input);out=Path(a.output)
    assert inp.resolve()!=out.resolve(), 'Output must be a separate file'
    assert not out.exists(), 'Refusing to overwrite an existing output'
    original=inp.read_bytes();patched=upgrade(original);out.parent.mkdir(parents=True,exist_ok=True);out.write_bytes(patched)
    print(json.dumps({'input_sha256':hashlib.sha256(original).hexdigest(),'output_sha256':hashlib.sha256(patched).hexdigest(),'changed_bytes':sum(a!=b for a,b in zip(original,patched))},indent=2))
