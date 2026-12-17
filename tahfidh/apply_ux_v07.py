#!/usr/bin/env python3
"""Offline UX update, applied after v0.6. No hardware or partition changes."""
from pathlib import Path
import sys
root=Path(sys.argv[1])
def edit(path, replacements):
 p=root/path
 s=p.read_text()
 for old,new in replacements:
  assert s.count(old)==1, f"{path}: expected one anchor {old[:100]}"
  s=s.replace(old,new,1)
 p.write_text(s)
base="src/activities/mushaf/"
edit(base+"MushafActivity.h",[
 ("About,AyahRead,AyahSurahs};","About,AyahRead,AyahSurahs,Recent,LastTen};"),
 (" int selected=0,"," int repeatDir=0; unsigned long repeatStart=0, repeatAt=0; bool repeatConsumed=false;\n std::array<uint16_t,3> recent{}; uint32_t recentSeq=0; int recentSlot=-1;\n bool fullRefresh=false; const char* ayahIndexError=\"Missing ayah index\";\n void loadRecent(); void rememberPage(); const char* pageSurah(int) const; void refreshDisplay();\n int selected=0,")
])
edit(base+"MushafActivity.cpp",[
 ('#include "fontIds.h"','#include "fontIds.h"\n#include <Arduino.h>\n#include <HalPowerManager.h>'),
 ('"About","Home","Single ayah"};','"About","Home","Single ayah","Last 10 surahs","Recent reading","Refresh screen"};'),
 ('"Appearance","Single ayah","About"};','"Appearance","Single ayah","About","Last 10 surahs","Recent reading","Refresh screen"};'),
 ("screen==Screen::Home?9:screen==Screen::Menu?12:","screen==Screen::Home?12:screen==Screen::Menu?15:screen==Screen::LastTen?10:screen==Screen::Recent?int(std::count_if(recent.begin(),recent.end(),[](uint16_t p){return p!=0;})):"),
 ("selected==6?8:selected==7?11:9):selected;","selected==6?8:selected==7?11:selected==8?9:selected==9?12:selected==10?13:14):selected;"),
 ("if(!packPresent&&action!=2&&action!=8&&action!=9&&action!=11)return;","if(!packPresent&&action!=2&&action!=8&&action!=9&&action!=11&&action!=14)return;"),
 ("case 11:startAyah();break;","case 11:startAyah();break;\n     case 12:if(indexOk){screen=Screen::LastTen;selected=0;}break;\n     case 13:rememberPage();screen=Screen::Recent;selected=0;break;\n     case 14:fullRefresh=true;break;"),
 ("   else if(screen==Screen::Juz){hide=false;openPage(juzPages[selected]);}","   else if(screen==Screen::Juz){hide=false;openPage(juzPages[selected]);}\n   else if(screen==Screen::LastTen&&indexOk){hide=false;openPage(surahs[104+selected].page);}\n   else if(screen==Screen::Recent){if(selected>=0&&selected<3&&recent[selected]){hide=false;openPage(recent[selected]);}}"),
 (" readState();applyOrientation();indexOk=readIndex();"," readState();loadRecent();applyOrientation();indexOk=readIndex();"),
 ("void MushafActivity::openPage(int p){if(p<1||p>PAGES)return;","void MushafActivity::openPage(int p){if(p<1||p>PAGES)return; if(p!=state.page)rememberPage();"),
 ("void MushafActivity::prepareForSleep(){if(pageOk)saveState();}","void MushafActivity::prepareForSleep(){if(pageOk){saveState();rememberPage();}}"),
 ("else{screen=Screen::Home;selected=0;}}","else{rememberPage();screen=Screen::Home;selected=0;}}"),
 ("void MushafActivity::readState(){",'''// Separate alternating records survive a content-pack replacement.
void MushafActivity::loadRecent(){
 const char* paths[]={"/tahfidh-recent-0.bin","/tahfidh-recent-1.bin"};
 for(int i=0;i<2;++i){
  HalFile f; uint8_t b[18];
  if(!Storage.openFileForRead("MSH",paths[i],f)||f.read(b,sizeof b)!=sizeof b||memcmp(b,"MR01",4)||checksum(b,14)!=u32(b+14))continue;
  if(recentSlot>=0&&!newer(u32(b+4),recentSeq))continue;
  std::array<uint16_t,3> tmp{};bool valid=true;
  for(int j=0;j<3;++j){tmp[j]=u16(b+8+j*2);if(tmp[j]>PAGES)valid=false;}
  if(valid){recent=tmp;recentSeq=u32(b+4);recentSlot=i;}
 }
}
void MushafActivity::rememberPage(){
 // History records reading stops/jumps, not every adjacent page.
 if(!pageOk||state.page<1||state.page>PAGES||recent[0]==state.page)return;
 std::array<uint16_t,3> next{state.page,0,0};int n=1;
 for(auto p:recent)if(p&&p!=state.page&&n<3)next[n++]=p;
 uint8_t b[18]={};memcpy(b,"MR01",4);p32(b+4,recentSeq+1);
 for(int i=0;i<3;++i)p16(b+8+2*i,next[i]);p32(b+14,checksum(b,14));
 int target=recentSlot==0?1:0;
 const char* path=target?"/tahfidh-recent-1.bin":"/tahfidh-recent-0.bin";
 bool ok=false;{HalFile f;if(Storage.openFileForWrite("MSH",path,f)){ok=f.write(b,sizeof b)==sizeof b;f.close();}}
 if(ok){HalFile f;uint8_t check[18];ok=Storage.openFileForRead("MSH",path,f)&&f.read(check,sizeof check)==sizeof check&&!memcmp(b,check,sizeof b);}
 if(ok){recent=next;++recentSeq;recentSlot=target;}
}
const char* MushafActivity::pageSurah(int p) const{
 if(!indexOk)return "";
 int i=0;for(int j=0;j<114;++j){if(surahs[j].page>p)break;i=j;if(surahs[j].page==p)break;}
 return surahs[i].name;
}
void MushafActivity::refreshDisplay(){
 if(fullRefresh){fullRefresh=false;refreshes=0;renderer.displayBuffer(HalDisplay::FULL_REFRESH);}
 else renderer.displayBuffer(refreshes++%6==0?HalDisplay::HALF_REFRESH:HalDisplay::FAST_REFRESH);
}
void MushafActivity::readState(){'''),
 (" const bool up=mappedInput.wasReleased(B::Up),down=mappedInput.wasReleased(B::Down);",''' bool up=mappedInput.wasReleased(B::Up),down=mappedInput.wasReleased(B::Down);
 const bool listRepeat=screen==Screen::Surahs||screen==Screen::AyahSurahs||screen==Screen::Juz||screen==Screen::LastTen;
 if(listRepeat){
  const bool u=mappedInput.isPressed(B::Up),d=mappedInput.isPressed(B::Down);
  const int dir=u==d?0:(d?1:-1);
  const unsigned long now=millis();
  if(dir){
   if(dir!=repeatDir){repeatDir=dir;repeatStart=now;repeatAt=now;repeatConsumed=false;}
   const unsigned long elapsed=now-repeatStart;
   if(elapsed>=450&&now-repeatAt>=(elapsed>=1800?250ul:350ul)){
    const int amount=elapsed>=3000?8:elapsed>=1800?4:1;
    {RenderLock lock(*this);selected=std::clamp(selected+dir*amount,0,listSize()-1);}
    repeatAt=now;repeatConsumed=true;requestUpdate();return;
   }
  }else if(repeatDir){
   if(repeatConsumed){up=false;down=false;}
   repeatDir=0;repeatConsumed=false;
  }
 }else{repeatDir=0;repeatConsumed=false;}'''),
 ("bool MushafActivity::handleForcedRefresh(){RenderLock lock(*this);refreshes=0;","bool MushafActivity::handleForcedRefresh(){RenderLock lock(*this);fullRefresh=true;"),
 ('  if(SETTINGS.screenInverted)renderer.invertScreen();\n  renderer.displayBuffer(refreshes++%6==0?HalDisplay::HALF_REFRESH:HalDisplay::FAST_REFRESH);','  refreshDisplay();'),
 (' if(SETTINGS.screenInverted)renderer.invertScreen();\n renderer.displayBuffer(refreshes++%6==0?HalDisplay::HALF_REFRESH:HalDisplay::FAST_REFRESH);',' refreshDisplay();'),
 ('preview?"PREVIEW - NOT VERIFIED":"Madinah Mushaf"','"Madinah Mushaf"'),
 ('preview?"Preview pages":"Continue reading"','"Continue reading"'),
 ('preview?" PREVIEW":""','""'),
 ('preview?" PREVIEW - UNVERIFIED":""','""'),
 ('"Preview content - not verified."','"Offline reading edition."'),
 ('"Version 0.6 - Experimental"','"Version 0.7"'),
 ('"Preview crop missing or unverified"','"Check the ayah files on SD card"'),
 ('"Part %d/%d - PREVIEW"','"Part %d/%d"'),
 ('else snprintf(line,sizeof line,"PREVIEW - UNVERIFIED");','else line[0]=0;'),
 ('  drawEye(width-33,bottom+(state.layout?6:26));',''),
 ('  renderer.drawCenteredText(UI_12_FONT_ID,310,"Single ayah pack missing");','  renderer.drawCenteredText(UI_12_FONT_ID,310,ayahIndexError);'),
 ('  renderer.drawCenteredText(SMALL_FONT_ID,350,"Copy ayahs folder to SD card");','  renderer.drawCenteredText(SMALL_FONT_ID,350,"Check /ayahs/counts.bin on SD");'),
 (' if(!Storage.openFileForRead("AYH","/ayahs/counts.bin",f)||f.read(head,8)!=8||memcmp(head,"AYI1",4)||f.read(raw,sizeof raw)!=sizeof raw||f.read(&extra,1)>0||checksum(raw,sizeof raw)!=u32(head+4))return false;', ''' ayahIndexError="Missing ayah index";
 if(!Storage.openFileForRead("AYH","/ayahs/counts.bin",f))return false;
 ayahIndexError="Invalid ayah index";
 if(f.read(head,8)!=8||memcmp(head,"AYI1",4)||f.read(raw,sizeof raw)!=sizeof raw||checksum(raw,sizeof raw)!=u32(head+4))return false;
 if(f.read(&extra,1)==1)return false;'''),
 ('screen==Screen::PageJump?"Go to page":"Bookmarks"','screen==Screen::PageJump?"Go to page":screen==Screen::Recent?"Recent reading":screen==Screen::LastTen?"Last 10 surahs":"Bookmarks"'),
 (' renderer.drawLine(12,60,width-12,60);',''' if(screen==Screen::Home){
  char battery[16];uint16_t percent=0;
  if(powerManager.readBatteryPercentage(percent)&&percent<=100)snprintf(battery,sizeof battery,"%u%%",unsigned(percent));
  else snprintf(battery,sizeof battery,"--%%");
  renderer.drawText(SMALL_FONT_ID,width-70,12,battery);
 }
 renderer.drawLine(12,60,width-12,60);'''),
 (' if(!n)renderer.drawCenteredText(UI_12_FONT_ID,100,"No bookmarks yet");',' if(!n)renderer.drawCenteredText(UI_12_FONT_ID,100,screen==Screen::Recent?"No recent reading yet":"No bookmarks yet");'),
 ('  else snprintf(text,sizeof text,"Page %d",state.nth(i));','''  else if(screen==Screen::LastTen)snprintf(text,sizeof text,"%d. %s / p. %u",105+i,surahs[104+i].name,unsigned(surahs[104+i].page));
  else if(screen==Screen::Recent)snprintf(text,sizeof text,"p. %u - %.30s",unsigned(recent[i]),pageSurah(recent[i]));
  else snprintf(text,sizeof text,"p. %d - %.30s",state.nth(i),pageSurah(state.nth(i)));''')
])
edit("src/activities/boot_sleep/SleepActivity.cpp",[
 ('#include "images/Logo120.h"','#include "images/Logo120.h"\n#include "images/TahfidhBrand.h"'),
 ('  Activity::onEnter();\n\n  const bool renderQuickResume','  Activity::onEnter();\n  // Dedicated X4 sleep screen. Keep the upstream USB calibration path.\n  display.setInverted(false);\n  renderer.setOrientation(GfxRenderer::Orientation::Portrait);\n  if (gpio.isUsbConnected()) display.refreshVcom();\n  renderDefaultSleepScreen();\n  return;\n\n  const bool renderQuickResume'),
 ('  (void)pageWidth;\n  renderer.drawCenteredText(UI_12_FONT_ID, pageHeight / 2 - 32, "TAHFIDH", true, EpdFontFamily::BOLD);\n  renderer.drawCenteredText(UI_10_FONT_ID, pageHeight / 2 + 12, "Madinah Mushaf");\n  renderer.drawCenteredText(SMALL_FONT_ID, pageHeight / 2 + 95, tr(STR_SLEEPING));','  (void)pageWidth;\n  tahfidhBrand::draw(renderer, pageHeight / 2 - 58);\n  renderer.drawCenteredText(UI_10_FONT_ID, pageHeight / 2 + 38, "Sleeping");'),
 ('  if (SETTINGS.sleepScreen != CrossPointSettings::SLEEP_SCREEN_MODE::LIGHT) {\n    renderer.invertScreen();\n  }','  if (SETTINGS.screenInverted) renderer.invertScreen();')
])
print("v0.7 offline UX overlay applied")
