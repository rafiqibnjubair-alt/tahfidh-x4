#!/usr/bin/env python3
from pathlib import Path
import sys
root=Path(sys.argv[1])
def edit(path, replacements):
    p=root/path
    text=p.read_text()
    for old,new in replacements:
        assert text.count(old)==1, f"{path}: expected one anchor {old[:100]}"
        text=text.replace(old,new,1)
    p.write_text(text)

base="src/activities/mushaf/"
edit(base+"MushafCore.h",[
("inline bool newer(uint32_t a,uint32_t b)", """// One press reveals one ayah; next press after the final ayah advances.
inline bool recallForward(State& s,int& revealed,int ayahs){
 if(revealed<ayahs){++revealed;return false;}
 if(!advance(s,1))return false;
 revealed=0;return true;
}
inline bool newer(uint32_t a,uint32_t b)""")
])
edit(base+"MushafActivity.h",[
(" void turn(int delta);"," void recallNext(); void drawEye(int x,int y); void toggleDark(); void turn(int delta);")
])
edit(base+"MushafActivity.cpp",[
('#include "fontIds.h"','#include "fontIds.h"\n#include "CrossPointSettings.h"'),
('"Go to page","Bookmarks","Home"};','"Go to page","Bookmarks","Appearance","Home"};'),
('"Go to page","Bookmarks","Reading layout"};','"Go to page","Bookmarks","Reading layout","Appearance"};'),
("screen==Screen::Home?6:screen==Screen::Menu?9:","screen==Screen::Home?7:screen==Screen::Menu?10:"),
("void MushafActivity::setLayout(int layout)", """void MushafActivity::recallNext(){
 if(!pageOk)return;
 if(recallForward(state,revealed,ayahs)){dirty=true;pageOk=false;}
}
void MushafActivity::toggleDark(){
 SETTINGS.screenInverted=SETTINGS.screenInverted?0:1;
 SETTINGS.saveToFile();
 refreshes=0;
}
void MushafActivity::drawEye(int x,int y){
 renderer.drawLine(x,y+7,x+7,y+1);
 renderer.drawLine(x+7,y+1,x+15,y+1);
 renderer.drawLine(x+15,y+1,x+22,y+7);
 renderer.drawLine(x+22,y+7,x+15,y+13);
 renderer.drawLine(x+15,y+13,x+7,y+13);
 renderer.drawLine(x+7,y+13,x,y+7);
 renderer.fillRect(x+9,y+5,5,5,true);
 if(hide){
  renderer.drawLine(x+2,y,x+20,y+14);
  renderer.drawLine(x+2,y+1,x+20,y+15);
 }
}
void MushafActivity::setLayout(int layout)"""),
("else if(ok){if(hide&&pageOk&&ayahs){revealed=std::min(revealed+1,ayahs);}else{screen=Screen::Menu;selected=0;}}",
 "else if(ok){if(hide&&pageOk){recallNext();}else{screen=Screen::Menu;selected=0;}}"),
("else if(hide&&pageOk&&ayahs&&(up||down)){revealed=std::clamp(revealed+(down?1:-1),0,ayahs);}",
 "else if(hide&&pageOk&&(up||down)){if(down)recallNext();else if(ayahs)revealed=std::max(0,revealed-1);else turn(-1);}"),
("selected==4?7:2):selected;","selected==4?7:selected==5?2:8):selected;"),
("if(!packPresent&&action!=2)return;","if(!packPresent&&action!=2&&action!=8)return;"),
("case 8:screen=Screen::Home;selected=0;break;",
 "case 8:toggleDark();break;\n     case 9:screen=Screen::Home;selected=0;break;"),
('else snprintf(text,sizeof text,"%s",home[i]);',
 'else if(i==6)snprintf(text,sizeof text,"Appearance: %s",SETTINGS.screenInverted?"Dark":"Light");\n   else snprintf(text,sizeof text,"%s",home[i]);'),
('else if(screen==Screen::Menu)snprintf(text,sizeof text,"%s",menu[i]);',
 'else if(screen==Screen::Menu){if(i==8)snprintf(text,sizeof text,"Appearance: %s",SETTINGS.screenInverted?"Dark":"Light");else snprintf(text,sizeof text,"%s",menu[i]);}'),
('const int n=listSize(),rh=state.layout?44:65,capacity=std::max(1,(height-110)/rh);',
 'const int n=listSize(),rh=state.layout?44:60,capacity=std::max(1,(height-110)/rh);'),
('  if(state.layout)snprintf(footer,sizeof footer,"%u / 604 - %s%s%s%s",unsigned(state.page),state.half?"Bottom":"Top",state.marked(state.page)?" [B]":"",saveError?" SAVE FAILED":"",preview?" PREVIEW":"");',
 '  if(state.layout)snprintf(footer,sizeof footer,"%u/604 %s%s%s%s",unsigned(state.page),state.half?"Bottom":"Top",state.marked(state.page)?" [B]":"",saveError?" SAVE FAILED":"",preview?" PREVIEW":"");'),
('if(hide&&pageOk&&ayahs)snprintf(footer,sizeof footer,"Recall %d/%d  OK: Reveal",revealed,ayahs);',
 '''if(hide&&pageOk&&ayahs){
   if(revealed<ayahs)snprintf(footer,sizeof footer,"%d/%d  OK: Reveal",revealed,ayahs);
   else if(state.page==PAGES&&(!state.layout||state.half))snprintf(footer,sizeof footer,"Complete");
   else snprintf(footer,sizeof footer,"%d/%d  OK: Next",revealed,ayahs);
  }'''),
('else if(hide&&pageOk)snprintf(footer,sizeof footer,"Hide unavailable  Back: Show");',
 'else if(hide&&pageOk)snprintf(footer,sizeof footer,"No mask  OK: Next");'),
('else snprintf(footer,sizeof footer,"OK: Menu  Hold OK: Hide");',
 'else snprintf(footer,sizeof footer,"OK: Menu   Hold: Hide");'),
('if(!state.layout)renderer.drawCenteredText(SMALL_FONT_ID,bottom+24,footer);else renderer.drawText(SMALL_FONT_ID,400,bottom+4,footer);',
 '''if(!state.layout)renderer.drawText(SMALL_FONT_ID,12,bottom+24,footer);else renderer.drawText(SMALL_FONT_ID,420,bottom+4,footer);
  drawEye(width-33,bottom+(state.layout?6:26));''')
])
edit("src/activities/boot_sleep/BootActivity.cpp",[
("X4 Dedicated v0.3 EXPERIMENTAL","X4 Dedicated v0.4 EXPERIMENTAL")
])
print("v0.4 offline UX: continuous recall, persistent eye, compact footer and saved appearance.")
