"""Hand-drawn reference characters in the target style (skeleton v2).

Used as few-shot examples for Gemini and as the fallback look. Pivots:
shoulders (82,122)/(118,122), hips (96,196)/(104,196), neck (100,104), feet y=296.
"""

KING_SVG = r'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 -40 200 340" data-skel="2">
<defs>
<clipPath id="headclip"><circle cx="100" cy="58" r="48"/></clipPath>
<linearGradient id="robe" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#d9423a"/><stop offset=".65" stop-color="#c7352e"/><stop offset="1" stop-color="#9e2620"/></linearGradient>
<linearGradient id="gold" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffe27a"/><stop offset="1" stop-color="#e0a516"/></linearGradient>
</defs>
<g id="leg_l"><line x1="96" y1="196" x2="88" y2="286" stroke="#222" stroke-width="6" stroke-linecap="round"/><path d="M76 296 Q76 284 90 284 L94 284 Q96 290 96 296 Z" fill="#5a3a22" stroke="#222" stroke-width="2.5" stroke-linejoin="round"/></g>
<g id="leg_r"><line x1="104" y1="196" x2="112" y2="286" stroke="#222" stroke-width="6" stroke-linecap="round"/><path d="M124 296 Q124 284 110 284 L106 284 Q104 290 104 296 Z" fill="#5a3a22" stroke="#222" stroke-width="2.5" stroke-linejoin="round"/></g>
<g id="body">
<line x1="100" y1="104" x2="100" y2="198" stroke="#222" stroke-width="6" stroke-linecap="round"/>
<path d="M80 114 Q100 106 120 114 L134 222 Q100 230 66 222 Z" fill="url(#robe)" stroke="#222" stroke-width="3" stroke-linejoin="round"/>
<path d="M120 114 L134 222 Q122 226 112 227 L116 118 Z" fill="#000" opacity=".12"/>
<rect x="95" y="112" width="10" height="114" fill="url(#gold)" stroke="#222" stroke-width="2"/>
<path d="M68 208 Q100 216 132 208 L134 222 Q100 230 66 222 Z" fill="url(#gold)" stroke="#222" stroke-width="2"/>
<rect x="73" y="166" width="54" height="9" rx="2" fill="#6b3e1f" stroke="#222" stroke-width="2"/>
<rect x="95" y="164" width="10" height="13" rx="2" fill="url(#gold)" stroke="#222" stroke-width="1.5"/>
<path d="M80 114 Q100 126 120 114 Q100 108 80 114 Z" fill="#7a1f1a" stroke="#222" stroke-width="2"/>
</g>
<g id="arm_l"><line x1="82" y1="122" x2="66" y2="186" stroke="#222" stroke-width="5.5" stroke-linecap="round"/><polygon points="74,118 90,123 81,160 66,156" fill="#c7352e" stroke="#222" stroke-width="2.5" stroke-linejoin="round"/><circle cx="66" cy="187" r="4.5" fill="#fff" stroke="#222" stroke-width="2.5"/></g>
<g id="arm_r"><line x1="118" y1="122" x2="134" y2="186" stroke="#222" stroke-width="5.5" stroke-linecap="round"/><polygon points="126,118 110,123 119,160 134,156" fill="#c7352e" stroke="#222" stroke-width="2.5" stroke-linejoin="round"/><circle cx="134" cy="187" r="4.5" fill="#fff" stroke="#222" stroke-width="2.5"/></g>
<g id="head">
<circle cx="100" cy="58" r="48" fill="#fff"/>
<g clip-path="url(#headclip)"><circle cx="100" cy="58" r="48" fill="#e2e2e2"/><circle cx="109" cy="50" r="47" fill="#fff"/></g>
<circle cx="100" cy="58" r="48" fill="none" stroke="#222" stroke-width="4"/>
<path d="M66 18 L62 -14 L80 4 L100 -22 L120 4 L138 -14 L134 18 Q100 10 66 18 Z" fill="url(#gold)" stroke="#222" stroke-width="3" stroke-linejoin="round"/>
<path d="M66 18 Q100 10 134 18 L135 28 Q100 20 65 28 Z" fill="#e0a516" stroke="#222" stroke-width="3" stroke-linejoin="round"/>
<circle cx="100" cy="21" r="4" fill="#d6322b" stroke="#222" stroke-width="1.5"/><circle cx="82" cy="23" r="3" fill="#2e86de" stroke="#222" stroke-width="1.5"/><circle cx="118" cy="23" r="3" fill="#2e86de" stroke="#222" stroke-width="1.5"/>
<circle cx="62" cy="-14" r="3.5" fill="#ffe27a" stroke="#222" stroke-width="1.5"/><circle cx="100" cy="-22" r="3.5" fill="#ffe27a" stroke="#222" stroke-width="1.5"/><circle cx="138" cy="-14" r="3.5" fill="#ffe27a" stroke="#222" stroke-width="1.5"/>
<g id="brows"><path d="M75 44 L95 51" stroke="#222" stroke-width="5.5" stroke-linecap="round"/><path d="M105 51 L125 44" stroke="#222" stroke-width="5.5" stroke-linecap="round"/></g>
<g id="eyes"><ellipse cx="87" cy="60" rx="3.6" ry="4.6" fill="#222"/><ellipse cx="113" cy="60" rx="3.6" ry="4.6" fill="#222"/></g>
<g id="mouth_closed"><path d="M91 86 Q100 80 109 86" fill="none" stroke="#222" stroke-width="3.2" stroke-linecap="round"/></g>
<g id="mouth_open"><path d="M91 82 Q100 78 109 82 Q108 93 100 93 Q92 93 91 82 Z" fill="#5a1d1d" stroke="#222" stroke-width="2.5" stroke-linejoin="round"/></g>
</g>
</svg>'''

PIRATE_SVG = r'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 -40 200 340" data-skel="2">
<defs>
<clipPath id="headclip"><circle cx="100" cy="58" r="48"/></clipPath>
<clipPath id="shirtclip"><path d="M80 114 Q100 106 120 114 L128 206 Q100 212 72 206 Z"/></clipPath>
<clipPath id="sleevel"><polygon points="74,118 90,123 83,152 68,148"/></clipPath><clipPath id="sleever"><polygon points="126,118 110,123 117,152 132,148"/></clipPath>
</defs>
<g id="leg_l"><line x1="96" y1="196" x2="88" y2="284" stroke="#222" stroke-width="6" stroke-linecap="round"/><path d="M84 200 L100 200 L96 236 L82 236 Z" fill="#2f3e57" stroke="#222" stroke-width="2.5" stroke-linejoin="round"/><path d="M76 296 Q76 282 90 282 L95 282 Q96 290 96 296 Z" fill="#2b2b2b" stroke="#222" stroke-width="2.5"/></g>
<g id="leg_r"><line x1="104" y1="196" x2="112" y2="284" stroke="#222" stroke-width="6" stroke-linecap="round"/><path d="M116 200 L100 200 L104 236 L118 236 Z" fill="#2f3e57" stroke="#222" stroke-width="2.5" stroke-linejoin="round"/><path d="M124 296 Q124 282 110 282 L105 282 Q104 290 104 296 Z" fill="#2b2b2b" stroke="#222" stroke-width="2.5"/></g>
<g id="body">
<line x1="100" y1="104" x2="100" y2="198" stroke="#222" stroke-width="6" stroke-linecap="round"/>
<path d="M80 114 Q100 106 120 114 L128 206 Q100 212 72 206 Z" fill="#fff"/>
<g clip-path="url(#shirtclip)" fill="#d6322b"><rect x="60" y="116" width="80" height="11"/><rect x="60" y="138" width="80" height="11"/><rect x="60" y="160" width="80" height="11"/><rect x="60" y="182" width="80" height="11"/><rect x="60" y="204" width="80" height="11"/><rect x="112" y="100" width="30" height="120" fill="#000" opacity=".1"/></g>
<path d="M80 114 Q100 106 120 114 L128 206 Q100 212 72 206 Z" fill="none" stroke="#222" stroke-width="3" stroke-linejoin="round"/>
<rect x="72" y="190" width="56" height="10" rx="2" fill="#5a3a22" stroke="#222" stroke-width="2"/>
<rect x="94" y="188" width="12" height="14" rx="2" fill="#e0a516" stroke="#222" stroke-width="1.5"/>
</g>
<g id="arm_l"><line x1="82" y1="122" x2="66" y2="186" stroke="#222" stroke-width="5.5" stroke-linecap="round"/><polygon points="74,118 90,123 83,152 68,148" fill="#fff"/><g clip-path="url(#sleevel)" fill="#d6322b"><rect x="60" y="126" width="40" height="7"/><rect x="60" y="140" width="40" height="7"/></g><polygon points="74,118 90,123 83,152 68,148" fill="none" stroke="#222" stroke-width="2.5" stroke-linejoin="round"/><circle cx="66" cy="187" r="4.5" fill="#fff" stroke="#222" stroke-width="2.5"/></g>
<g id="arm_r"><line x1="118" y1="122" x2="134" y2="186" stroke="#222" stroke-width="5.5" stroke-linecap="round"/><polygon points="126,118 110,123 117,152 132,148" fill="#fff"/><g clip-path="url(#sleever)" fill="#d6322b"><rect x="100" y="126" width="40" height="7"/><rect x="100" y="140" width="40" height="7"/></g><polygon points="126,118 110,123 117,152 132,148" fill="none" stroke="#222" stroke-width="2.5" stroke-linejoin="round"/><circle cx="134" cy="187" r="4.5" fill="#fff" stroke="#222" stroke-width="2.5"/></g>
<g id="head">
<circle cx="100" cy="58" r="48" fill="#fff"/>
<g clip-path="url(#headclip)"><circle cx="100" cy="58" r="48" fill="#e2e2e2"/><circle cx="109" cy="50" r="47" fill="#fff"/></g>
<circle cx="100" cy="58" r="48" fill="none" stroke="#222" stroke-width="4"/>
<path d="M51 50 A49 49 0 0 1 149 50 Q100 34 51 50 Z" fill="#d6322b" stroke="#222" stroke-width="3" stroke-linejoin="round"/>
<path d="M146 44 L166 36 L160 52 Z M146 48 L168 56 L152 60 Z" fill="#d6322b" stroke="#222" stroke-width="2.5" stroke-linejoin="round"/>
<g fill="#fff"><circle cx="72" cy="30" r="3.2"/><circle cx="90" cy="20" r="3.2"/><circle cx="110" cy="19" r="3.2"/><circle cx="128" cy="28" r="3.2"/><circle cx="100" cy="34" r="3"/><circle cx="82" cy="40" r="2.8"/><circle cx="119" cy="40" r="2.8"/></g>
<g id="brows"><path d="M76 50 L95 54" stroke="#222" stroke-width="5.5" stroke-linecap="round"/><path d="M105 54 L124 50" stroke="#222" stroke-width="5.5" stroke-linecap="round"/></g>
<g id="eyes"><ellipse cx="87" cy="63" rx="3.6" ry="4.6" fill="#222"/><ellipse cx="113" cy="63" rx="3.6" ry="4.6" fill="#222"/></g>
<g id="mouth_closed"><path d="M93 86 L107 85" fill="none" stroke="#222" stroke-width="3.2" stroke-linecap="round"/></g>
<g id="mouth_open"><path d="M91 82 Q100 78 109 82 Q108 93 100 93 Q92 93 91 82 Z" fill="#5a1d1d" stroke="#222" stroke-width="2.5" stroke-linejoin="round"/></g>
</g>
</svg>'''


