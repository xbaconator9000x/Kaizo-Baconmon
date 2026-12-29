const fs=require('fs'),path=require('path'),vm=require('vm'),crypto=require('crypto'),assert=require('assert');
const root=path.resolve(__dirname,'..'), O=path.join(root,'source/output'), I=path.join(root,'patch-inputs'), D=path.join(root,'intro-patch-kit');
function ips(src,p){const out=Buffer.from(src);let i=5;while(p.subarray(i,i+3).toString()!=='EOF'){const a=p.readUIntBE(i,3),n=p.readUInt16BE(i+3);i+=5;if(n){p.copy(out,a,i,i+n);i+=n;}else{const c=p.readUInt16BE(i);out.fill(p[i+2],a,a+c);i+=3;}}return out;}
function read(n){return fs.readFileSync(path.join(O,n));}
function getROM(label){if(label==='Clean US FireRed 1.1')return fs.readFileSync(path.join(I,'Pokemon - Fire Red Version (U) (V1.1).gba'));
 if(label==='Unrandomized Faster FireRed 1.3.2')return ips(getROM('Clean US FireRed 1.1'),fs.readFileSync(path.join(I,'Faster.FireRed.1.3.2(1).ips')));
 const [,version,variant]=label.match(/^Baconmon v(\S+) (\S+)$/),base=read(`Kaizo_Baconmon_v0.8.8_${variant}.gba`);
 if(version==='0.8.8')return base;
 if(version==='0.9.1'){const b=ips(base,read('Kaizo_Baconmon_v0.9.0_UPGRADE_FROM_v0.8.8.ips'));const S=JSON.parse(fs.readFileSync(path.join(root,'source/source/work-v09/native/original-symbols.json')));Buffer.from('d1bbbebfff','hex').copy(b,S.gNameChoice_Gary-0x8000000);return b;}
 return ips(base,read(`Kaizo_Baconmon_v${version}_UPGRADE_FROM_v0.8.8.ips`));}
async function main(){const results=[];
 for(const [kind,file] of [['rom','Kaizo_Baconmon_ROM_Updater.html']]){
  const html=fs.readFileSync(path.join(D,file),'utf8'),script=html.match(/<script>([\s\S]*)<\/script>/)[1];
  const context=vm.createContext({crypto:crypto.webcrypto,DecompressionStream,Response,Blob,atob,Uint8Array,Array,Error,globalThis:null});context.globalThis=context;vm.runInContext(script+'\nglobalThis.testManifest=MANIFEST;globalThis.testPayload=PAYLOAD;',context);
  const core=context.BaconPatchCore,m=context.testManifest,pool=await core.inflate(context.testPayload);
  for(const route of m.routes){const source=kind==='rom'?getROM(route.label):fs.readFileSync(path.join(I,route.label.startsWith('Stock')?'ironmon_emulator_v3.9.0.apk':'IronMon_BACON_Edition_v0.7.4.apk'));
   const before=crypto.createHash('sha256').update(source).digest('hex'),found=core.identify(before);assert.equal(found.route.label,route.label);
   const output=await core.apply(source,route,pool);const expected=kind==='rom'?read(route.output_name):fs.readFileSync(path.join(I,route.output_name));assert(Buffer.from(output).equals(expected));
   assert.equal(crypto.createHash('sha256').update(source).digest('hex'),before);
   const broken=Buffer.from(source);broken[100]^=1;await assert.rejects(()=>core.apply(broken,route,pool),/Input verification failed/);
   assert.throws(()=>core.identify(crypto.createHash('sha256').update(broken).digest('hex')),/not one of the supported/);
   results.push({type:kind,input:route.label,output_sha256:route.output_sha256,byte_identical:true,input_unchanged:true,damaged_input_rejected:true});
  }
  for(const latest of m.latest)assert(core.identify(latest.sha256).latest);
  assert.throws(()=>core.identify('0'.repeat(64)),/not one of the supported/);
  const route=m.routes[0],source=kind==='rom'?getROM(route.label):fs.readFileSync(path.join(I,'ironmon_emulator_v3.9.0.apk')),badPool=Uint8Array.from(pool);badPool.fill(0);
  await assert.rejects(()=>core.apply(source,route,badPool),/failed verification/);
 }
 const report={passed:results.length,results,wrong_versions_rejected:true,damaged_payloads_rejected:true,already_current_detected:true,execution:'Actual scripts extracted from each standalone HTML, run under Node WebCrypto and DecompressionStream. Browser UI tests are reported separately.'};
 fs.writeFileSync(path.join(D,'Patcher_Tests.json'),JSON.stringify(report,null,2));console.log(JSON.stringify({passed:results.length,wrong_versions_rejected:true,damaged_payloads_rejected:true}));}
module.exports={getROM};
if(require.main===module)main().catch(e=>{console.error(e);process.exit(1)});
