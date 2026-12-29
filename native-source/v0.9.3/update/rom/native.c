/* Kaizo Baconmon 0.9.0. New save data use native variables 40F0..40F9.
 * Trainer memberships adapted from Ironmon Tracker (MIT); see bundled notices.
 * No writes to trainer/species tables or the filesystem occur at runtime. */
typedef unsigned char u8;
typedef unsigned short u16;
typedef unsigned int u32;
typedef void (*Callback)(void);
typedef void (*TaskFunc)(u8);
struct Task { TaskFunc func; u8 active,prev,next,priority; short data[16]; };
extern struct Task gTasks[];
extern u8 *gSaveBlock1Ptr;
extern u8 gQuestLogState, gMain[], gPaletteFade[], gPlayerPartyCount;
extern Callback gFieldCallback, gFieldCallback2;
extern u16 gSpecialVar_0x8004;
extern u8 gStringVar1[],gStringVar2[],gStringVar3[];
extern const u8 NG_GuideScript[],NG_TextClean[],NG_TextBroken[],NG_TextEnded[],NG_TextUnknown[];
extern const u8 NG_DNotEntered[],NG_DProgress[],NG_DClean[],NG_DForfeit[],NG_DUnknown[];
extern const u8 gSpeciesInfo[],gTrainers[];
extern const u32 gExperienceTables[][101];
extern u16 VarGet(u16);
extern u8 VarSet(u16,u16),FlagGet(u16),CheckBagHasItem(u16,u16),AddBagItem(u16,u16);
extern u8 *StringCopy(u8 *,const u8 *),*ConvertIntToDecimalStringN(u8 *,int,u8,u8);
extern void Original_OverworldBasic(void),Original_HealPlayerParty(void),Original_DoWhiteOut(void);
extern u8 Original_FlagSet(u16);
extern u8 Original_CreateNPCTrainerParty(void *,u16);
extern u32 GetMonData(void *,int,void *);
extern void SetMonData(void *,int,const void *),CalculateMonStats(void *),GiveMonInitialMoveset(void *);
extern void SetMainCallback2(Callback),CB2_ReturnToField(void),FadeInFromBlack(void);
extern void ScriptContext_SetupScript(const u8 *),ItemMenu_SetExitCallback(Callback),ItemMenu_StartFadeToExitCallback(u8);
extern void FadeScreen(u8,u8),CleanupOverworldWindowsAndTilemaps(void),DestroyTask(u8),StopPokemonLeagueLightingEffectTask(void);
#define BASE 0x40F0
#define V(i) VarGet(BASE+(i))
#define W(i,v) VarSet(BASE+(i),(v))
#define MAGIC 0x4E47
#define GUIDE 347
enum { MAGICVAR,VERSION,LOW,HIGH,SEEN,TAINT,UNKNOWN,ACTIVE,REASON,REASONZONE };
static const u16 moon[][3]={{91},{108},{109},{120},{121},{169},{170},{181},{351},{352},{353},{354}};
static const u16 anne[][3]={{96},{126},{127},{134},{135},{136},{137},{138},{139},{140},{223},{224},{421},{422},{482},{483},{426,427,428}};
static const u16 rock[][3]={{158},{159},{164},{165},{166},{168},{189},{190},{191},{192},{193},{194},{474},{475},{476}};
static const u16 silph[][3]={{286},{336},{337},{338},{339},{340},{341},{342},{343},{344},{345},{349},{373},{374},{375},{376},{377},{378},{379},{380},{381},{382},{383},{384},{385},{386},{387},{388},{389},{390},{391},{432,433,434}};
static const u16 road[][3]={{167},{287},{290},{298},{325},{393},{394},{396},{403},{404},{406},{485}};
static const u16 (*const groups[])[3]={moon,anne,rock,silph,road};
static const u8 totals[]={12,17,15,32,12};
static const u16 bosses[][3]={{414},{415},{416},{417},{418},{420},{419},{350},{410},{411},{412},{413},{438,439,440}};
static const u8 points[]={2,1,1,1,1,1,1,1,2,2,2,2,5,1,1,1,3,5};
static u8 Replay(void) { return gQuestLogState==2 || gQuestLogState==3; }
static u8 Won(const u16 *alts) {
 u8 j; for(j=0;j<3;j++) if(alts[j] && FlagGet(0x500+alts[j])) return 1;
 return 0;
}
u8 NG_Count(u8 d) {
 u8 i,n=0; if(d>=5)return 0;
 for(i=0;i<totals[d];i++)n+=Won(groups[d][i]);
 return n;
}
/* A zone includes all interior floors. The S.S. Anne exterior is a dock. */
u8 NG_Zone(void) {
 u8 m;if(!gSaveBlock1Ptr || gSaveBlock1Ptr[4]!=1)return 0;
 m=gSaveBlock1Ptr[5];
 if(m>=1 && m<=3)return 1;
 if(m>=5 && m<=29)return 2;
 if(m==81 || m==82)return 3;
 if(m>=47 && m<=58)return 4;
 if(m>=39 && m<=41)return 5;
 return 0;
}
static void Reason(u8 reason,u8 zone) {
 /* A detected breach takes precedence over unknown old history. */
 if(V(REASON)==0 || V(REASON)==4 || reason==3) {W(REASON,reason);W(REASONZONE,zone);}
}
void NG_Init(void) {
 u8 i,old=gPlayerPartyCount!=0;
 if(V(MAGICVAR)==MAGIC && V(VERSION)==1)return;
 for(i=0;i<10;i++)W(i,0);
 for(i=0;i<13;i++)if(Won(bosses[i]))old=1;
 for(i=0;i<5;i++)if(NG_Count(i)){W(UNKNOWN,V(UNKNOWN)|(1<<i));old=1;}
 if(old){W(REASON,4);if(NG_Zone())W(UNKNOWN,V(UNKNOWN)|(1<<(NG_Zone()-1)));}
 W(VERSION,1);W(MAGICVAR,MAGIC);
}
static u32 Earned(void) {return V(LOW)|((u32)V(HIGH)<<16);}
static void SaveEarned(u32 bits) {W(LOW,bits);W(HIGH,bits>>16);}
void NG_Refresh(void) {
 u8 i;u32 bits;
 if(!gSaveBlock1Ptr || Replay())return;
 NG_Init();bits=Earned();
 for(i=0;i<13;i++)if(Won(bosses[i]))bits|=1u<<i;
 for(i=0;i<5;i++) {
  if((V(TAINT)|V(UNKNOWN))&(1<<i))bits&=~(1u<<(i+13));
  else if(V(ACTIVE)==i+1 && NG_Count(i)==totals[i])bits|=1u<<(i+13);
 }
 SaveEarned(bits);
}
u16 NG_Score(void) {u8 i;u16 score=0;u32 bits=Earned();for(i=0;i<18;i++)if(bits&(1u<<i))score+=points[i];return score;}
void NG_Tick(void) {
 u8 z,was;u16 bit;
 if(!gSaveBlock1Ptr || Replay())return;
 NG_Init();
 if(!CheckBagHasItem(GUIDE,1))AddBagItem(GUIDE,1);
 z=NG_Zone();was=V(ACTIVE);
 if(z!=was) {
  if(was && NG_Count(was-1)<totals[was-1])W(TAINT,V(TAINT)|(1<<(was-1)));
  if(z) {
   bit=1<<(z-1);
   if((V(SEEN)&bit) && (V(TAINT)&bit) && NG_Count(z-1)<totals[z-1])Reason(1,z);
   W(SEEN,V(SEEN)|bit);
  }
  W(ACTIVE,z);NG_Refresh();
 }
 /* Full trainer scans are throttled in the field; victory hooks refresh immediately. */
 if((*(u32 *)(gMain+0x24)&31)==0)NG_Refresh();
}
void NG_OverworldBasic(void) {NG_Tick();Original_OverworldBasic();}
u8 NG_FlagSet(u16 flag) {u8 result=Original_FlagSet(flag);if(flag>=0x500 && flag<0x800)NG_Refresh();return result;}
void NG_HealPlayerParty(void) {
 u8 z;if(!Replay() && gSaveBlock1Ptr){NG_Init();z=NG_Zone();if(z){W(TAINT,V(TAINT)|(1<<(z-1)));Reason(2,z);NG_Refresh();}}
 Original_HealPlayerParty();
}
void NG_DoWhiteOut(void) {if(!Replay() && gSaveBlock1Ptr){NG_Init();Reason(3,NG_Zone());}Original_DoWhiteOut();}
void NG_BufferScore(void) {
 const u8 *s;NG_Refresh();ConvertIntToDecimalStringN(gStringVar1,NG_Score(),0,2);
 switch(V(REASON)){case 0:s=NG_TextClean;break;case 3:s=NG_TextEnded;break;case 4:s=NG_TextUnknown;break;default:s=NG_TextBroken;break;}
 StringCopy(gStringVar2,s);
}
void NG_BufferDungeon(void) {
 u8 d=gSpecialVar_0x8004;const u8 *s;
 if(d>=5)d=0;
 NG_Refresh();ConvertIntToDecimalStringN(gStringVar1,NG_Count(d),0,2);
 ConvertIntToDecimalStringN(gStringVar2,totals[d],0,2);
 if(V(UNKNOWN)&(1<<d))s=NG_DUnknown;
 else if(V(TAINT)&(1<<d))s=NG_DForfeit;
 else if(Earned()&(1u<<(d+13)))s=NG_DClean;
 else if(V(SEEN)&(1<<d))s=NG_DProgress;
 else s=NG_DNotEntered;
 StringCopy(gStringVar3,s);
}
static void NG_FieldOpen(void) {FadeInFromBlack();ScriptContext_SetupScript(NG_GuideScript);gFieldCallback=0;}
static void NG_ReturnToField(void) {gFieldCallback2=0;gFieldCallback=NG_FieldOpen;SetMainCallback2(CB2_ReturnToField);}
static void NG_UseFromField(u8 id) {
 if(!(gPaletteFade[7]&128)){CleanupOverworldWindowsAndTilemaps();DestroyTask(id);NG_ReturnToField();}
}
void NG_ItemUse(u8 id) {
 if(gTasks[id].data[3]==0){ItemMenu_SetExitCallback(NG_ReturnToField);ItemMenu_StartFadeToExitCallback(id);}
 else {StopPokemonLeagueLightingEffectTask();FadeScreen(1,0);gTasks[id].func=NG_UseFromField;}
}
/* The randomizer may raise a stored trainer level again. Normalize this one
 * encounter at creation, retaining species, personality, IVs, item and custom moves. */
u8 NG_CreateNPCTrainerParty(void *party,u16 trainer) {
 u8 n=Original_CreateNPCTrainerParty(party,trainer),i,j;u16 zero=0,species;u32 exp;
 if(trainer<326 || trainer>328)return n;
 for(i=0;i<n && i<6;i++) {
  u8 *mon=(u8 *)party+100*i;
  species=GetMonData(mon,11,0);
  exp=gExperienceTables[gSpeciesInfo[28*species+19]][8];
  SetMonData(mon,25,&exp);CalculateMonStats(mon);
  /* Default moves must match the corrected level; explicit trainer moves stay explicit. */
  if(!(gTrainers[trainer*40]&1)){for(j=0;j<4;j++)SetMonData(mon,13+j,&zero);GiveMonInitialMoveset(mon);}
 }
 return n;
}