# Portrait 1080x1920 background example (medieval forge) used as a few-shot reference for SVG backgrounds.
FORGE_BG_SVG = r'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 1920">
<defs>
<linearGradient id="wall" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#7d828c"/><stop offset="1" stop-color="#5f636c"/></linearGradient>
<pattern id="bricks" width="120" height="64" patternUnits="userSpaceOnUse"><rect width="120" height="64" fill="url(#wall)"/><rect x="3" y="3" width="54" height="26" rx="4" fill="#8d929c"/><rect x="63" y="3" width="54" height="26" rx="4" fill="#848993"/><rect x="-27" y="35" width="54" height="26" rx="4" fill="#80858f"/><rect x="33" y="35" width="54" height="26" rx="4" fill="#8f949e"/><rect x="93" y="35" width="54" height="26" rx="4" fill="#878c96"/></pattern>
<pattern id="planks" width="180" height="60" patternUnits="userSpaceOnUse"><rect width="180" height="60" fill="#9a6a40"/><rect y="0" width="180" height="4" fill="#6e4726"/><rect x="0" y="4" width="4" height="56" fill="#7d522e"/><circle cx="160" cy="30" r="3" fill="#6e4726"/></pattern>
<radialGradient id="fire" cx=".5" cy=".55" r=".55"><stop offset="0" stop-color="#fff3b0"/><stop offset=".35" stop-color="#ffb52e"/><stop offset=".75" stop-color="#e2531b"/><stop offset="1" stop-color="#7a1f0c"/></radialGradient>
<radialGradient id="glow" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#ffb347" stop-opacity=".55"/><stop offset="1" stop-color="#ffb347" stop-opacity="0"/></radialGradient>
<linearGradient id="ray" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff6d8" stop-opacity=".45"/><stop offset="1" stop-color="#fff6d8" stop-opacity="0"/></linearGradient>
<linearGradient id="floorShade" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#000" stop-opacity=".35"/><stop offset=".25" stop-color="#000" stop-opacity="0"/></linearGradient>
<radialGradient id="vignette" cx=".5" cy=".55" r=".75"><stop offset=".55" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#1a0d05" stop-opacity=".55"/></radialGradient>
</defs>
<!-- back wall -->
<rect width="1080" height="1520" fill="url(#bricks)"/>
<rect width="1080" height="1520" fill="#3a2414" opacity=".12"/>
<!-- window + light rays -->
<path d="M150 330 V230 A90 90 0 0 1 330 230 V330 Z" fill="#cfe8ff" stroke="#2b2b2b" stroke-width="7"/>
<path d="M240 140 V330 M150 245 H330" stroke="#5b3a22" stroke-width="12"/>
<polygon points="150,330 330,330 760,1520 360,1520" fill="url(#ray)"/>
<!-- ceiling beams and posts -->
<rect x="0" y="0" width="1080" height="110" fill="#5b3a22"/>
<rect x="0" y="100" width="1080" height="26" fill="#3f2715"/>
<g fill="#6b4428" stroke="#2b2b2b" stroke-width="6"><rect x="40" y="110" width="70" height="1420"/><rect x="970" y="110" width="70" height="1420"/><rect x="0" y="560" width="1080" height="46"/></g>
<g fill="#000" opacity=".18"><rect x="88" y="110" width="22" height="1420"/><rect x="1018" y="110" width="22" height="1420"/></g>
<!-- banner -->
<path d="M800 650 H960 V1010 L880 960 L800 1010 Z" fill="#c0392b" stroke="#2b2b2b" stroke-width="6" stroke-linejoin="round"/>
<path d="M800 650 H960 V690 H800 Z" fill="#8e2a20"/>
<path d="M880 760 L915 800 L880 880 L845 800 Z" fill="#f2c94c" stroke="#2b2b2b" stroke-width="4"/>
<line x1="780" y1="648" x2="980" y2="648" stroke="#5b3a22" stroke-width="12" stroke-linecap="round"/>
<!-- weapon rack -->
<rect x="560" y="700" width="200" height="22" fill="#7a4b2a" stroke="#2b2b2b" stroke-width="5"/>
<rect x="560" y="900" width="200" height="22" fill="#7a4b2a" stroke="#2b2b2b" stroke-width="5"/>
<g stroke="#2b2b2b" stroke-width="5" stroke-linejoin="round">
<line x1="600" y1="640" x2="600" y2="1060" stroke="#7a4b2a" stroke-width="10"/><path d="M600 600 L585 645 H615 Z" fill="#d6dbe2"/>
<line x1="660" y1="660" x2="660" y2="1060" stroke="#7a4b2a" stroke-width="10"/><path d="M660 610 L645 665 H675 Z" fill="#d6dbe2"/>
<path d="M720 640 L735 655 L735 1000 L705 1000 L705 655 Z" fill="#cfd5dd"/><rect x="690" y="1000" width="60" height="14" fill="#8a5a2b"/><rect x="712" y="1014" width="16" height="50" fill="#5b3a22"/>
</g>
<!-- furnace -->
<path d="M150 1520 V960 Q150 820 320 820 Q490 820 490 960 V1520 Z" fill="#6d6a66" stroke="#2b2b2b" stroke-width="8"/>
<rect x="250" y="420" width="140" height="420" fill="#5c5955" stroke="#2b2b2b" stroke-width="8"/>
<rect x="232" y="400" width="176" height="40" fill="#4c4945" stroke="#2b2b2b" stroke-width="7"/>
<path d="M210 1300 V1080 Q210 990 320 990 Q430 990 430 1080 V1300 Z" fill="#2a1a12" stroke="#2b2b2b" stroke-width="7"/>
<ellipse cx="320" cy="1230" rx="110" ry="80" fill="url(#fire)"/>
<path d="M260 1260 Q280 1150 300 1210 Q315 1120 340 1200 Q360 1140 380 1260 Z" fill="#ffde6b"/>
<circle cx="320" cy="1180" r="330" fill="url(#glow)"/>
<g fill="#4f4c48" opacity=".9"><rect x="170" y="1360" width="70" height="36" rx="6"/><rect x="250" y="1360" width="70" height="36" rx="6"/><rect x="330" y="1360" width="70" height="36" rx="6"/><rect x="410" y="1360" width="60" height="36" rx="6"/></g>
<!-- floor in perspective -->
<polygon points="0,1500 1080,1500 1080,1920 0,1920" fill="url(#planks)"/>
<g stroke="#5e3c1f" stroke-width="5" opacity=".7"><line x1="540" y1="1500" x2="540" y2="1920"/><line x1="380" y1="1500" x2="200" y2="1920"/><line x1="220" y1="1500" x2="-140" y2="1920"/><line x1="700" y1="1500" x2="880" y2="1920"/><line x1="860" y1="1500" x2="1220" y2="1920"/></g>
<rect x="0" y="1500" width="1080" height="420" fill="url(#floorShade)"/>
<rect x="0" y="1490" width="1080" height="18" fill="#3f2715"/>
<ellipse cx="420" cy="1640" rx="420" ry="120" fill="#ffb347" opacity=".14"/>
<!-- edge props, partly cropped -->
<g stroke="#2b2b2b" stroke-width="7" stroke-linejoin="round">
<path d="M-40 1700 Q-40 1560 60 1560 Q160 1560 160 1700 V1860 Q60 1890 -40 1860 Z" fill="#9a6a40"/>
<path d="M-40 1640 Q60 1660 160 1640 M-40 1790 Q60 1810 160 1790" fill="none" stroke="#4a2f19" stroke-width="10"/>
<path d="M880 1690 H1120 L1080 1740 H950 L960 1800 H1040 V1840 H880 V1800 H930 L920 1740 Z" fill="#4c4f55"/>
<path d="M880 1690 H1120 L1110 1705 H890 Z" fill="#6d7179"/>
</g>
<rect width="1080" height="1920" fill="url(#vignette)"/>
</svg>'''


# ---------------------------------------------------------------- extra character styles (same skeleton v2)
HOSE_SVG = r'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 -40 200 340" data-skel="2">
<g id="leg_l"><line x1="96" y1="196" x2="88" y2="286" stroke="#111" stroke-width="11" stroke-linecap="round"/><ellipse cx="80" cy="289" rx="18" ry="8" fill="#111"/></g>
<g id="leg_r"><line x1="104" y1="196" x2="112" y2="286" stroke="#111" stroke-width="11" stroke-linecap="round"/><ellipse cx="120" cy="289" rx="18" ry="8" fill="#111"/></g>
<g id="body"><line x1="100" y1="104" x2="100" y2="198" stroke="#111" stroke-width="6" stroke-linecap="round"/><path d="M78 110Q100 100 122 110Q136 160 124 206Q100 216 76 206Q64 160 78 110Z" fill="#111"/><path d="M76 176Q100 186 124 176L124 206Q100 216 76 206Z" fill="#d23a2a"/><circle cx="92" cy="190" r="4" fill="#fff"/><circle cx="108" cy="190" r="4" fill="#fff"/></g>
<g id="arm_l"><line x1="82" y1="122" x2="66" y2="186" stroke="#111" stroke-width="10" stroke-linecap="round"/><circle cx="66" cy="187" r="9" fill="#fff" stroke="#111" stroke-width="3"/></g>
<g id="arm_r"><line x1="118" y1="122" x2="134" y2="186" stroke="#111" stroke-width="10" stroke-linecap="round"/><circle cx="134" cy="187" r="9" fill="#fff" stroke="#111" stroke-width="3"/></g>
<g id="head"><circle cx="58" cy="18" r="22" fill="#111"/><circle cx="142" cy="18" r="22" fill="#111"/><circle cx="100" cy="58" r="46" fill="#111"/>
<path d="M62 70Q60 40 84 38Q100 48 116 38Q140 40 138 70Q136 100 100 102Q64 100 62 70Z" fill="#f2cfa5"/><ellipse cx="100" cy="74" rx="9" ry="6" fill="#111"/>
<g id="brows"><path d="M80 40Q88 36 95 40" fill="none" stroke="#111" stroke-width="4" stroke-linecap="round"/><path d="M105 40Q112 36 120 40" fill="none" stroke="#111" stroke-width="4" stroke-linecap="round"/></g>
<g id="eyes"><ellipse cx="88" cy="58" rx="7" ry="13" fill="#fff" stroke="#111" stroke-width="2"/><ellipse cx="112" cy="58" rx="7" ry="13" fill="#fff" stroke="#111" stroke-width="2"/><path d="M84 56L92 56 90 68 86 68Z" fill="#111"/><path d="M108 56L116 56 114 68 110 68Z" fill="#111"/></g>
<g id="mouth_closed"><path d="M78 84Q100 100 122 84" fill="none" stroke="#111" stroke-width="3.5" stroke-linecap="round"/></g>
<g id="mouth_open"><path d="M80 84Q100 108 120 84Q100 92 80 84Z" fill="#5a1010" stroke="#111" stroke-width="3" stroke-linejoin="round"/></g></g>
</svg>'''

