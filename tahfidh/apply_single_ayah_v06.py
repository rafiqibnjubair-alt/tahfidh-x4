#!/usr/bin/env python3
"""Independent offline ayah reader; does not change Mushaf state or recall."""
from pathlib import Path
import sys
root=Path(sys.argv[1])
def edit(path, replacements):
 p=root/path
 s=p.read_text()
 for old,new in replacements:
  assert s.count(old)==1,f"{path}: expected unique anchor {old[:110]}"
  s=s.replace(old,new,1)
 p.write_text(s)
base="src/activities/mushaf/"
edit(base+"MushafActivity.h",[
("PageJump,About};","PageJump,About,AyahRead,AyahSurahs};"),
(" void readState();"," std::array<uint16_t,114> ayahCounts{};\n int ayahSurah=1, ayahNumber=1, ayahPart=0, ayahParts=0;\n bool ayahIndexOk=false;\n bool readAyahIndex(); void startAyah(); void turnAyah(int); void drawAyah();\n void readState();")
])
edit(base+"MushafActivity.cpp",[
('"Bookmarks","Appearance","About","Home"};','"Bookmarks","Appearance","About","Home","Single ayah"};'),
('"Reading layout","Appearance","About"};','"Reading layout","Appearance","Single ayah","About"};'),
("screen==Screen::Home?8:screen==Screen::Menu?11:","screen==Screen::Home?9:screen==Screen::Menu?12:"),
("screen==Screen::Surahs?114:screen==Screen::Juz?30:","(screen==Screen::Surahs||screen==Screen::AyahSurahs)?114:screen==Screen::Juz?30:"),
("selected==6?8:9):selected;","selected==6?8:selected==7?11:9):selected;"),
("if(!packPresent&&action!=2&&action!=8&&action!=9)return;","if(!packPresent&&action!=2&&action!=8&&action!=9&&action!=11)return;"),
("case 10:screen=Screen::Home;selected=0;break;","case 10:screen=Screen::Home;selected=0;break;\n     case 11:startAyah();break;"),
("  if(screen==Screen::Read){",'''  if(screen==Screen::AyahRead){
   if(back){screen=Screen::Home;selected=0;applyOrientation();refreshes=0;}
   else if(ok&&ayahIndexOk&&indexOk){screen=Screen::AyahSurahs;selected=ayahSurah-1;}
   else if(ayahIndexOk&&(left||right||up||down))turnAyah(left||down?1:-1);
  }else if(screen==Screen::AyahSurahs){
   if(back){screen=Screen::AyahRead;}
   else if(ok){ayahSurah=selected+1;ayahNumber=1;ayahPart=0;ayahParts=0;screen=Screen::AyahRead;}
   else if(left||right||up||down){selected=step(selected,(down||right?1:-1)*(left||right?10:1),114);}
  }else if(screen==Screen::Read){'''),
("void MushafActivity::drawList(){",'''bool MushafActivity::readAyahIndex(){
 HalFile f;uint8_t head[8],raw[228],extra;
 if(!Storage.openFileForRead("AYH","/ayahs/counts.bin",f)||f.read(head,8)!=8||memcmp(head,"AYI1",4)||f.read(raw,sizeof raw)!=sizeof raw||f.read(&extra,1)>0||checksum(raw,sizeof raw)!=u32(head+4))return false;
 int total=0;
 for(int i=0;i<114;i++){ayahCounts[i]=u16(raw+2*i);if(!ayahCounts[i]||ayahCounts[i]>286)return false;total+=ayahCounts[i];}
 return total==6236;
}
void MushafActivity::startAyah(){
 hide=false;revealed=0;ayahIndexOk=readAyahIndex();
 if(ayahIndexOk&&ayahNumber>ayahCounts[ayahSurah-1]){ayahNumber=1;ayahPart=0;}
 screen=Screen::AyahRead;refreshes=0;
 renderer.setOrientation(GfxRenderer::Orientation::Portrait);
}
void MushafActivity::turnAyah(int d){
 if(d>0){
  if(ayahPart+1<ayahParts){++ayahPart;return;}
  if(ayahNumber<ayahCounts[ayahSurah-1])++ayahNumber;
  else if(ayahSurah<114){++ayahSurah;ayahNumber=1;}
  else return;
  ayahPart=0;ayahParts=0;
 }else{
  if(ayahPart>0){--ayahPart;return;}
  if(ayahNumber>1)--ayahNumber;
  else if(ayahSurah>1){--ayahSurah;ayahNumber=ayahCounts[ayahSurah-1];}
  else return;
  ayahPart=-1;ayahParts=0;
 }
}
void MushafActivity::drawAyah(){
 char line[100],path[48];
 if(!ayahIndexOk){
  renderer.drawCenteredText(UI_12_FONT_ID,310,"Single ayah pack missing");
  renderer.drawCenteredText(SMALL_FONT_ID,350,"Copy ayahs folder to SD card");
  renderer.drawCenteredText(SMALL_FONT_ID,770,"Back: Home");return;
 }
 if(indexOk)snprintf(line,sizeof line,"%s",surahs[ayahSurah-1].name);
 else snprintf(line,sizeof line,"Surah %d",ayahSurah);
 renderer.drawCenteredText(UI_12_FONT_ID,8,line,true,EpdFontFamily::BOLD);
 snprintf(line,sizeof line,"Ayah %d / %u",ayahNumber,unsigned(ayahCounts[ayahSurah-1]));
 renderer.drawCenteredText(SMALL_FONT_ID,38,line);
 renderer.drawLine(16,62,464,62);
 snprintf(path,sizeof path,"/ayahs/%03d/%03d.ayp",ayahSurah,ayahNumber);
 bool valid=false;
 HalFile f;uint8_t h[12],row[60],sum[4];
 if(Storage.openFileForRead("AYH",path,f)&&f.read(h,12)==12&&!memcmp(h,"AY01",4)&&u16(h+4)==ayahSurah&&u16(h+6)==ayahNumber&&u16(h+8)>=1&&u16(h+8)<=604&&u16(h+10)>=1&&u16(h+10)<=255){
  ayahParts=u16(h+10);
  if(ayahPart<0)ayahPart=ayahParts-1;
  ayahPart=std::clamp(ayahPart,0,ayahParts-1);
  bool readOk=true;
  for(int part=0;part<=ayahPart&&readOk;++part){
   if(f.read(sum,4)!=4){readOk=false;break;}
   uint32_t c=~0u;
   for(int y=0;y<672;++y){
    if(f.read(row,sizeof row)!=sizeof row){readOk=false;break;}
    c=crc(c,row,sizeof row);
    if(part==ayahPart)for(int x=0;x<480;++x)if(ink(row,x))renderer.drawPixel(x,y+72,true);
   }
   if(~c!=u32(sum))readOk=false;
  }
  valid=readOk;
 }
 if(!valid){
  ayahParts=0;ayahPart=0;
  renderer.fillRect(0,64,480,680,false);
  renderer.drawCenteredText(UI_12_FONT_ID,340,"Ayah unavailable");
  renderer.drawCenteredText(SMALL_FONT_ID,376,"Preview crop missing or unverified");
 }
 renderer.drawLine(16,752,464,752);
 if(valid&&ayahParts>1)snprintf(line,sizeof line,"Part %d/%d - PREVIEW",ayahPart+1,ayahParts);
 else snprintf(line,sizeof line,"PREVIEW - UNVERIFIED");
 renderer.drawCenteredText(SMALL_FONT_ID,756,line);
 renderer.drawCenteredText(SMALL_FONT_ID,778,"Side: Ayah   OK: Surah   Back: Home");
}
void MushafActivity::drawList(){'''),
('screen==Screen::Surahs?"Select surah"','(screen==Screen::Surahs||screen==Screen::AyahSurahs)?"Select surah"'),
('else if(screen==Screen::Surahs)snprintf(text,sizeof text,"%d. %s  /  %u",i+1,surahs[i].name,unsigned(surahs[i].page));',
 '''else if(screen==Screen::AyahSurahs)snprintf(text,sizeof text,"%d. %s",i+1,surahs[i].name);
  else if(screen==Screen::Surahs)snprintf(text,sizeof text,"%d. %s  /  %u",i+1,surahs[i].name,unsigned(surahs[i].page));'''),
('packPresent?"Back     Side Up / Down     OK: Open":"Missing Mushaf pack - check SD card"',
 '(packPresent||screen==Screen::AyahSurahs)?"Back     Side Up / Down     OK: Open":"Missing Mushaf pack - check SD card"'),
(" if(width!=(state.layout?800:480)||height!=(state.layout?480:800))",''' if(screen==Screen::AyahRead||screen==Screen::AyahSurahs){
  if(width!=480||height!=800){renderer.drawCenteredText(UI_12_FONT_ID,60,"X4 display required");renderer.displayBuffer();return;}
  if(screen==Screen::AyahRead)drawAyah();else drawList();
  if(SETTINGS.screenInverted)renderer.invertScreen();
  renderer.displayBuffer(refreshes++%6==0?HalDisplay::HALF_REFRESH:HalDisplay::FAST_REFRESH);
  return;
 }
 if(width!=(state.layout?800:480)||height!=(state.layout?480:800))'''),
("Version 0.5 - Experimental","Version 0.6 - Experimental")
])
print("v0.6 independent single ayah preview, no recall or changes to Mushaf state")
