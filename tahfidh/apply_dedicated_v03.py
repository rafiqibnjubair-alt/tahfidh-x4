#!/usr/bin/env python3
"""Dedicated UI delta, applied after the tested v0.2 source overlay."""
from pathlib import Path
import sys
root=Path(sys.argv[1])
def edit(path, replacements):
    p=root/path
    s=p.read_text()
    for old,new in replacements:
        assert s.count(old)==1, f"{path}: expected unique anchor: {old[:100]}"
        s=s.replace(old,new,1)
    p.write_text(s)

edit("src/activities/mushaf/MushafActivity.h",[
("enum class Screen {Read,Menu,Surahs,Bookmarks,Layout,PageJump};",
 "enum class Screen {Read,Home,Menu,Surahs,Juz,Bookmarks,Layout,PageJump};"),
("Screen screen=Screen::Read;","Screen screen=Screen::Home, parent=Screen::Home;\n bool startHome=false, preview=true, packPresent=false;"),
('MushafActivity(GfxRenderer& r,MappedInputManager& m):Activity("Mushaf",r,m){}',
 'MushafActivity(GfxRenderer& r,MappedInputManager& m,bool home=false):Activity("Mushaf",r,m),startHome(home){}'),
(" void onEnter() override;"," bool isHomeActivity() const override {return screen==Screen::Home;}\n void onEnter() override;")
])
edit("src/activities/mushaf/MushafActivity.cpp",[
('constexpr const char* menu[]={"Continue reading","Select surah","Bookmarks","Toggle bookmark","Hide / reveal ayahs","Reading layout","Go to page","Exit to CrossPoint"};',
 '''constexpr const char* menu[]={"Resume reading","Hide / reveal ayahs","Reading layout","Toggle bookmark","Select surah","Go to juz","Go to page","Bookmarks","Home"};
constexpr const char* home[]={"Continue reading","Select surah","Go to juz","Go to page","Bookmarks","Reading layout"};
// Start pages from the pinned QCF dataset data/quran/juz.json; navigation opens the containing page.
constexpr int juzPages[]={1,22,42,62,82,102,121,142,162,182,201,222,242,262,282,302,322,342,362,382,402,422,442,462,482,502,522,542,562,582};'''),
("void MushafActivity::onEnter(){Activity::onEnter();renderer.setOrientation(GfxRenderer::Orientation::Portrait);readState();applyOrientation();indexOk=readIndex();requestUpdate();}",
 '''void MushafActivity::onEnter(){
 Activity::onEnter();renderer.setOrientation(GfxRenderer::Orientation::Portrait);
 readState();applyOrientation();indexOk=readIndex();
 preview=!Storage.exists("/mushaf/READY-V2");
 packPresent=Storage.exists("/mushaf/001.msp")&&Storage.exists("/mushaf/604.msp")&&indexOk;
 screen=(!startHome&&slot>=0&&packPresent)?Screen::Read:Screen::Home;
 dirty=slot<0;
 requestUpdate();
}'''),
("int MushafActivity::listSize() const {return screen==Screen::Menu?8:screen==Screen::Surahs?114:screen==Screen::Layout?3:screen==Screen::Bookmarks?state.count():0;}",
 "int MushafActivity::listSize() const {return screen==Screen::Home?6:screen==Screen::Menu?9:screen==Screen::Surahs?114:screen==Screen::Juz?30:screen==Screen::Layout?3:screen==Screen::Bookmarks?state.count():0;}"),
(" bool exit=false;", " bool exit=false;"),
("else if(holdRight){if(indexOk){screen=Screen::Surahs;selected=0;", "else if(holdRight){if(indexOk){parent=Screen::Menu;screen=Screen::Surahs;selected=0;"),
("else if(back){if(hide){hide=false;revealed=0;}else exit=true;}","else if(back){if(hide){hide=false;revealed=0;}else{screen=Screen::Home;selected=0;}}"),
("}else if(back){if(screen==Screen::Menu)screen=Screen::Read;else{screen=Screen::Menu;selected=0;}}",
 "}else if(back){if(screen==Screen::Home){if(packPresent)screen=Screen::Read;}else if(screen==Screen::Menu)screen=Screen::Read;else{screen=parent;selected=0;}}"),
("   if(screen==Screen::Menu){switch(selected){case 0:screen=Screen::Read;break;case 1:if(indexOk){screen=Screen::Surahs;selected=0;for(int i=0;i<114;i++)if(surahs[i].page<=state.page)selected=i;}break;case 2:screen=Screen::Bookmarks;selected=0;break;case 3:if(pageOk){state.toggle(state.page);dirty=true;saveState();}screen=Screen::Read;break;case 4:hide=!hide;revealed=0;screen=Screen::Read;break;case 5:screen=Screen::Layout;selected=state.layout;break;case 6:screen=Screen::PageJump;jump=state.page;break;case 7:exit=true;break;}}",
 '''   if(screen==Screen::Home||screen==Screen::Menu){
    const bool fromHome=screen==Screen::Home;
    parent=screen;
    const int action=fromHome?(selected==0?0:selected==1?4:selected==2?5:selected==3?6:selected==4?7:2):selected;
    if(!packPresent&&action!=2)return;
    switch(action){
     case 0:screen=Screen::Read;break;
     case 1:hide=!hide;revealed=0;screen=Screen::Read;break;
     case 2:screen=Screen::Layout;selected=state.layout;break;
     case 3:if(pageOk){state.toggle(state.page);dirty=true;saveState();}screen=Screen::Read;break;
     case 4:if(indexOk){screen=Screen::Surahs;selected=0;for(int i=0;i<114;i++)if(surahs[i].page<=state.page)selected=i;}break;
     case 5:screen=Screen::Juz;selected=0;for(int i=0;i<30;i++)if(juzPages[i]<=state.page)selected=i;break;
     case 6:screen=Screen::PageJump;jump=state.page;break;
     case 7:screen=Screen::Bookmarks;selected=0;break;
     case 8:screen=Screen::Home;selected=0;break;
    }
   }'''),
("   else if(screen==Screen::Bookmarks){int p=state.nth(selected);if(p){hide=false;openPage(p);}}",
 "   else if(screen==Screen::Juz){hide=false;openPage(juzPages[selected]);}\n   else if(screen==Screen::Bookmarks){int p=state.nth(selected);if(p){hide=false;openPage(p);}}"),
("   else if(screen==Screen::Layout)setLayout(selected);",
 "   else if(screen==Screen::Layout){setLayout(selected);if(parent==Screen::Home||!packPresent){screen=Screen::Home;selected=0;}}"),
("  else{int d=down||right?1:-1;if(screen==Screen::Surahs&&(left||right))d*=10;selected=step(selected,d,listSize());}",
 "  else{int d=down||right?1:-1;if((screen==Screen::Surahs||screen==Screen::Juz)&&(left||right))d*=10;selected=step(selected,d,listSize());}"),
(' const char* title=screen==Screen::Menu?"Madinah Mushaf":screen==Screen::Surahs?"Select surah":screen==Screen::Layout?"Reading layout":screen==Screen::PageJump?"Go to page":"Bookmarks";',
 ' const char* title=screen==Screen::Home?"TAHFIDH":screen==Screen::Menu?"Reading menu":screen==Screen::Surahs?"Select surah":screen==Screen::Juz?"Select juz":screen==Screen::Layout?"Reading layout":screen==Screen::PageJump?"Go to page":"Bookmarks";'),
(' renderer.drawCenteredText(UI_12_FONT_ID,12,title,true,EpdFontFamily::BOLD);renderer.drawLine(12,43,width-12,43);',
 ''' renderer.drawCenteredText(UI_12_FONT_ID,8,title,true,EpdFontFamily::BOLD);
 renderer.drawCenteredText(SMALL_FONT_ID,36,preview?"PREVIEW - NOT VERIFIED":"Madinah Mushaf");
 renderer.drawLine(12,60,width-12,60);'''),
(" const int n=listSize(),rh=state.layout?45:65,capacity=(height-88)/rh;int first=selected/capacity*capacity;",
 " const int n=listSize(),rh=state.layout?44:65,capacity=std::max(1,(height-110)/rh);int first=selected/capacity*capacity;"),
("int y=50+(i-first)*rh;","int y=68+(i-first)*rh;"),
('  if(screen==Screen::Menu)snprintf(text,sizeof text,"%s%s",menu[i],i==1&&!indexOk?" (unavailable)":"");',
 '''  if(screen==Screen::Home){
   if(i==0)snprintf(text,sizeof text,"%s - p. %u",preview?"Preview pages":"Continue reading",unsigned(state.page));
   else snprintf(text,sizeof text,"%s",home[i]);
  }
  else if(screen==Screen::Menu)snprintf(text,sizeof text,"%s",menu[i]);
  else if(screen==Screen::Juz)snprintf(text,sizeof text,"Juz %d  /  page %d",i+1,juzPages[i]);'''),
(' renderer.drawCenteredText(SMALL_FONT_ID,height-28,"Back     Side Up / Down     OK: Open");',
 ''' renderer.drawCenteredText(SMALL_FONT_ID,height-28,packPresent?"Back     Side Up / Down     OK: Open":"Missing Mushaf pack - check SD card");'''),
('  if(state.layout)snprintf(footer,sizeof footer,"%u / 604  -  %s%s%s",unsigned(state.page),state.half?"Bottom":"Top",state.marked(state.page)?" [B]":"",saveError?" SAVE FAILED":"");',
 '  if(state.layout)snprintf(footer,sizeof footer,"%u / 604 - %s%s%s%s",unsigned(state.page),state.half?"Bottom":"Top",state.marked(state.page)?" [B]":"",saveError?" SAVE FAILED":"",preview?" PREVIEW":"");'),
('  else snprintf(footer,sizeof footer,"%u / 604%s%s",unsigned(state.page),state.marked(state.page)?" [B]":"",saveError?" SAVE FAILED":"");',
 '  else snprintf(footer,sizeof footer,"%u / 604%s%s%s",unsigned(state.page),state.marked(state.page)?" [B]":"",saveError?" SAVE FAILED":"",preview?" PREVIEW - UNVERIFIED":"");')
])
edit("src/activities/ActivityManager.cpp",[
('if (path == "/Madinah Mushaf.txt" && Storage.exists("/mushaf/READY-V2")) {',
 'if (path == "/Madinah Mushaf.txt") {'),
("  replaceActivity(std::make_unique<HomeActivity>(renderer, mappedInput, initialMenuItem, cleanInitialRefresh));",
 '''  auto dedicated = makeUniqueNoThrow<MushafActivity>(renderer, mappedInput, true);
  if (dedicated) {
    replaceActivity(std::move(dedicated));
  } else {
    // Preserve a usable recovery interface on allocation failure.
    replaceActivity(std::make_unique<HomeActivity>(renderer, mappedInput, initialMenuItem, cleanInitialRefresh));
  }''')
])
# Preserve the recovery picker and panic route exactly. Bypass old ebook resume only on normal boots.
edit("src/main.cpp",[
('  } else if (resume == BootResume::Silent && snapshotTarget == SILENT_REBOOT_TARGET_READER &&\n             !APP_STATE.openEpubPath.empty()) {',
 '''  } else if (!gpio.deviceIsX3()) {
    if (!isSharedBackPower && mappedInputManager.isPressed(MappedInputManager::Button::Back)) {
      activityManager.goHome(HomeMenuItem::NONE, cleanInitialHome);
    } else {
      activityManager.goToReader("/Madinah Mushaf.txt");
    }
  } else if (resume == BootResume::Silent && snapshotTarget == SILENT_REBOOT_TARGET_READER &&
             !APP_STATE.openEpubPath.empty()) {''')
])
edit("src/activities/boot_sleep/BootActivity.cpp",[
("  renderer.drawImage(Logo120, (pageWidth - 120) / 2, (pageHeight - 120) / 2, 120, 120);\n  renderer.drawCenteredText(UI_10_FONT_ID, pageHeight / 2 + 70, tr(STR_CROSSPOINT), true, EpdFontFamily::BOLD);",
 '  (void)pageWidth;\n  renderer.drawCenteredText(UI_12_FONT_ID, pageHeight / 2 - 32, "TAHFIDH", true, EpdFontFamily::BOLD);\n  renderer.drawCenteredText(UI_10_FONT_ID, pageHeight / 2 + 12, "Madinah Mushaf");'),
("  renderer.drawCenteredText(SMALL_FONT_ID, pageHeight - 30, CROSSPOINT_VERSION);",
 '  renderer.drawCenteredText(SMALL_FONT_ID, pageHeight - 30, "X4 Dedicated v0.3 EXPERIMENTAL");')
])
edit("src/activities/boot_sleep/SleepActivity.cpp",[
("  renderer.drawImage(Logo120, (pageWidth - 120) / 2, (pageHeight - 120) / 2, 120, 120);\n  renderer.drawCenteredText(UI_10_FONT_ID, pageHeight / 2 + 70, tr(STR_CROSSPOINT), true, EpdFontFamily::BOLD);",
 '  (void)pageWidth;\n  renderer.drawCenteredText(UI_12_FONT_ID, pageHeight / 2 - 32, "TAHFIDH", true, EpdFontFamily::BOLD);\n  renderer.drawCenteredText(UI_10_FONT_ID, pageHeight / 2 + 12, "Madinah Mushaf");')
])
print("Dedicated v0.3 overlay applied; no bootloader, partition or hardware changes.")