FLAT_SVG = r'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 -40 200 340" data-skel="2">
<g id="leg_l"><line x1="96" y1="196" x2="88" y2="284" stroke="#24305e" stroke-width="13" stroke-linecap="round"/><path d="M74 296Q74 284 90 284L96 284 96 296Z" fill="#f3f3f3"/></g>
<g id="leg_r"><line x1="104" y1="196" x2="112" y2="284" stroke="#24305e" stroke-width="13" stroke-linecap="round"/><path d="M126 296Q126 284 110 284L104 284 104 296Z" fill="#f3f3f3"/></g>
<g id="body"><path d="M78 112Q100 104 122 112L124 204 76 204Z" fill="#2bb3a3"/><path d="M110 108L122 112 124 204 112 204Z" fill="#1f978a"/><path d="M90 110L100 128 110 110Z" fill="#a0673f"/><rect x="76" y="198" width="48" height="10" rx="3" fill="#24305e"/></g>
<g id="arm_l"><line x1="82" y1="122" x2="66" y2="186" stroke="#a0673f" stroke-width="9" stroke-linecap="round"/><polygon points="72,114 92,120 86,146 68,142" fill="#2bb3a3"/><circle cx="66" cy="187" r="6" fill="#a0673f"/></g>
<g id="arm_r"><line x1="118" y1="122" x2="134" y2="186" stroke="#a0673f" stroke-width="9" stroke-linecap="round"/><polygon points="128,114 108,120 114,146 132,142" fill="#1f978a"/><circle cx="134" cy="187" r="6" fill="#a0673f"/></g>
<g id="head"><circle cx="54" cy="66" r="7" fill="#8f5a36"/><circle cx="146" cy="66" r="7" fill="#8f5a36"/><circle cx="100" cy="60" r="46" fill="#a0673f"/>
<path d="M54 56Q52 6 100 6Q150 6 146 56Q140 30 120 28Q96 40 66 30Q56 40 54 56Z" fill="#1d1b26"/>
<g id="brows"><rect x="78" y="46" width="14" height="4" rx="2" fill="#1d1b26"/><rect x="108" y="46" width="14" height="4" rx="2" fill="#1d1b26"/></g>
<g id="eyes"><circle cx="86" cy="62" r="4" fill="#1d1b26"/><circle cx="114" cy="62" r="4" fill="#1d1b26"/></g>
<g id="mouth_closed"><path d="M90 82Q100 90 110 82Z" fill="#fff" stroke="#1d1b26" stroke-width="2.5" stroke-linejoin="round"/></g>
<g id="mouth_open"><path d="M89 81Q100 98 111 81Z" fill="#4a1d1d" stroke="#1d1b26" stroke-width="2.5" stroke-linejoin="round"/></g></g>
</svg>'''

DOODLE_SVG = r'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 -40 200 340" data-skel="2">
<g id="leg_l"><line x1="96" y1="196" x2="88" y2="286" stroke="#2a2a2a" stroke-width="4" stroke-linecap="round"/><path d="M78 295Q80 286 92 286Q96 291 95 295Z" fill="#fffdf6" stroke="#2a2a2a" stroke-width="3" stroke-linejoin="round"/></g>
<g id="leg_r"><line x1="104" y1="196" x2="112" y2="286" stroke="#2a2a2a" stroke-width="4" stroke-linecap="round"/><path d="M122 295Q120 286 108 286Q104 291 105 295Z" fill="#fffdf6" stroke="#2a2a2a" stroke-width="3" stroke-linejoin="round"/></g>
<g id="body"><line x1="100" y1="104" x2="100" y2="198" stroke="#2a2a2a" stroke-width="4" stroke-linecap="round"/><path d="M81 113Q99 105 119 114L127 207Q101 213 73 206Z" fill="#fffdf6" stroke="#2a2a2a" stroke-width="3" stroke-linejoin="round"/><path d="M114 124L109 132M118 140L111 150M121 158L113 168M123 176L115 186M124 192L117 201" fill="none" stroke="#2a2a2a" stroke-width="2" stroke-linecap="round"/><path d="M84 116Q86 160 82 204" fill="none" stroke="#2a2a2a" stroke-width="2" stroke-linecap="round"/></g>
<g id="arm_l"><line x1="82" y1="122" x2="66" y2="186" stroke="#2a2a2a" stroke-width="4" stroke-linecap="round"/><path d="M75 118L89 124 84 148 70 144Z" fill="#fffdf6" stroke="#2a2a2a" stroke-width="2.5" stroke-linejoin="round"/><circle cx="66" cy="187" r="5" fill="#fffdf6" stroke="#2a2a2a" stroke-width="2.5"/></g>
<g id="arm_r"><line x1="118" y1="122" x2="134" y2="186" stroke="#2a2a2a" stroke-width="4" stroke-linecap="round"/><path d="M125 118L111 124 116 148 130 144Z" fill="#fffdf6" stroke="#2a2a2a" stroke-width="2.5" stroke-linejoin="round"/><circle cx="134" cy="187" r="5" fill="#fffdf6" stroke="#2a2a2a" stroke-width="2.5"/></g>
<g id="head"><path d="M100 11Q147 9 148 57Q149 104 101 106Q53 105 52 60Q51 13 100 11Z" fill="#fffdf6" stroke="#2a2a2a" stroke-width="3.5" stroke-linejoin="round"/>
<path d="M64 84Q60 74 62 64M68 92Q62 86 60 78" fill="none" stroke="#2a2a2a" stroke-width="1.8" stroke-linecap="round"/>
<path d="M76 12Q86 -4 98 10Q104 -6 116 6Q130 -2 128 14" fill="none" stroke="#2a2a2a" stroke-width="3" stroke-linecap="round"/>
<circle cx="86" cy="62" r="10" fill="none" stroke="#2a2a2a" stroke-width="2"/><circle cx="114" cy="62" r="10" fill="none" stroke="#2a2a2a" stroke-width="2"/><path d="M96 62L104 62" stroke="#2a2a2a" stroke-width="2"/>
<g id="brows"><path d="M77 47L93 45" stroke="#2a2a2a" stroke-width="3.5" stroke-linecap="round"/><path d="M107 45L123 48" stroke="#2a2a2a" stroke-width="3.5" stroke-linecap="round"/></g>
<g id="eyes"><circle cx="86" cy="62" r="2.5" fill="#2a2a2a"/><circle cx="114" cy="62" r="2.5" fill="#2a2a2a"/></g>
<g id="mouth_closed"><path d="M90 85Q97 89 110 83" fill="none" stroke="#2a2a2a" stroke-width="3" stroke-linecap="round"/></g>
<g id="mouth_open"><path d="M91 83Q100 97 110 82Q100 87 91 83Z" fill="#2a2a2a" stroke="#2a2a2a" stroke-width="2" stroke-linejoin="round"/></g></g>
</svg>'''

