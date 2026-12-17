#!/usr/bin/env python3
"""Branding overlay; exact supplied wordmark raster, no font substitution."""
from pathlib import Path
import sys,zlib,base64
root=Path(sys.argv[1])
def edit(path, replacements):
    p=root/path
    s=p.read_text()
    for old,new in replacements:
        assert s.count(old)==1, f"{path}: expected one anchor: {old[:100]}"
        s=s.replace(old,new,1)
    p.write_text(s)
raw=zlib.decompress(base64.b64decode("eNqN1k+O0zAUBnBblgg7XwCNLzKqr8SSRdWkq1nOEeYoE8RBMGLB1qzwiJDH99lO2qTtNEFqhuYX137v+Y9Sl9djuZlU7k1nOnX9asvNj+Xuehvqk48rKaUJkeeYZXCxPtldlVrkJQsfZ9kuoS6ygUxF+knKLfl9kmnxZC3tWZtVGumvSXcpm18lCPu70n4rHR6X0g8PbiXdMRWwkkm5uJReDaW7KxlVE5bygH/XZW1ploPyXZbd+1IL+sNnd9tsJCLIYZMMQLFK1OQjpOtn6bNkrVq0wB6UfqIfIyT/D2l6NkJJZflqk1iOaLSVH6LlKCNTlFDBVgZKj4zb/BtfWI7S4+M35BNe8iIjIo8bpaCPC2lE/qHFZ5GupUz4EXmN/k047iqBJKAmBfIFL4EIJL+I/i+6spS2yNdZ6iLlQroi+Wf5dTPLQbnzfvq1bO7L6FdyVA9TvQsHjLAzmloi4+kQ8d5R9lgm8mT//FhyJAzLEZ8IShuVS05YGF6UG0ttxl3JO4CDzMxnOeZ8jsqOeZ7p6GqbTN8Rn36SAwYQ/YCWFQvKRNexTc3sQvacRFmy3qrUuUCC7SfZLGXMMuFrQ2n7JhTJpteypTSSp5/r8AKkuZDtSdo+17VORaosO5gqwyxdl+cxJmiV+kL6In3N0OGuzIHnrLkrB/VBMVIY1B3JAjWzHN9t03aMlNvQz6ZnpHYbxt4ERmp/VzI9Pg//ZuT9lCOdDqy7G3KR9wFLsgnneb8qEaE2se6mWmoW8qyWdP5K5frspvo8k6nWJ9rBPGY4FzV/krjrSe7ZHtJe5lGZcWdyyDMuyx3OBHnjrrPYL+WYZ3GW88rA4bSDkoXEWmwvpMmL5tNaRpnktC5xYZrWpZOs61KW9ly6tTSbpb4mMZberqW6JeuOUGRQ047g4lK2TKe8CU9B3F+CqrsMz0uYOCfpGXoJwrMO9jMkmZ8yuIAdTENyu2Q5cYmkzts9ast2pcIiVq2eSwfW57LDljPJuD7knQ4+3LWbWb53cR+2qxPTjcugQjdBLl5+G4Q7bJSuGzZK+zVtlM3PuFGaP2Gj1LIxSPNZe8PVboUXp/Tb16dN6j/88OHW"))
assert len(raw)==42*76
header='''#pragma once
#include <GfxRenderer.h>
#include <cstdint>
namespace tahfidhBrand {
constexpr int W=336,H=76;
constexpr uint8_t ink[]={
'''+',\n'.join(','.join(str(b) for b in raw[i:i+42]) for i in range(0,len(raw),42))+'''
};
static_assert(sizeof ink==W*H/8);
inline void draw(GfxRenderer& renderer,int top){
 const int left=(renderer.getScreenWidth()-W)/2;
 for(int y=0;y<H;++y)for(int x=0;x<W;++x)
  if(ink[y*(W/8)+x/8]&(128>>(x%8)))renderer.drawPixel(left+x,top+y,true);
}
}
'''
(root/"src/images/TahfidhBrand.h").write_text(header)
base="src/activities/mushaf/"
edit(base+"MushafActivity.h",[
("Bookmarks,Layout,PageJump};","Bookmarks,Layout,PageJump,About};")
])
edit(base+"MushafActivity.cpp",[
('#include "CrossPointSettings.h"','#include "CrossPointSettings.h"\n#include "images/TahfidhBrand.h"'),
('"Bookmarks","Appearance","Home"};','"Bookmarks","Appearance","About","Home"};'),
('"Reading layout","Appearance"};','"Reading layout","Appearance","About"};'),
("screen==Screen::Home?7:screen==Screen::Menu?10:","screen==Screen::Home?8:screen==Screen::Menu?11:"),
("selected==5?2:8):selected;","selected==5?2:selected==6?8:9):selected;"),
("if(!packPresent&&action!=2&&action!=8)return;","if(!packPresent&&action!=2&&action!=8&&action!=9)return;"),
("case 9:screen=Screen::Home;selected=0;break;","case 9:screen=Screen::About;selected=0;break;\n     case 10:screen=Screen::Home;selected=0;break;"),
(" const char* title=screen==Screen::Home?\"TAHFIDH\"",''' if(screen==Screen::About){
  const bool landscape=state.layout!=0;
  const int top=landscape?16:40;
  tahfidhBrand::draw(renderer,top);
  renderer.drawCenteredText(UI_10_FONT_ID,top+90,"Qur'an E-Reader");
  renderer.drawLine(20,top+124,width-20,top+124);
  renderer.drawCenteredText(SMALL_FONT_ID,top+146,"A distraction-free Qur'an reader");
  renderer.drawCenteredText(SMALL_FONT_ID,top+168,"for recitation and memorisation.");
  renderer.drawCenteredText(UI_10_FONT_ID,top+206,"Developed by Tahfidh.com");
  renderer.drawCenteredText(SMALL_FONT_ID,top+240,"Version 0.5 - Experimental");
  renderer.drawLine(20,top+272,width-20,top+272);
  renderer.drawCenteredText(SMALL_FONT_ID,top+290,"Acknowledgements",true,EpdFontFamily::BOLD);
  renderer.drawCenteredText(SMALL_FONT_ID,top+318,"Based on CrossPoint Reader.");
  renderer.drawCenteredText(SMALL_FONT_ID,top+340,"Quran Mushaf Data (QCF V1).");
  renderer.drawCenteredText(SMALL_FONT_ID,top+362,"Preview content - not verified.");
  renderer.drawCenteredText(SMALL_FONT_ID,height-28,"Back: Return");
  return;
 }
 const char* title=screen==Screen::Home?"tahfidh"'''),
(" renderer.displayBuffer(refreshes++%6==0?HalDisplay::HALF_REFRESH:HalDisplay::FAST_REFRESH);"," if(SETTINGS.screenInverted)renderer.invertScreen();\n renderer.displayBuffer(refreshes++%6==0?HalDisplay::HALF_REFRESH:HalDisplay::FAST_REFRESH);")
])
edit("src/activities/boot_sleep/BootActivity.cpp",[
('#include "images/Logo120.h"','#include "images/TahfidhBrand.h"\n#include "CrossPointSettings.h"'),
('  (void)pageWidth;\n  renderer.drawCenteredText(UI_12_FONT_ID, pageHeight / 2 - 32, "TAHFIDH", true, EpdFontFamily::BOLD);\n  renderer.drawCenteredText(UI_10_FONT_ID, pageHeight / 2 + 12, "Madinah Mushaf");\n  renderer.drawCenteredText(SMALL_FONT_ID, pageHeight / 2 + 95, tr(STR_BOOTING));\n  renderer.drawCenteredText(SMALL_FONT_ID, pageHeight - 30, "X4 Dedicated v0.4 EXPERIMENTAL");',
 '  (void)pageWidth;\n  tahfidhBrand::draw(renderer, pageHeight / 2 - 58);\n  renderer.drawCenteredText(UI_10_FONT_ID, pageHeight / 2 + 38, "tahfidh.com");\n  if(SETTINGS.screenInverted)renderer.invertScreen();')
])
print("v0.5: supplied monochrome branding, centred splash and About; explicit dark rendering.")
