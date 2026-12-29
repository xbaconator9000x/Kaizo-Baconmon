#include <mgba/flags.h>
#include <mgba/core/core.h>
#include <mgba/core/config.h>
#include <mgba-util/vfs.h>
#include <mgba/core/log.h>
#include <stdio.h>
#include <stdlib.h>
static struct mCore* c;
static color_t pixels[240*160];
static void quiet(struct mLogger*l,int c,enum mLogLevel level,const char*f,va_list a){}
static struct mLogger logger={.log=quiet};
void boot(const char* path){mLogSetDefaultLogger(&logger);c=mCoreFind(path);if(!c||!c->init(c))abort();mCoreInitConfig(c,NULL);c->setVideoBuffer(c,pixels,240);if(!mCoreLoadFile(c,path))abort();c->reset(c);}
void frames(int n,int keys){c->setKeys(c,keys);for(int i=0;i<n;i++)c->runFrame(c);}
unsigned read8(unsigned a){return c->busRead8(c,a);}unsigned read16(unsigned a){return c->busRead16(c,a);}unsigned read32(unsigned a){return c->busRead32(c,a);}
void write8(unsigned a,unsigned v){c->busWrite8(c,a,v);}void write16(unsigned a,unsigned v){c->busWrite16(c,a,v);}void write32(unsigned a,unsigned v){c->busWrite32(c,a,v);}
void shot(const char* p){FILE*f=fopen(p,"wb");fprintf(f,"P6\n240 160\n255\n");for(int i=0;i<240*160;i++){unsigned v=pixels[i];unsigned char b[]={v&255,(v>>8)&255,(v>>16)&255};fwrite(b,1,3,f);}fclose(f);}
void save(const char* p){size_t n=c->stateSize(c);void*b=malloc(n);c->saveState(c,b);FILE*f=fopen(p,"wb");fwrite(b,1,n,f);fclose(f);free(b);}
void load(const char* p){size_t n=c->stateSize(c);void*b=malloc(n);FILE*f=fopen(p,"rb");fread(b,1,n,f);fclose(f);c->loadState(c,b);free(b);}
void done(){c->deinit(c);c=NULL;}
void battery_save(const char*p){void*b=NULL;size_t n=c->savedataClone(c,&b);fprintf(stderr,"battery clone size=%zu ptr=%p\n",n,b);if(!b||!n)return;FILE*f=fopen(p,"wb");fwrite(b,1,n,f);fclose(f);free(b);}
void battery_load(const char*p){struct VFile*v=VFileOpen(p,2);if(!v){fprintf(stderr,"open battery failed\n");return;}if(!c->loadSave(c,v)){fprintf(stderr,"load battery failed\n");return;}c->reset(c);}