CAT_SVG = r'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 -40 200 340" data-skel="2">
<g id="leg_l"><line x1="96" y1="196" x2="88" y2="286" stroke="#222" stroke-width="6" stroke-linecap="round"/><ellipse cx="86" cy="290" rx="11" ry="6" fill="#f39a3d" stroke="#222" stroke-width="2.5"/></g>
<g id="leg_r"><line x1="104" y1="196" x2="112" y2="286" stroke="#222" stroke-width="6" stroke-linecap="round"/><ellipse cx="114" cy="290" rx="11" ry="6" fill="#f39a3d" stroke="#222" stroke-width="2.5"/></g>
<g id="body"><path d="M124 196Q170 196 164 150Q160 132 172 126" fill="none" stroke="#222" stroke-width="14" stroke-linecap="round"/><path d="M124 196Q170 196 164 150Q160 132 172 126" fill="none" stroke="#f39a3d" stroke-width="9" stroke-linecap="round"/>
<line x1="100" y1="104" x2="100" y2="198" stroke="#222" stroke-width="6" stroke-linecap="round"/><path d="M80 112Q100 104 120 112Q132 160 124 206Q100 214 76 206Q68 160 80 112Z" fill="#f39a3d" stroke="#222" stroke-width="3" stroke-linejoin="round"/><path d="M88 140Q100 132 112 140Q116 176 100 196Q84 176 88 140Z" fill="#fff2dd"/><path d="M114 120L122 124M116 150L126 152M114 176L124 180" stroke="#c46a17" stroke-width="4" stroke-linecap="round"/></g>
<g id="arm_l"><line x1="82" y1="122" x2="66" y2="186" stroke="#222" stroke-width="5.5" stroke-linecap="round"/><circle cx="66" cy="187" r="6" fill="#f39a3d" stroke="#222" stroke-width="2.5"/></g>
<g id="arm_r"><line x1="118" y1="122" x2="134" y2="186" stroke="#222" stroke-width="5.5" stroke-linecap="round"/><circle cx="134" cy="187" r="6" fill="#f39a3d" stroke="#222" stroke-width="2.5"/></g>
<g id="head"><path d="M58 40L56 -6 92 16Z" fill="#f39a3d" stroke="#222" stroke-width="3" stroke-linejoin="round"/><path d="M142 40L144 -6 108 16Z" fill="#f39a3d" stroke="#222" stroke-width="3" stroke-linejoin="round"/><path d="M64 28L64 6 80 18Z" fill="#ffb7b7"/><path d="M136 28L136 6 120 18Z" fill="#ffb7b7"/>
<circle cx="100" cy="58" r="48" fill="#f39a3d" stroke="#222" stroke-width="4"/><path d="M84 14L88 30M100 12L100 30M116 14L112 30" stroke="#c46a17" stroke-width="4" stroke-linecap="round"/>
<ellipse cx="100" cy="82" rx="24" ry="16" fill="#fff2dd"/><path d="M95 72L105 72 100 78Z" fill="#e5677a"/><path d="M76 78L48 72M76 84L48 88M124 78L152 72M124 84L152 88" stroke="#222" stroke-width="2" stroke-linecap="round"/>
<g id="brows"><line x1="78" y1="48" x2="92" y2="50" stroke="#222" stroke-width="4" stroke-linecap="round"/><line x1="108" y1="50" x2="122" y2="48" stroke="#222" stroke-width="4" stroke-linecap="round"/></g>
<g id="eyes"><ellipse cx="86" cy="61" rx="5" ry="7" fill="#222"/><ellipse cx="114" cy="61" rx="5" ry="7" fill="#222"/><circle cx="88" cy="58" r="2" fill="#fff"/><circle cx="116" cy="58" r="2" fill="#fff"/></g>
<g id="mouth_closed"><path d="M92 84Q96 89 100 84Q104 89 108 84" fill="none" stroke="#222" stroke-width="2.5" stroke-linecap="round"/></g>
<g id="mouth_open"><path d="M92 83Q100 98 108 83Q100 87 92 83Z" fill="#7a1f2b" stroke="#222" stroke-width="2.5" stroke-linejoin="round"/></g></g>
</svg>'''

# Female stick-figure reference: two-layer hair (back hair behind the head circle + front hair cap on top of it),
# thin arched brows, lashes, cheeks, lips, A-line dress with puff sleeves.
LADY_SVG = r'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 -40 200 340" data-skel="2">
<defs>
<clipPath id="ladyclip"><circle cx="100" cy="58" r="48"/></clipPath>
<linearGradient id="ladydress" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#4f8fe0"/><stop offset=".65" stop-color="#3d7bd0"/><stop offset="1" stop-color="#2c5fa8"/></linearGradient>
<linearGradient id="ladyhair" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#8a5228"/><stop offset="1" stop-color="#6b3c1b"/></linearGradient>
</defs>
<g id="leg_l"><line x1="96" y1="196" x2="88" y2="286" stroke="#222" stroke-width="5.5" stroke-linecap="round"/><path d="M78 296 Q78 286 90 286 L94 286 Q96 291 96 296 Z" fill="#c0392b" stroke="#222" stroke-width="2.5" stroke-linejoin="round"/></g>
<g id="leg_r"><line x1="104" y1="196" x2="112" y2="286" stroke="#222" stroke-width="5.5" stroke-linecap="round"/><path d="M122 296 Q122 286 110 286 L106 286 Q104 291 104 296 Z" fill="#c0392b" stroke="#222" stroke-width="2.5" stroke-linejoin="round"/></g>
<g id="body">
<line x1="100" y1="104" x2="100" y2="198" stroke="#222" stroke-width="5.5" stroke-linecap="round"/>
<path d="M84 114 Q100 108 116 114 L114 160 Q100 164 86 160 Z" fill="url(#ladydress)" stroke="#222" stroke-width="3" stroke-linejoin="round"/>
<path d="M86 158 Q100 164 114 158 Q132 196 146 240 Q100 254 54 240 Q68 196 86 158 Z" fill="url(#ladydress)" stroke="#222" stroke-width="3" stroke-linejoin="round"/>
<path d="M114 160 Q132 196 146 240 Q132 245 120 247 Q114 200 106 162 Z" fill="#000" opacity=".12"/>
<path d="M58 232 Q100 246 142 232 L146 240 Q100 254 54 240 Z" fill="#fff" stroke="#222" stroke-width="2"/>
<path d="M86 156 Q100 162 114 156 L114 164 Q100 170 86 164 Z" fill="#fff" stroke="#222" stroke-width="2"/>
<path d="M88 114 Q100 124 112 114 Q100 110 88 114 Z" fill="#fff" stroke="#222" stroke-width="2"/>
</g>
<g id="arm_l"><line x1="82" y1="122" x2="66" y2="186" stroke="#222" stroke-width="5" stroke-linecap="round"/><path d="M90 116 Q72 110 70 126 Q72 140 84 138 Z" fill="#4f8fe0" stroke="#222" stroke-width="2.5" stroke-linejoin="round"/><circle cx="66" cy="187" r="4.5" fill="#fff" stroke="#222" stroke-width="2.5"/></g>
<g id="arm_r"><line x1="118" y1="122" x2="134" y2="186" stroke="#222" stroke-width="5" stroke-linecap="round"/><path d="M110 116 Q128 110 130 126 Q128 140 116 138 Z" fill="#3d7bd0" stroke="#222" stroke-width="2.5" stroke-linejoin="round"/><circle cx="134" cy="187" r="4.5" fill="#fff" stroke="#222" stroke-width="2.5"/></g>
<g id="head">
<path d="M46 60 Q44 2 100 0 Q156 2 154 60 L156 136 Q146 146 132 138 Q128 118 126 100 L74 100 Q72 118 68 138 Q54 146 44 136 Z" fill="url(#ladyhair)" stroke="#222" stroke-width="3" stroke-linejoin="round"/>
<circle cx="100" cy="58" r="48" fill="#fff"/>
<g clip-path="url(#ladyclip)"><circle cx="100" cy="58" r="48" fill="#e2e2e2"/><circle cx="109" cy="50" r="47" fill="#fff"/></g>
<circle cx="100" cy="58" r="48" fill="none" stroke="#222" stroke-width="4"/>
<path d="M50 66 Q46 6 100 6 Q154 6 150 66 Q144 46 132 38 Q120 44 108 34 Q96 44 82 36 Q70 42 62 40 Q54 50 50 66 Z" fill="url(#ladyhair)" stroke="#222" stroke-width="3" stroke-linejoin="round"/>
<path d="M51 62 Q52 92 66 108 Q72 96 68 72 Q64 54 60 46 Z" fill="url(#ladyhair)" stroke="#222" stroke-width="2.5" stroke-linejoin="round"/>
<path d="M149 62 Q148 92 134 108 Q128 96 132 72 Q136 54 140 46 Z" fill="url(#ladyhair)" stroke="#222" stroke-width="2.5" stroke-linejoin="round"/>
<path d="M66 20 Q100 2 134 20 L131 28 Q100 12 69 28 Z" fill="#111" stroke="#222" stroke-width="2"/>
<path d="M78 16 Q90 10 96 14" fill="none" stroke="#b07a4a" stroke-width="2.5" stroke-linecap="round" opacity=".7"/>
<ellipse cx="78" cy="76" rx="7" ry="4" fill="#ff8a9a" opacity=".35"/><ellipse cx="122" cy="76" rx="7" ry="4" fill="#ff8a9a" opacity=".35"/>
<g id="brows"><path d="M78 49 Q86 44 94 48" fill="none" stroke="#3a2412" stroke-width="3" stroke-linecap="round"/><path d="M106 48 Q114 44 122 49" fill="none" stroke="#3a2412" stroke-width="3" stroke-linecap="round"/></g>
<g id="eyes"><ellipse cx="87" cy="61" rx="3.8" ry="5" fill="#222"/><ellipse cx="113" cy="61" rx="3.8" ry="5" fill="#222"/><path d="M83 57 L79 54 M84 56 L82 52" stroke="#222" stroke-width="1.8" stroke-linecap="round"/><path d="M117 57 L121 54 M116 56 L118 52" stroke="#222" stroke-width="1.8" stroke-linecap="round"/></g>
<g id="mouth_closed"><path d="M93 85 Q100 90 107 85" fill="#e0475b" stroke="#a52a3a" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></g>
<g id="mouth_open"><path d="M92 82 Q100 79 108 82 Q107 93 100 93 Q93 93 92 82 Z" fill="#7a1f2b" stroke="#a52a3a" stroke-width="2.4" stroke-linejoin="round"/></g>
</g>
</svg>'''


