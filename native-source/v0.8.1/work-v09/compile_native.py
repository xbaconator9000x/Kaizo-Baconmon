from pathlib import Path
import subprocess,os
r=Path(__file__).parent.resolve();p=next((r/'upstream/pret').iterdir());env=os.environ.copy();env['PATH']=str(r/'toolchain/armtools/usr/bin')+':'+env['PATH']
for file in ['modern_generated','runtime','categories','text','descriptions']:
 cmd=['arm-none-eabi-gcc','-c','-mthumb','-mthumb-interwork','-mcpu=arm7tdmi','-mabi=apcs-gnu','-mlong-calls','-O2','-fno-strict-aliasing','-ffunction-sections','-fdata-sections','-fno-common','-fno-toplevel-reorder','-fno-builtin','-DFIRERED','-DREVISION=1','-DENGLISH','-DMODERN=0','-I'+str(p/'include'),'-I'+str(p/'gflib'),'-I'+str(p/'tools/agbcc/include'),'-I'+str(r/'native'),str(r/'native'/(file+'.c')),'-o',str(r/'native'/(file+'.o'))]
 x=subprocess.run(cmd,env=env,capture_output=True,text=True);(r/(file+'-compile.log')).write_text(x.stdout+x.stderr);print(file,x.returncode);print('\n'.join(l for l in x.stderr.splitlines() if 'error:' in l or 'implicit declaration' in l))

 if x.returncode:raise SystemExit(x.returncode)

subprocess.run(['arm-none-eabi-gcc','-x','assembler-with-cpp','-Wa,-meabi=gnu','-c','-DFIRERED','-DREVISION=1','-DENGLISH','-Iinclude','-I.',str(r/'native/battle_scripts.S'),'-o',str(r/'native/battle_scripts.o')],cwd=p,env=env,check=True)
