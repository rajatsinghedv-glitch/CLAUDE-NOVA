// Loads every DFF / TXD through the game client's own librw (software platform).
#include <cstdio>
#include <cstring>
#include <rw.h>
#include <string>
using namespace rw;
static Raster *rc(Raster *r){ return r; }
int main(int c, char **v){
	Engine::init(); registerMeshPlugin(); registerNativeDataPlugin(); registerAtomicRightsPlugin(); registerMaterialRightsPlugin(); registerMatFXPlugin();
	Engine::open(nil); Engine::start(); engine->driver[PLATFORM_NULL]->rasterCreate = rc; Texture::setCreateDummies(1); Texture::setLoadTextures(0);
	int ok=0, bad=0; long tris=0, texs=0;
	for(int i=1;i<c;i++){
		std::string p=v[i]; StreamFile s; if(!s.open(v[i],"rb")){bad++;continue;}
		if(p.substr(p.size()-3)=="txd"){
			if(!findChunk(&s,ID_TEXDICTIONARY,nil,nil)){bad++;continue;}
			TexDictionary *t=TexDictionary::streamRead(&s); if(!t){bad++;printf("BAD %s\n",v[i]);continue;} texs+=t->count(); FORLIST(l,t->textures){ Texture *x=Texture::fromDict(l); if(!x->raster||x->raster->width<4){bad++;printf("BADTEX %s\n",x->name);} } ok++;
		}else{
			if(!findChunk(&s,ID_CLUMP,nil,nil)){bad++;continue;}
			Clump *k=Clump::streamRead(&s); if(!k||k->countAtomics()!=1){bad++;printf("BAD %s\n",v[i]);continue;}
			FORLIST(l,k->atomics){ Geometry *g=Atomic::fromClump(l)->geometry; tris+=g->numTriangles; if(!g->colors||!g->texCoords[0]||g->meshHeader->totalIndices!=(uint32)g->numTriangles*3||g->matList.numMaterials<1){bad++;printf("BADGEO %s\n",v[i]);} } ok++; k->destroy();
		}
		s.close();
	}
	printf("librw: ok=%d bad=%d triangles=%ld textures=%ld\n",ok,bad,tris,texs); return bad!=0;
}
