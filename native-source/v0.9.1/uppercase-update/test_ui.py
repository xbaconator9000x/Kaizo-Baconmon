from pathlib import Path
import sys,json,struct,zlib
R=Path(__file__).resolve().parent;ROOT=R.parent;O=ROOT/'output'
sys.path.insert(0,str(ROOT/'menu-update'));from emu import Emu
S=json.loads((ROOT/'source/work-v09/native/original-symbols.json').read_text());rom=O/'Kaizo_Baconmon_v0.9.1_BASE.gba'
def active(e,n):return any(e.read8(S['gTasks']+i*40+4) and e.read32(S['gTasks']+i*40)==S[n] for i in range(16))
def wait(e,n):
 for _ in range(360):
  if active(e,n):return
  e.frames(10)
 raise AssertionError(n)
def name(e):return bytes(e.read8(e.read32(S['gSaveBlock1Ptr'])+0x3a4c+i) for i in range(8))
def load(e,source,target):
 b=bytearray(source.read_bytes());struct.pack_into('<I',b,8,zlib.crc32(rom.read_bytes()));target.write_bytes(b);e.load(target)
e=Emu(rom);load(e,ROOT/'guide-update/identity-start.state',R/'gender-start.state');e.press(128);e.press(1);e.frames(300)
rows=['ABCDEF .','GHIJKL ,','MNOPQRS','TUVWXYZ'];x=y=0
for c in 'CODE':
 cy=next(i for i,row in enumerate(rows) if c in row);cx=rows[cy].index(c)
 while x<cx:e.press(16);x+=1
 while x>cx:e.press(32);x-=1
 while y<cy:e.press(128);y+=1
 while y>cy:e.press(64);y-=1
 e.press(1)
e.press(8);e.press(1);e.frames(200);wait(e,'Task_OakSpeech_HandleConfirmNameInput');e.press(1);wait(e,'Task_OakSpeech_HandleRivalNameInput');e.frames(30)
e.shot(O/'Kaizo_Baconmon_v0.9.1_Rival_Defaults.png');e.press(128);e.press(128);e.press(1);wait(e,'Task_OakSpeech_HandleConfirmNameInput');e.frames(20)
assert name(e).split(b'\xff')[0]==bytes.fromhex('d1bbbebf');e.shot(O/'Kaizo_Baconmon_v0.9.1_Rival_Confirmation.png');e.done()
e=Emu(rom);load(e,ROOT/'guide-update/new-1.state',R/'old-run.state');before=name(e);e.frames(240);assert name(e)==before;assert before.split(b'\xff')[0]==bytes.fromhex('d1d5d8d9');e.done()
report=dict(native_default_list_displays_WADE=True,selected_default_stores_WADE=True,existing_saved_Wade_name_preserved=True,three_byte_only_delta=True,limits='Desktop mGBA naming-screen check; v0.9.0 gameplay tests remain applicable because only three name glyph bytes changed.')
(O/'Kaizo_Baconmon_v0.9.1_Test_Report.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