# Four-legged (natural pose) animal on the quadruped skeleton data-skel="q", facing right.
QUAD_SVG = r'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 -40 200 340" data-skel="q">
<defs>
<clipPath id="qbody"><ellipse cx="95" cy="220" rx="58" ry="30"/></clipPath>
<clipPath id="qhead"><ellipse cx="150" cy="160" rx="42" ry="36"/></clipPath>
<linearGradient id="qfur" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f6a54a"/><stop offset="1" stop-color="#e88a2c"/></linearGradient>
</defs>
<g id="leg_l"><line x1="62" y1="228" x2="58" y2="286" stroke="#222" stroke-width="15" stroke-linecap="round"/><line x1="62" y1="228" x2="58" y2="286" stroke="#d9782a" stroke-width="10" stroke-linecap="round"/><ellipse cx="60" cy="291" rx="10" ry="5.5" fill="#d9782a" stroke="#222" stroke-width="2.5"/></g>
<g id="leg_r"><line x1="76" y1="230" x2="80" y2="286" stroke="#222" stroke-width="15" stroke-linecap="round"/><line x1="76" y1="230" x2="80" y2="286" stroke="#f39c3d" stroke-width="10" stroke-linecap="round"/><ellipse cx="82" cy="291" rx="10" ry="5.5" fill="#fde6c4" stroke="#222" stroke-width="2.5"/></g>
<g id="body">
<path d="M44 214 Q14 200 18 160 Q20 140 32 136 Q38 140 34 150 Q28 176 50 198 Z" fill="url(#qfur)" stroke="#222" stroke-width="3" stroke-linejoin="round"/>
<path d="M22 152 L33 155 M20 168 L33 168 M24 184 L37 181" stroke="#c96a1f" stroke-width="4" stroke-linecap="round"/>
<ellipse cx="95" cy="220" rx="58" ry="30" fill="url(#qfur)"/>
<g clip-path="url(#qbody)">
<ellipse cx="102" cy="246" rx="44" ry="14" fill="#fde6c4"/>
<path d="M60 190 Q66 208 58 222 M80 190 Q88 208 80 224 M100 190 Q108 206 100 222 M120 192 Q126 206 120 220" fill="none" stroke="#c96a1f" stroke-width="6" stroke-linecap="round"/>
<ellipse cx="95" cy="236" rx="60" ry="18" fill="#000" opacity=".08"/>
</g>
<ellipse cx="95" cy="220" rx="58" ry="30" fill="none" stroke="#222" stroke-width="3.5"/>
</g>
<g id="arm_l"><line x1="128" y1="226" x2="126" y2="286" stroke="#222" stroke-width="15" stroke-linecap="round"/><line x1="128" y1="226" x2="126" y2="286" stroke="#d9782a" stroke-width="10" stroke-linecap="round"/><ellipse cx="128" cy="291" rx="10" ry="5.5" fill="#d9782a" stroke="#222" stroke-width="2.5"/></g>
<g id="arm_r"><line x1="142" y1="226" x2="144" y2="286" stroke="#222" stroke-width="15" stroke-linecap="round"/><line x1="142" y1="226" x2="144" y2="286" stroke="#f39c3d" stroke-width="10" stroke-linecap="round"/><ellipse cx="146" cy="291" rx="10" ry="5.5" fill="#fde6c4" stroke="#222" stroke-width="2.5"/></g>
<g id="head">
<path d="M114 140 L118 100 L142 126 Z" fill="url(#qfur)" stroke="#222" stroke-width="3" stroke-linejoin="round"/><path d="M121 128 L122 110 L134 124 Z" fill="#ffb3c1"/>
<path d="M186 140 L182 100 L158 126 Z" fill="url(#qfur)" stroke="#222" stroke-width="3" stroke-linejoin="round"/><path d="M179 128 L178 110 L166 124 Z" fill="#ffb3c1"/>
<ellipse cx="150" cy="160" rx="42" ry="36" fill="url(#qfur)"/>
<g clip-path="url(#qhead)">
<path d="M150 124 L150 138 M138 126 L141 138 M162 126 L159 138" stroke="#c96a1f" stroke-width="4.5" stroke-linecap="round"/>
<ellipse cx="150" cy="182" rx="26" ry="18" fill="#fde6c4"/>
<ellipse cx="160" cy="178" rx="44" ry="26" fill="#000" opacity=".06"/>
</g>
<ellipse cx="150" cy="160" rx="42" ry="36" fill="none" stroke="#222" stroke-width="3.5"/>
<path d="M126 176 L104 172 M126 181 L105 184 M174 176 L196 172 M174 181 L195 184" stroke="#222" stroke-width="1.8" stroke-linecap="round"/>
<path d="M146 168 L154 168 L150 173 Z" fill="#ff7b93" stroke="#222" stroke-width="1.5" stroke-linejoin="round"/>
<g id="brows"><path d="M128 141 Q136 137 144 141" fill="none" stroke="#7a3f12" stroke-width="3" stroke-linecap="round"/><path d="M156 141 Q164 137 172 141" fill="none" stroke="#7a3f12" stroke-width="3" stroke-linecap="round"/></g>
<g id="eyes"><ellipse cx="137" cy="154" rx="7" ry="8.5" fill="#fff" stroke="#222" stroke-width="2"/><ellipse cx="163" cy="154" rx="7" ry="8.5" fill="#fff" stroke="#222" stroke-width="2"/><ellipse cx="138" cy="155" rx="4.5" ry="6.5" fill="#3fae5a"/><ellipse cx="164" cy="155" rx="4.5" ry="6.5" fill="#3fae5a"/><ellipse cx="138" cy="155" rx="1.8" ry="5.5" fill="#111"/><ellipse cx="164" cy="155" rx="1.8" ry="5.5" fill="#111"/><circle cx="140" cy="151" r="1.6" fill="#fff"/><circle cx="166" cy="151" r="1.6" fill="#fff"/></g>
<g id="mouth_closed"><path d="M150 173 L150 177 M142 177 Q146 181 150 177 Q154 181 158 177" fill="none" stroke="#222" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></g>
<g id="mouth_open"><path d="M142 176 Q150 174 158 176 Q157 188 150 188 Q143 188 142 176 Z" fill="#7a1f2b" stroke="#222" stroke-width="2.2" stroke-linejoin="round"/><path d="M146 184 Q150 181 154 184 Q150 187 146 184 Z" fill="#ff7b93"/></g>
</g>
</svg>
'''
