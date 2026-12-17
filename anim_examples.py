"""Hand-drawn reference characters in the target style (skeleton v2).

Used as few-shot examples for Gemini and as the fallback look. Pivots:
shoulders (82,122)/(118,122), hips (96,196)/(104,196), neck (100,104), feet y=296.
"""

STICK_DETAIL_SVG = r'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 -40 200 340" data-skel="2">
<defs>
<clipPath id="headclip_sd"><circle cx="100" cy="58" r="48"/></clipPath>
<linearGradient id="coatGrad" x1="0" y1="0" x2="1" y2="0">
<stop offset="0" stop-color="#2b3a4a"/>
<stop offset="0.7" stop-color="#1e2936"/>
<stop offset="1" stop-color="#141c26"/>
</linearGradient>
<linearGradient id="vestGrad" x1="0" y1="0" x2="0" y2="1">
<stop offset="0" stop-color="#c2410c"/>
<stop offset="1" stop-color="#9a3412"/>
</linearGradient>
</defs>
<g id="leg_l">
<line x1="96" y1="196" x2="88" y2="284" stroke="#1e293b" stroke-width="6" stroke-linecap="round"/>
<path d="M74 296 Q74 282 88 282 L96 282 Q97 289 96 296 Z" fill="#472816" stroke="#222" stroke-width="2.4" stroke-linejoin="round"/>
<path d="M73 293 L96 293" stroke="#854d0e" stroke-width="2"/>
<path d="M84 283 L84 292" stroke="#fef08a" stroke-width="1.4" stroke-linecap="round"/>
</g>
<g id="leg_r">
<line x1="104" y1="196" x2="112" y2="284" stroke="#1e293b" stroke-width="6" stroke-linecap="round"/>
<path d="M126 296 Q126 282 112 282 L104 282 Q103 289 104 296 Z" fill="#472816" stroke="#222" stroke-width="2.4" stroke-linejoin="round"/>
<path d="M104 293 L127 293" stroke="#854d0e" stroke-width="2"/>
<path d="M116 283 L116 292" stroke="#fef08a" stroke-width="1.4" stroke-linecap="round"/>
</g>
<g id="body">
<line x1="100" y1="104" x2="100" y2="198" stroke="#222" stroke-width="6"/>
<path d="M86 112 L114 112 L120 186 L80 186 Z" fill="url(#vestGrad)" stroke="#222" stroke-width="2.4" stroke-linejoin="round"/>
<polygon points="94,112 100,126 106,112" fill="#f8fafc" stroke="#222" stroke-width="2"/>
<polygon points="98,126 100,138 102,126" fill="#e2e8f0" stroke="#222" stroke-width="1.6"/>
<circle cx="100" cy="148" r="2.2" fill="#fbbf24" stroke="#222" stroke-width="1"/>
<circle cx="100" cy="162" r="2.2" fill="#fbbf24" stroke="#222" stroke-width="1"/>
<circle cx="100" cy="176" r="2.2" fill="#fbbf24" stroke="#222" stroke-width="1"/>
<path d="M76 114 Q100 106 124 114 L132 216 Q100 224 68 216 Z" fill="url(#coatGrad)" stroke="#222" stroke-width="2.6" stroke-linejoin="round"/>
<path d="M84 114 L94 156 L78 148 Z" fill="#334155" stroke="#222" stroke-width="2"/>
<path d="M116 114 L106 156 L122 148 Z" fill="#1e293b" stroke="#222" stroke-width="2"/>
<path d="M104 114 L124 114 L132 216 Q116 220 106 220 Z" fill="#000" opacity="0.2"/>
<rect x="72" y="182" width="56" height="9" rx="2" fill="#3b2514" stroke="#222" stroke-width="2"/>
<rect x="94" y="180" width="12" height="13" rx="2" fill="#f59e0b" stroke="#222" stroke-width="2"/>
<rect x="98" y="184" width="4" height="5" fill="#3b2514" stroke="none"/>
</g>
<g id="arm_l">
<line x1="82" y1="122" x2="66" y2="186" stroke="#222" stroke-width="5.5" stroke-linecap="round"/>
<polygon points="74,118 90,123 83,156 67,151" fill="url(#coatGrad)" stroke="#222" stroke-width="2.4" stroke-linejoin="round"/>
<polygon points="67,148 83,153 81,158 65,153" fill="#334155" stroke="#222" stroke-width="1.8"/>
<circle cx="66" cy="187" r="4.5" fill="#fff" stroke="#222" stroke-width="2.4"/>
</g>
<g id="arm_r">
<line x1="118" y1="122" x2="134" y2="186" stroke="#222" stroke-width="5.5" stroke-linecap="round"/>
<polygon points="126,118 110,123 117,156 133,151" fill="url(#coatGrad)" stroke="#222" stroke-width="2.4" stroke-linejoin="round"/>
<polygon points="117,153 133,148 135,153 119,158" fill="#1e293b" stroke="#222" stroke-width="1.8"/>
<circle cx="134" cy="187" r="4.5" fill="#fff" stroke="#222" stroke-width="2.4"/>
</g>
<g id="head">
<circle cx="100" cy="58" r="48" fill="#ffffff"/>
<g clip-path="url(#headclip_sd)">
<circle cx="100" cy="58" r="48" fill="#e2e8f0"/>
<circle cx="109" cy="50" r="47" fill="#ffffff"/>
</g>
<circle cx="100" cy="58" r="48" fill="none" stroke="#222" stroke-width="4"/>
<path d="M58 34 Q100 24 142 34 Q146 38 136 38 Q100 32 64 38 Q54 38 58 34 Z" fill="#334155" stroke="#222" stroke-width="2.6" stroke-linejoin="round"/>
<path d="M74 33 L80 8 Q100 -2 120 8 L126 33 Q100 27 74 33 Z" fill="#1e293b" stroke="#222" stroke-width="2.6" stroke-linejoin="round"/>
<path d="M75 28 L76 33 Q100 27 124 33 L125 28 Q100 22 75 28 Z" fill="#c2410c" stroke="#222" stroke-width="1.8"/>
<polygon points="84,26 89,28 85,34 81,31" fill="#fbbf24" stroke="#222" stroke-width="1"/>
<g id="brows" stroke="#222" stroke-width="5" stroke-linecap="round">
<path d="M78 48 Q86 44 94 48"/>
<path d="M106 48 Q114 44 122 48"/>
</g>
<g id="eyes">
<ellipse cx="86" cy="62" rx="4.2" ry="5.4" fill="#222"/>
<circle cx="84.8" cy="60.2" r="1.5" fill="#ffffff" stroke="none"/>
<ellipse cx="114" cy="62" rx="4.2" ry="5.4" fill="#222"/>
<circle cx="112.8" cy="60.2" r="1.5" fill="#ffffff" stroke="none"/>
</g>
<g id="mouth_closed">
<path d="M92 84 Q100 88 108 84" fill="none" stroke="#222" stroke-width="3.2" stroke-linecap="round"/>
</g>
<g id="mouth_open">
<path d="M91 81 Q100 78 109 81 Q108 92 100 92 Q92 92 91 81 Z" fill="#7f1d1d" stroke="#222" stroke-width="2.4" stroke-linejoin="round"/>
<path d="M94 88 Q100 85 106 88 Q104 91 100 91 Q96 91 94 88 Z" fill="#f87171" stroke="none"/>
</g>
</g>
</svg>'''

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


# Tall "story-time" cartoon man (data-skel="h"): adult proportions, 3/4 face, forearm + shin groups bend
TOON_MAN_SVG = '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 -40 200 340" data-skel="h">
<defs><linearGradient id="hairG" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#8a5532"/><stop offset="1" stop-color="#6a3f24"/></linearGradient></defs>
<g id="leg_l" stroke="#3b2a22" stroke-width="2.2" stroke-linejoin="round">
<g data-shin="1"><path d="M85 222 L99 222 L98 285 L86 285 Z" fill="#2f4a73"/><path d="M84 280 L99 280 Q100 287 111 289 Q117 291 116 296 L83 296 Q81 288 84 280 Z" fill="#e9e6e0"/><path d="M83 293 L116 293" stroke="#9a948a" stroke-width="2.5"/></g>
<path d="M83 152 Q92 148 101 152 L100 234 Q92 238 84 234 Z" fill="#2f4a73"/>
</g>
<g id="leg_r" stroke="#3b2a22" stroke-width="2.2" stroke-linejoin="round">
<g data-shin="1"><path d="M101 222 L115 222 L114 285 L102 285 Z" fill="#3b5a8a"/><path d="M109 228 L115 228 L114 284 L109 284 Z" fill="#2e4870" stroke="none"/><path d="M100 280 L115 280 Q116 287 127 289 Q133 291 132 296 L99 296 Q97 288 100 280 Z" fill="#fbfaf7"/><path d="M99 293 L132 293" stroke="#9a948a" stroke-width="2.5"/></g>
<path d="M99 152 Q108 148 117 152 L116 234 Q108 238 100 234 Z" fill="#3b5a8a"/>
<path d="M111 155 L117 154 L116 232 L111 234 Z" fill="#2e4870" stroke="none"/>
</g>
<g id="arm_l" stroke="#3b2a22" stroke-width="2.2" stroke-linejoin="round">
<path d="M72 64 Q80 55 89 63 L84 115 Q76 119 68 113 Z" fill="#26805f"/>
<g data-forearm="1"><path d="M68 108 Q76 103 85 108 L84 121 Q76 125 69 121 Z" fill="#26805f"/><path d="M71 120 L83 120 L81 150 L72 150 Z" fill="#e8bea2"/><path d="M71 147 Q68 158 71 166 Q75 172 80 167 Q83 159 81 147 Z" fill="#e8bea2"/><path d="M81 152 Q86 156 82 162" fill="none"/></g>
</g>
<g id="body" stroke="#3b2a22" stroke-width="2.2" stroke-linejoin="round">
<path d="M93 30 L107 30 L108 62 L92 62 Z" fill="#f8d5bd"/>
<path d="M93 31 L107 31 L107 42 Q100 47 93 42 Z" fill="#ecb99b" stroke="none"/>
<path d="M86 56 Q100 68 114 56 L118 62 L117 158 L83 158 L82 62 Z" fill="#f5f5f2"/>
<path d="M90 60 Q100 70 110 60" fill="none" stroke-width="1.8"/>
<path d="M73 63 Q79 56 90 55 Q95 80 93 104 L91 162 L76 162 Q71 118 73 63 Z" fill="#2f9e78"/>
<path d="M127 63 Q121 56 110 55 Q105 80 107 104 L109 162 L124 162 Q129 118 127 63 Z" fill="#2f9e78"/>
<path d="M118 60 Q125 61 127 65 Q129 118 124 161 L117 161 Q121 110 118 60 Z" fill="#237a5d" stroke="none"/>
<path d="M90 55 L97 72 L85 67 Z" fill="#37b08a"/><path d="M110 55 L103 72 L115 67 Z" fill="#2f9e78"/>
<path d="M79 120 L89 120 L89 132 L79 132 Z" fill="#26805f" stroke-width="1.8"/>
<path d="M79 150 L121 150 L122 172 Q110 177 100 170 Q90 177 78 172 Z" fill="#3b5a8a"/>
<path d="M79 150 L121 150 L121 157 L79 157 Z" fill="#4a3426"/><rect x="96" y="150" width="8" height="7" fill="#c9a54a" stroke-width="1.6"/>
</g>
<g id="arm_r" stroke="#3b2a22" stroke-width="2.2" stroke-linejoin="round">
<path d="M111 63 Q120 55 129 64 L132 115 Q124 119 116 113 Z" fill="#2f9e78"/>
<path d="M124 61 Q129 64 129 66 L132 113 Q128 116 125 116 Z" fill="#237a5d" stroke="none"/>
<g data-forearm="1"><path d="M115 108 Q124 103 133 108 L132 121 Q124 125 116 121 Z" fill="#2f9e78"/><path d="M118 120 L130 120 L129 150 L120 150 Z" fill="#f8d5bd"/><path d="M125 121 L130 121 L129 150 L126 150 Z" fill="#ecb99b" stroke="none"/><path d="M119 147 Q116 159 120 167 Q125 173 130 167 Q133 159 130 147 Z" fill="#f8d5bd"/><path d="M120 151 Q114 155 117 162" fill="none"/></g>
</g>
<g id="head" stroke="#3b2a22" stroke-width="2.2" stroke-linejoin="round">
<path d="M70 8 Q64 -30 100 -35 Q136 -36 136 -2 Q136 10 131 15 L74 20 Q69 15 70 8 Z" fill="#5a321c"/>
<ellipse cx="75" cy="10" rx="6.5" ry="9" fill="#f8d5bd"/><path d="M76 5 Q72 10 76 15" fill="none" stroke="#d9a283" stroke-width="2"/>
<path d="M75 -4 Q75 -26 102 -26 Q130 -26 132 0 Q133 14 130 22 Q126 36 114 42 Q106 46 100 44 Q86 42 80 32 Q75 22 75 -4 Z" fill="#f8d5bd"/>
<path d="M127 4 Q133 14 129 24 Q123 37 113 42 Q122 30 124 18 Z" fill="#ecb99b" stroke="none"/>
<path d="M125 9 Q131 17 125 20" fill="none" stroke="#c98d6e" stroke-width="2"/>
<path d="M70 5 Q65 -27 93 -35 Q120 -41 133 -20 Q138 -9 132 2 Q127 -12 117 -12 Q121 -3 112 -1 Q108 -14 96 -11 Q98 -2 88 1 Q86 -7 80 -5 Q77 3 77 13 Q72 11 70 5 Z" fill="url(#hairG)"/>
<path d="M88 -28 Q104 -35 119 -27" fill="none" stroke="#b07a4e" stroke-width="3" stroke-linecap="round"/>
<path d="M75 2 L79 17 L75 18 Z" fill="#5a321c" stroke="none"/>
<g id="brows" fill="none" stroke="#4a2e1e" stroke-width="2.8" stroke-linecap="round"><path d="M88 -5 Q95 -9 101 -6"/><path d="M110 -6 Q116 -9 122 -5"/></g>
<g id="eyes"><ellipse cx="95" cy="8" rx="5.6" ry="4.9" fill="#fff" stroke-width="1.4"/><circle cx="96.6" cy="8.6" r="3.5" fill="#6b4a2b" stroke="none"/><circle cx="96.8" cy="8.8" r="1.7" fill="#1d1410" stroke="none"/><circle cx="98" cy="7" r="1.1" fill="#fff" stroke="none"/><path d="M89 6 Q95 1.6 101 5" fill="none" stroke="#2a1c16" stroke-width="2.2" stroke-linecap="round"/>
<ellipse cx="116" cy="8" rx="4.4" ry="4.7" fill="#fff" stroke-width="1.4"/><circle cx="117.5" cy="8.6" r="3.2" fill="#6b4a2b" stroke="none"/><circle cx="117.7" cy="8.8" r="1.6" fill="#1d1410" stroke="none"/><circle cx="118.8" cy="7" r="1" fill="#fff" stroke="none"/><path d="M111 5.5 Q116 1.8 121 5" fill="none" stroke="#2a1c16" stroke-width="2.2" stroke-linecap="round"/></g>
<g id="mouth_closed"><path d="M104 28 Q110 31.5 116 27" fill="none" stroke="#8a3b2e" stroke-width="2.2" stroke-linecap="round"/></g>
<g id="mouth_open"><path d="M103 26 Q110 24.5 117 26 Q115 35 110 35 Q105 35 103 26 Z" fill="#6e2a24" stroke-width="1.6"/><path d="M106 32 Q110 30 114 32 Q112 35 110 35 Q107 35 106 32 Z" fill="#d86a6a" stroke="none"/></g>
</g>
</svg>'''


# Tall cartoon woman (data-skel="h"): long hair in a separate hair_back group behind the body
TOON_WOMAN_SVG = '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 -40 200 340" data-skel="h">
<defs><linearGradient id="wHair" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#8b4a2b"/><stop offset="1" stop-color="#6e3820"/></linearGradient></defs>
<g id="hair_back" stroke="#3b2a22" stroke-width="2.2" stroke-linejoin="round"><path d="M66 6 Q52 34 55 64 Q57 84 66 95 Q72 101 79 96 Q85 102 92 95 Q99 87 99 70 L100 36 Q98 16 88 4 Z" fill="#6e3820"/><path d="M126 -4 Q142 22 138 50 Q136 62 128 70 Q122 72 118 66 Q120 52 114 40 Q110 30 112 20 Z" fill="#6e3820"/><path d="M130 20 Q134 40 128 62" fill="none" stroke="#552a17" stroke-width="1.6" stroke-linecap="round"/><path d="M62 40 Q60 66 70 90 M78 50 Q78 74 86 94" fill="none" stroke="#552a17" stroke-width="1.8" stroke-linecap="round"/></g>
<g id="leg_l">
<g data-shin="1"><path d="M86 220 L98 220 L96 286 L88 286 Z" fill="#efc4a8"/><path d="M86 222 L88 286 M98 222 L96 286" stroke="#3b2a22" stroke-width="2.2" fill="none"/>
<path d="M86 282 L97 282 Q99 288 108 290 Q112 292 111 296 L85 296 Q83 290 86 282 Z" fill="#b8282f" stroke="#3b2a22" stroke-width="2.2" stroke-linejoin="round"/></g>
<path d="M85 150 L100 150 L99 232 Q92 236 87 232 Z" fill="#efc4a8"/><path d="M85 152 L87 232 M100 152 L99 232" stroke="#3b2a22" stroke-width="2.2" fill="none"/>
</g>
<g id="leg_r">
<g data-shin="1"><path d="M102 220 L114 220 L112 286 L104 286 Z" fill="#f8d5bd"/><path d="M108 222 L114 222 L112 286 L108 286 Z" fill="#efc4a8"/><path d="M102 222 L104 286 M114 222 L112 286" stroke="#3b2a22" stroke-width="2.2" fill="none"/>
<path d="M102 282 L113 282 Q115 288 124 290 Q128 292 127 296 L101 296 Q99 290 102 282 Z" fill="#d6333b" stroke="#3b2a22" stroke-width="2.2" stroke-linejoin="round"/></g>
<path d="M100 150 L116 150 L115 232 Q108 236 102 232 Z" fill="#f8d5bd"/><path d="M100 152 L102 232 M116 152 L115 232" stroke="#3b2a22" stroke-width="2.2" fill="none"/>
</g>
<g id="arm_l">
<path d="M72 70 L86 70 L82 116 L70 114 Z" fill="#efc4a8"/><path d="M73 72 L71 114 M85 72 L81 116" stroke="#3b2a22" stroke-width="2.2" fill="none"/>
<path d="M70 62 Q77 53 88 60 L88 78 Q80 86 70 80 Z" fill="#ecebe7" stroke="#3b2a22" stroke-width="2.2" stroke-linejoin="round"/>
<g data-forearm="1"><circle cx="76" cy="112" r="6" fill="#efc4a8"/><path d="M70 110 L82 110 L80 150 L72 150 Z" fill="#efc4a8"/><path d="M70 112 L72 150 M82 112 L80 150" stroke="#3b2a22" stroke-width="2.2" fill="none"/>
<path d="M71 146 Q68 157 71 165 Q75 171 80 166 Q83 158 81 146 Z" fill="#efc4a8" stroke="#3b2a22" stroke-width="2.2" stroke-linejoin="round"/><path d="M81 151 Q85 155 82 160" fill="none" stroke="#3b2a22" stroke-width="1.8"/></g>
</g>
<g id="skirt" stroke="#3b2a22" stroke-width="2.2" stroke-linejoin="round">
<g data-pose="stand"><path d="M75 144 Q100 150 125 144 Q133 178 139 212 Q100 222 61 212 Q67 178 75 144 Z" fill="#d8333c"/><path d="M113 147 Q125 178 139 212 Q130 216 121 217 Q119 178 113 147 Z" fill="#b0242c" stroke="none"/><path d="M88 150 L80 214 M100 151 L100 218 M112 150 L119 215" fill="none" stroke="#a3222a" stroke-width="1.6"/></g>
<g data-pose="walk"><path d="M75 144 Q100 150 125 144 Q131 176 136 208 Q120 215 102 213 Q80 219 57 211 Q65 178 75 144 Z" fill="#d8333c"/><path d="M113 147 Q124 176 136 208 Q128 212 120 213 Q118 176 113 147 Z" fill="#b0242c" stroke="none"/><path d="M88 150 L76 213 M100 151 L98 214 M112 150 L117 212" fill="none" stroke="#a3222a" stroke-width="1.6"/></g>
<g data-pose="sit"><path d="M73 146 Q100 152 127 146 Q152 146 176 150 Q188 153 187 164 L186 190 Q174 195 163 190 L163 179 Q120 183 74 184 Q68 166 73 146 Z" fill="#d8333c"/><path d="M74 172 Q120 172 186 176 L186 190 Q174 195 163 190 L163 179 Q120 183 74 184 Z" fill="#b0242c" stroke="none"/><path d="M110 154 Q140 155 172 158 M176 158 L175 188 M168 160 L166 190" fill="none" stroke="#a3222a" stroke-width="1.6"/></g>
</g>
<g id="body" stroke="#3b2a22" stroke-width="2.2" stroke-linejoin="round">
<path d="M94 30 L106 30 L107 60 L93 60 Z" fill="#f8d5bd" stroke="none"/><path d="M94 30 L93 60 M106 30 L107 60" fill="none"/>
<path d="M94 31 L106 31 L106 41 Q100 46 94 41 Z" fill="#ecb99b" stroke="none"/>
<path d="M76 62 Q86 56 93 58 Q100 68 107 58 Q114 56 124 62 L121 112 Q100 118 79 112 Z" fill="#d8333c"/>
<path d="M114 60 Q122 60 124 63 L121 111 Q117 113 113 113 Q117 86 114 60 Z" fill="#b0242c" stroke="none"/>
<path d="M88 57 Q93 70 100 64 Q107 70 112 57 Q106 61 100 60 Q94 61 88 57 Z" fill="#ffffff"/>



<path d="M79 114 Q100 120 121 114 Q123 132 125 152 Q100 158 75 152 Q77 132 79 114 Z" fill="#d8333c"/><path d="M114 116 Q121 116 121 115 Q123 132 125 151 Q120 153 116 154 Q117 134 114 116 Z" fill="#b0242c" stroke="none"/>
<path d="M79 109 Q100 115 121 109 L121 117 Q100 123 79 117 Z" fill="#2b2b2b"/>
<path d="M76 60 L71 54 L70 64 Z M76 60 L82 54 L82 64 Z" fill="#2b2b2b" stroke-width="1.4"/><path d="M124 60 L118 54 L118 64 Z M124 60 L130 54 L130 64 Z" fill="#2b2b2b" stroke-width="1.4"/>
</g>
<g id="arm_r">
<path d="M114 70 L128 70 L130 116 L118 114 Z" fill="#f8d5bd"/><path d="M115 72 L119 114 M127 72 L129 116" stroke="#3b2a22" stroke-width="2.2" fill="none"/>
<path d="M112 60 Q123 53 130 62 L130 80 Q120 86 112 78 Z" fill="#ffffff" stroke="#3b2a22" stroke-width="2.2" stroke-linejoin="round"/><path d="M122 60 Q128 61 130 63 L130 79 Q127 82 123 83 Z" fill="#e3e1dc"/>
<g data-forearm="1"><circle cx="124" cy="112" r="6" fill="#f8d5bd"/><path d="M118 110 L130 110 L129 150 L120 150 Z" fill="#f8d5bd"/><path d="M125 111 L130 111 L129 150 L126 150 Z" fill="#ecb99b"/><path d="M118 112 L120 150 M130 112 L129 150" stroke="#3b2a22" stroke-width="2.2" fill="none"/>
<path d="M119 146 Q116 158 120 166 Q125 172 130 166 Q133 158 130 146 Z" fill="#f8d5bd" stroke="#3b2a22" stroke-width="2.2" stroke-linejoin="round"/><path d="M120 151 Q115 155 118 160" fill="none" stroke="#3b2a22" stroke-width="1.8"/></g>
</g>
<g id="head" stroke="#3b2a22" stroke-width="2.2" stroke-linejoin="round">
<path d="M62 18 Q54 -16 72 -32 Q90 -44 112 -40 Q138 -34 140 -6 Q141 10 134 22 L128 30 L80 44 Q66 36 62 18 Z" fill="#6e3820"/>
<path d="M76 -4 Q76 -26 102 -26 Q128 -26 130 0 Q131 14 128 22 Q123 35 112 41 Q105 44 100 43 Q87 41 81 31 Q76 22 76 -4 Z" fill="#f8d5bd"/>
<path d="M126 5 Q131 14 127 23 Q122 35 112 40 Q121 29 123 18 Z" fill="#ecb99b" stroke="none"/>
<path d="M124 10 Q128 17 123 19" fill="none" stroke="#d49a7c" stroke-width="1.8"/>
<ellipse cx="91" cy="22" rx="6" ry="3" fill="#ff7f86" opacity=".35" stroke="none"/><ellipse cx="121" cy="21" rx="3.8" ry="2.4" fill="#ff7f86" opacity=".35" stroke="none"/>
<path d="M64 16 Q58 -28 96 -40 Q128 -46 138 -16 Q141 -4 136 8 Q133 -6 126 -12 Q120 -17 112 -18 Q104 -10 92 -9 Q84 -8 80 -2 Q77 6 78 18 Q70 20 64 16 Z" fill="url(#wHair)"/>
<path d="M66 2 Q58 26 61 46 Q62 60 70 70 Q76 76 82 70 Q84 64 79 58 Q74 46 77 30 Q79 14 82 2 Z" fill="#7a4026"/><path d="M70 20 Q67 40 71 58" fill="none" stroke="#552a17" stroke-width="1.6" stroke-linecap="round"/>
<path d="M84 -32 Q100 -40 118 -34" fill="none" stroke="#b5764d" stroke-width="3" stroke-linecap="round"/><path d="M111 -39 Q113 -28 112 -18" fill="none" stroke="#552a17" stroke-width="1.6"/>
<g id="brows" fill="none" stroke="#5a3420" stroke-width="2" stroke-linecap="round"><path d="M89 -5 Q95 -9.5 101 -6.5"/><path d="M110 -6.5 Q116 -9.5 121 -5.5"/></g>
<g id="eyes"><ellipse cx="95" cy="8" rx="6.6" ry="6" fill="#fff" stroke-width="1.3"/><circle cx="96.6" cy="8.8" r="4.4" fill="#5b3a1e" stroke="none"/><circle cx="96.8" cy="9" r="2.2" fill="#1d1410" stroke="none"/><circle cx="98.4" cy="6.6" r="1.4" fill="#fff" stroke="none"/><path d="M88 6 Q95 -0.5 102.5 4.5" fill="none" stroke="#2a1c16" stroke-width="2.7" stroke-linecap="round"/><path d="M88.4 5.6 L85.4 3.6 M89.4 4 L87 1.4" fill="none" stroke="#2a1c16" stroke-width="1.6" stroke-linecap="round"/>
<ellipse cx="116.6" cy="8" rx="5" ry="5.7" fill="#fff" stroke-width="1.3"/><circle cx="118" cy="8.8" r="3.9" fill="#5b3a1e" stroke="none"/><circle cx="118.2" cy="9" r="2" fill="#1d1410" stroke="none"/><circle cx="119.6" cy="6.8" r="1.2" fill="#fff" stroke="none"/><path d="M111 5 Q116.5 0.2 122.4 4.6" fill="none" stroke="#2a1c16" stroke-width="2.5" stroke-linecap="round"/><path d="M122.2 4.6 L124.8 2.8" fill="none" stroke="#2a1c16" stroke-width="1.6" stroke-linecap="round"/></g>
<g id="mouth_closed"><path d="M105 28 Q111 31.5 117 27.5" fill="none" stroke="#c2414b" stroke-width="2.6" stroke-linecap="round"/><path d="M107.5 30.6 Q111 33 114.5 30.4" fill="none" stroke="#e8808a" stroke-width="1.6" stroke-linecap="round"/></g>
<g id="mouth_open"><path d="M104 26.5 Q111 25 118 26.5 Q116 35.5 111 35.5 Q106 35.5 104 26.5 Z" fill="#7a2a2a" stroke="#c2414b" stroke-width="1.6"/><path d="M105.6 27 Q111 26.2 116.6 27 L116.1 28.8 Q111 28.2 106.1 28.8 Z" fill="#fff" stroke="none"/><path d="M107 32.5 Q111 30.5 115 32.5 Q113 35.3 111 35.3 Q108.5 35.3 107 32.5 Z" fill="#e2747a" stroke="none"/></g>
</g>
</svg>'''


# Story-cartoon quadruped dragon (data-skel="q"): thick tapered legs, wings in the body group
TOON_DRAGON_SVG = '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 -40 200 340" data-skel="q">
<g id="leg_l" stroke="#25402a" stroke-width="2.2" stroke-linejoin="round">
<path d="M46 212 Q60 200 76 212 Q78 236 70 254 L69 287 L56 287 L55 254 Q44 234 46 212 Z" fill="#3d8f45"/>
<path d="M51 284 Q61 279 72 284 Q75 291 73 295 L51 295 Q48 290 51 284 Z" fill="#33793a"/>
</g>
<g id="leg_r" stroke="#25402a" stroke-width="2.2" stroke-linejoin="round">
<path d="M58 210 Q76 196 96 212 Q98 238 88 256 L88 288 L72 288 L71 256 Q56 236 58 210 Z" fill="#4caf50"/>
<path d="M84 206 Q95 210 96 214 Q97 238 88 256 L87 287 L81 287 L81 256 Q90 236 84 206 Z" fill="#3d8f45" stroke="none"/>
<path d="M68 285 Q80 279 93 285 Q96 291 94 295 L67 295 Q64 290 68 285 Z" fill="#4caf50"/>
<path d="M76 295 L77 290 M83 295 L84 290 M90 295 L90 290" fill="none" stroke="#25402a" stroke-width="1.6"/>
</g>
<g id="body" stroke="#25402a" stroke-width="2.2" stroke-linejoin="round">
<path d="M50 206 Q20 214 8 196 Q0 182 6 166 L13 170 Q10 188 24 196 Q38 204 54 222 Z" fill="#4caf50"/>
<path d="M6 168 L-8 154 L15 160 Z" fill="#f2c94c"/>
<path d="M94 198 Q84 162 100 140 Q104 158 114 162 Q112 176 120 184 Q108 190 102 198 Z" fill="#8cc97a"/>
<path d="M38 222 Q36 196 62 190 Q100 182 138 192 Q156 200 154 222 Q152 246 126 250 L60 250 Q38 248 38 222 Z" fill="#4caf50"/>
<path d="M128 194 Q152 202 153 222 Q151 244 126 250 Q142 230 128 194 Z" fill="#3d8f45" stroke="none"/>
<path d="M60 236 Q100 254 140 234 Q138 248 124 251 L64 251 Q56 248 60 236 Z" fill="#f3e3b0"/>
<path d="M78 241 L76 251 M96 243 L95 251 M114 242 L114 251 M130 238 L131 249" fill="none" stroke="#c9b27a" stroke-width="1.6"/>
<path d="M56 194 L61 180 L68 192 Z M76 189 L82 173 L90 187 Z M98 186 L105 170 L112 186 Z" fill="#f2c94c"/>
<path d="M84 196 Q72 150 98 122 Q102 144 117 148 Q114 164 127 170 Q111 180 104 196 Z" fill="#a8dd8a"/>
<path d="M88 194 L98 124 M96 190 L117 149 M102 194 L126 171" fill="none" stroke="#25402a" stroke-width="1.6"/>
</g>
<g id="arm_l" stroke="#25402a" stroke-width="2.2" stroke-linejoin="round">
<path d="M116 212 Q128 202 140 212 Q141 236 134 254 L133 287 L120 287 L120 254 Q114 234 116 212 Z" fill="#3d8f45"/>
<path d="M116 284 Q126 279 137 284 Q140 291 138 295 L116 295 Q113 290 116 284 Z" fill="#33793a"/>
</g>
<g id="arm_r" stroke="#25402a" stroke-width="2.2" stroke-linejoin="round">
<path d="M130 210 Q144 198 158 210 Q159 236 151 254 L151 288 L136 288 L136 254 Q128 234 130 210 Z" fill="#4caf50"/>
<path d="M148 204 Q157 208 158 212 Q158 236 151 254 L150 287 L145 287 L145 254 Q152 234 148 204 Z" fill="#3d8f45" stroke="none"/>
<path d="M133 285 Q144 279 156 285 Q159 291 157 295 L132 295 Q129 290 133 285 Z" fill="#4caf50"/>
<path d="M140 295 L141 290 M147 295 L148 290 M153 295 L153 290" fill="none" stroke="#25402a" stroke-width="1.6"/>
</g>
<g id="head" stroke="#25402a" stroke-width="2.2" stroke-linejoin="round">
<path d="M120 208 Q116 182 134 168 L160 182 Q148 196 144 214 Z" fill="#4caf50"/>
<path d="M134 186 Q140 198 140 212 L146 212 Q148 196 156 186 Z" fill="#f3e3b0" stroke="none"/>
<path d="M132 124 Q124 106 116 98 Q136 102 144 120 Z" fill="#f2c94c"/>
<path d="M150 120 Q150 100 145 90 Q162 100 161 121 Z" fill="#f2c94c"/>
<path d="M126 150 L106 142 L118 162 Z" fill="#a8dd8a"/>
<path d="M118 152 Q118 120 150 118 Q180 118 186 140 Q200 146 200 160 Q200 178 182 183 Q166 190 146 188 Q120 186 118 152 Z" fill="#4caf50"/>
<path d="M166 150 Q195 147 199 161 Q198 177 182 181 Q170 179 165 168 Z" fill="#7cc47f" stroke="none"/>
<path d="M138 180 Q164 192 190 178 Q182 190 162 192 Q144 190 138 180 Z" fill="#f3e3b0"/>
<ellipse cx="193" cy="155" rx="1.8" ry="2.6" fill="#25402a" stroke="none"/><ellipse cx="186" cy="153" rx="1.6" ry="2.4" fill="#25402a" stroke="none"/>
<ellipse cx="140" cy="170" rx="6" ry="3.4" fill="#ff8a8a" opacity=".35" stroke="none"/>
<g id="brows" fill="none" stroke="#25402a" stroke-width="2.6" stroke-linecap="round"><path d="M139 135 Q147 130 155 134"/><path d="M162 133 Q168 129 175 133"/></g>
<g id="eyes"><ellipse cx="148" cy="152" rx="9" ry="10.5" fill="#fff" stroke-width="1.6"/><circle cx="151" cy="153.5" r="6.4" fill="#f2b630" stroke="none"/><ellipse cx="151.5" cy="153.8" rx="2" ry="4.6" fill="#1d1d1d" stroke="none"/><circle cx="153.5" cy="150" r="1.8" fill="#fff" stroke="none"/><path d="M138.5 147 Q147 139 157.5 145" fill="none" stroke="#25402a" stroke-width="2.4" stroke-linecap="round"/>
<ellipse cx="168" cy="151" rx="6.6" ry="9" fill="#fff" stroke-width="1.6"/><circle cx="170" cy="152.5" r="4.8" fill="#f2b630" stroke="none"/><ellipse cx="170.3" cy="152.8" rx="1.6" ry="3.8" fill="#1d1d1d" stroke="none"/><circle cx="172" cy="149.6" r="1.4" fill="#fff" stroke="none"/><path d="M161.5 145 Q168 139 175 145" fill="none" stroke="#25402a" stroke-width="2.2" stroke-linecap="round"/></g>
<g id="mouth_closed"><path d="M162 172 Q176 179 190 170" fill="none" stroke="#25402a" stroke-width="2.4" stroke-linecap="round"/><path d="M172 175.6 L174 180 L176 175.4" fill="#fff" stroke="#25402a" stroke-width="1.2"/></g>
<g id="mouth_open"><path d="M160 170 Q178 168 193 165 Q189 186 172 186 Q162 184 160 170 Z" fill="#6e2a24"/><path d="M164 181 Q172 176 182 180 Q178 186 172 186 Q166 185 164 181 Z" fill="#e2747a" stroke="none"/><path d="M168 169.5 L170 174 L172 169.2 M180 168 L182 172.4 L184 167.6" fill="#fff" stroke="#25402a" stroke-width="1"/></g>
</g>
</svg>'''


# Natural-pose T-rex on the quadruped skeleton: hind legs = leg_l/leg_r, tiny arms = arm_l/arm_r, tail stretched back
TOON_TREX_SVG = '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 -40 200 340" data-skel="q">
<g id="leg_l" stroke="#4a2a14" stroke-width="2.2" stroke-linejoin="round">
<path d="M42 198 Q60 184 80 198 Q84 224 72 246 L67 286 L52 286 L53 246 Q38 224 42 198 Z" fill="#c4682c"/>
<path d="M46 283 Q58 278 72 283 Q80 287 81 295 L45 295 Q43 289 46 283 Z" fill="#b25d26"/>
<path d="M81 295 L85 293 M74 295 L77 292" fill="none" stroke="#fff3e0" stroke-width="2"/>
</g>
<g id="leg_r" stroke="#4a2a14" stroke-width="2.2" stroke-linejoin="round">
<path d="M54 200 Q76 184 98 202 Q101 228 88 250 L85 288 L70 288 L70 250 Q52 228 54 200 Z" fill="#e07b35"/>
<path d="M84 196 Q97 200 98 204 Q100 226 88 250 L86 286 L80 286 L80 250 Q92 226 84 196 Z" fill="#c4682c" stroke="none"/>
<path d="M64 285 Q78 279 93 285 Q101 289 102 295 L63 295 Q61 290 64 285 Z" fill="#e07b35"/>
<path d="M102 295 L106 293 M95 295 L98 292 M88 295 L90 292" fill="none" stroke="#fff3e0" stroke-width="2"/>
</g>
<g id="body" stroke="#4a2a14" stroke-width="2.2" stroke-linejoin="round">
<path d="M50 196 Q10 192 -30 204 Q-46 210 -40 215 Q-8 222 42 236 Z" fill="#e07b35"/>
<path d="M-24 206 L-16 214 L-12 203 Z M-2 202 L6 212 L10 199 Z M20 199 L28 211 L32 197 Z" fill="#a8521f" stroke="none"/>
<path d="M34 214 Q32 184 70 178 Q112 170 134 186 Q146 198 142 218 Q136 240 106 244 L66 244 Q36 240 34 214 Z" fill="#e07b35"/>
<path d="M120 182 Q144 194 142 218 Q137 238 108 244 Q130 224 120 182 Z" fill="#c4682c" stroke="none"/>
<path d="M68 238 Q104 246 134 222 Q138 236 122 242 Q102 248 68 244 Z" fill="#f6dcae"/>
<path d="M84 241 L83 246 M100 240 L100 246 M116 236 L117 243" fill="none" stroke="#d9b884" stroke-width="1.6"/>
<path d="M62 181 L68 195 L76 179 Z M86 176 L92 191 L100 174 Z M108 175 L113 189 L120 178 Z M46 188 L54 199 L57 184 Z" fill="#a8521f" stroke="none"/>
</g>
<g id="arm_l" stroke="#4a2a14" stroke-width="2.2" stroke-linejoin="round">
<path d="M121 212 Q127 207 132 213 L135 228 Q132 234 127 231 Z" fill="#c4682c"/>
<path d="M128 231 L127 236 M132 231 L132 236" fill="none" stroke="#4a2a14" stroke-width="1.6" stroke-linecap="round"/>
</g>
<g id="arm_r" stroke="#4a2a14" stroke-width="2.2" stroke-linejoin="round">
<path d="M135 211 Q142 205 148 212 L151 229 Q148 236 142 232 Z" fill="#e07b35"/>
<path d="M144 232 L144 238 M149 231 L150 237" fill="none" stroke="#4a2a14" stroke-width="1.6" stroke-linecap="round"/>
</g>
<g id="head" stroke="#4a2a14" stroke-width="2.2" stroke-linejoin="round">
<path d="M116 200 Q114 178 132 166 L158 180 Q146 192 140 208 Z" fill="#e07b35"/>
<path d="M134 184 Q140 196 140 206 L146 202 Q148 192 156 184 Z" fill="#f6dcae" stroke="none"/>
<path d="M116 150 Q114 120 148 116 Q186 114 200 134 Q207 148 203 162 Q197 176 178 178 L150 180 Q122 178 116 150 Z" fill="#e07b35"/>
<path d="M126 128 L134 140 L138 124 Z M114 146 L124 152 L120 138 Z" fill="#a8521f" stroke="none"/>
<path d="M132 176 Q160 186 198 168 Q198 184 178 190 Q152 194 136 186 Z" fill="#f6dcae"/>
<ellipse cx="197" cy="140" rx="2" ry="2.8" fill="#4a2a14" stroke="none"/>
<ellipse cx="138" cy="166" rx="6" ry="3.4" fill="#ff8a6a" opacity=".35" stroke="none"/>
<g id="brows" fill="none" stroke="#4a2a14" stroke-width="3.2" stroke-linecap="round"><path d="M144 136 Q153 129 162 134"/><path d="M168 132 Q175 128 182 133"/></g>
<g id="eyes"><ellipse cx="154" cy="150" rx="8" ry="9" fill="#fff" stroke-width="1.6"/><circle cx="156.6" cy="151.2" r="5.6" fill="#f2b630" stroke="none"/><circle cx="157" cy="151.6" r="2.8" fill="#1d1d1d" stroke="none"/><circle cx="158.8" cy="148.4" r="1.6" fill="#fff" stroke="none"/><path d="M145.5 146 Q153.5 138.6 162.5 144" fill="none" stroke="#4a2a14" stroke-width="2.4" stroke-linecap="round"/>
<ellipse cx="173" cy="148.6" rx="5.8" ry="7.8" fill="#fff" stroke-width="1.6"/><circle cx="174.8" cy="149.8" r="4.3" fill="#f2b630" stroke="none"/><circle cx="175.1" cy="150.2" r="2.2" fill="#1d1d1d" stroke="none"/><circle cx="176.6" cy="147.6" r="1.2" fill="#fff" stroke="none"/><path d="M167 143.6 Q173 138.4 179.4 143.6" fill="none" stroke="#4a2a14" stroke-width="2.2" stroke-linecap="round"/></g>
<g id="mouth_closed"><path d="M150 172 Q172 178 199 166" fill="none" stroke="#4a2a14" stroke-width="2.4" stroke-linecap="round"/><path d="M160 174.4 L162 178.6 L164.4 174.8 M172 174.6 L174.2 178.8 L176.4 174 M184 172 L186 176 L188 171.4" fill="#fff" stroke="#4a2a14" stroke-width="1.2"/></g>
<g id="mouth_open"><path d="M148 170 Q174 172 199 164 Q196 186 176 188 Q156 188 148 170 Z" fill="#6e2a24"/><path d="M156 183 Q168 177 182 182 Q176 189 168 189 Q160 188 156 183 Z" fill="#e2747a" stroke="none"/><path d="M158 171.2 L160 176 L162.2 171.6 M170 171.8 L172.2 176.6 L174.4 171.4 M182 169.6 L184 174.2 L186 168.8 M192 166.4 L193.6 170.4 L195.4 165.6" fill="#fff" stroke="#4a2a14" stroke-width="1"/></g>
</g>
</svg>'''


# Same woman with a low ponytail (tail in hair_back, hair tie at the back of the head)
TOON_WOMAN_PONY_SVG = '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 -40 200 340" data-skel="h">
<defs><linearGradient id="wHair" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#8b4a2b"/><stop offset="1" stop-color="#6e3820"/></linearGradient></defs>
<g id="hair_back" stroke="#3b2a22" stroke-width="2.2" stroke-linejoin="round"><path d="M68 4 Q50 10 47 34 Q45 58 55 82 Q60 92 66 93 Q68 82 64 68 Q60 48 66 30 Q70 18 76 12 Z" fill="#6e3820"/><path d="M58 30 Q54 54 62 84" fill="none" stroke="#552a17" stroke-width="1.8" stroke-linecap="round"/></g>
<g id="leg_l">
<g data-shin="1"><path d="M86 220 L98 220 L96 286 L88 286 Z" fill="#efc4a8"/><path d="M86 222 L88 286 M98 222 L96 286" stroke="#3b2a22" stroke-width="2.2" fill="none"/>
<path d="M86 282 L97 282 Q99 288 108 290 Q112 292 111 296 L85 296 Q83 290 86 282 Z" fill="#b8282f" stroke="#3b2a22" stroke-width="2.2" stroke-linejoin="round"/></g>
<path d="M85 150 L100 150 L99 232 Q92 236 87 232 Z" fill="#efc4a8"/><path d="M85 152 L87 232 M100 152 L99 232" stroke="#3b2a22" stroke-width="2.2" fill="none"/>
</g>
<g id="leg_r">
<g data-shin="1"><path d="M102 220 L114 220 L112 286 L104 286 Z" fill="#f8d5bd"/><path d="M108 222 L114 222 L112 286 L108 286 Z" fill="#efc4a8"/><path d="M102 222 L104 286 M114 222 L112 286" stroke="#3b2a22" stroke-width="2.2" fill="none"/>
<path d="M102 282 L113 282 Q115 288 124 290 Q128 292 127 296 L101 296 Q99 290 102 282 Z" fill="#d6333b" stroke="#3b2a22" stroke-width="2.2" stroke-linejoin="round"/></g>
<path d="M100 150 L116 150 L115 232 Q108 236 102 232 Z" fill="#f8d5bd"/><path d="M100 152 L102 232 M116 152 L115 232" stroke="#3b2a22" stroke-width="2.2" fill="none"/>
</g>
<g id="arm_l">
<path d="M72 70 L86 70 L82 116 L70 114 Z" fill="#efc4a8"/><path d="M73 72 L71 114 M85 72 L81 116" stroke="#3b2a22" stroke-width="2.2" fill="none"/>
<path d="M70 62 Q77 53 88 60 L88 78 Q80 86 70 80 Z" fill="#ecebe7" stroke="#3b2a22" stroke-width="2.2" stroke-linejoin="round"/>
<g data-forearm="1"><circle cx="76" cy="112" r="6" fill="#efc4a8"/><path d="M70 110 L82 110 L80 150 L72 150 Z" fill="#efc4a8"/><path d="M70 112 L72 150 M82 112 L80 150" stroke="#3b2a22" stroke-width="2.2" fill="none"/>
<path d="M71 146 Q68 157 71 165 Q75 171 80 166 Q83 158 81 146 Z" fill="#efc4a8" stroke="#3b2a22" stroke-width="2.2" stroke-linejoin="round"/><path d="M81 151 Q85 155 82 160" fill="none" stroke="#3b2a22" stroke-width="1.8"/></g>
</g>
<g id="skirt" stroke="#3b2a22" stroke-width="2.2" stroke-linejoin="round">
<g data-pose="stand"><path d="M75 144 Q100 150 125 144 Q133 178 139 212 Q100 222 61 212 Q67 178 75 144 Z" fill="#d8333c"/><path d="M113 147 Q125 178 139 212 Q130 216 121 217 Q119 178 113 147 Z" fill="#b0242c" stroke="none"/><path d="M88 150 L80 214 M100 151 L100 218 M112 150 L119 215" fill="none" stroke="#a3222a" stroke-width="1.6"/></g>
<g data-pose="walk"><path d="M75 144 Q100 150 125 144 Q131 176 136 208 Q120 215 102 213 Q80 219 57 211 Q65 178 75 144 Z" fill="#d8333c"/><path d="M113 147 Q124 176 136 208 Q128 212 120 213 Q118 176 113 147 Z" fill="#b0242c" stroke="none"/><path d="M88 150 L76 213 M100 151 L98 214 M112 150 L117 212" fill="none" stroke="#a3222a" stroke-width="1.6"/></g>
<g data-pose="sit"><path d="M73 146 Q100 152 127 146 Q152 146 176 150 Q188 153 187 164 L186 190 Q174 195 163 190 L163 179 Q120 183 74 184 Q68 166 73 146 Z" fill="#d8333c"/><path d="M74 172 Q120 172 186 176 L186 190 Q174 195 163 190 L163 179 Q120 183 74 184 Z" fill="#b0242c" stroke="none"/><path d="M110 154 Q140 155 172 158 M176 158 L175 188 M168 160 L166 190" fill="none" stroke="#a3222a" stroke-width="1.6"/></g>
</g>
<g id="body" stroke="#3b2a22" stroke-width="2.2" stroke-linejoin="round">
<path d="M94 30 L106 30 L107 60 L93 60 Z" fill="#f8d5bd" stroke="none"/><path d="M94 30 L93 60 M106 30 L107 60" fill="none"/>
<path d="M94 31 L106 31 L106 41 Q100 46 94 41 Z" fill="#ecb99b" stroke="none"/>
<path d="M76 62 Q86 56 93 58 Q100 68 107 58 Q114 56 124 62 L121 112 Q100 118 79 112 Z" fill="#d8333c"/>
<path d="M114 60 Q122 60 124 63 L121 111 Q117 113 113 113 Q117 86 114 60 Z" fill="#b0242c" stroke="none"/>
<path d="M88 57 Q93 70 100 64 Q107 70 112 57 Q106 61 100 60 Q94 61 88 57 Z" fill="#ffffff"/>



<path d="M79 114 Q100 120 121 114 Q123 132 125 152 Q100 158 75 152 Q77 132 79 114 Z" fill="#d8333c"/><path d="M114 116 Q121 116 121 115 Q123 132 125 151 Q120 153 116 154 Q117 134 114 116 Z" fill="#b0242c" stroke="none"/>
<path d="M79 109 Q100 115 121 109 L121 117 Q100 123 79 117 Z" fill="#2b2b2b"/>
<path d="M76 60 L71 54 L70 64 Z M76 60 L82 54 L82 64 Z" fill="#2b2b2b" stroke-width="1.4"/><path d="M124 60 L118 54 L118 64 Z M124 60 L130 54 L130 64 Z" fill="#2b2b2b" stroke-width="1.4"/>
</g>
<g id="arm_r">
<path d="M114 70 L128 70 L130 116 L118 114 Z" fill="#f8d5bd"/><path d="M115 72 L119 114 M127 72 L129 116" stroke="#3b2a22" stroke-width="2.2" fill="none"/>
<path d="M112 60 Q123 53 130 62 L130 80 Q120 86 112 78 Z" fill="#ffffff" stroke="#3b2a22" stroke-width="2.2" stroke-linejoin="round"/><path d="M122 60 Q128 61 130 63 L130 79 Q127 82 123 83 Z" fill="#e3e1dc"/>
<g data-forearm="1"><circle cx="124" cy="112" r="6" fill="#f8d5bd"/><path d="M118 110 L130 110 L129 150 L120 150 Z" fill="#f8d5bd"/><path d="M125 111 L130 111 L129 150 L126 150 Z" fill="#ecb99b"/><path d="M118 112 L120 150 M130 112 L129 150" stroke="#3b2a22" stroke-width="2.2" fill="none"/>
<path d="M119 146 Q116 158 120 166 Q125 172 130 166 Q133 158 130 146 Z" fill="#f8d5bd" stroke="#3b2a22" stroke-width="2.2" stroke-linejoin="round"/><path d="M120 151 Q115 155 118 160" fill="none" stroke="#3b2a22" stroke-width="1.8"/></g>
</g>
<g id="head" stroke="#3b2a22" stroke-width="2.2" stroke-linejoin="round">
<path d="M62 18 Q56 -16 74 -32 Q92 -44 114 -40 Q138 -34 140 -6 Q141 10 134 22 L128 30 L80 40 Q66 34 62 18 Z" fill="#6e3820"/>
<path d="M76 -4 Q76 -26 102 -26 Q128 -26 130 0 Q131 14 128 22 Q123 35 112 41 Q105 44 100 43 Q87 41 81 31 Q76 22 76 -4 Z" fill="#f8d5bd"/>
<path d="M126 5 Q131 14 127 23 Q122 35 112 40 Q121 29 123 18 Z" fill="#ecb99b" stroke="none"/>
<path d="M124 10 Q128 17 123 19" fill="none" stroke="#d49a7c" stroke-width="1.8"/>
<ellipse cx="91" cy="22" rx="6" ry="3" fill="#ff7f86" opacity=".35" stroke="none"/><ellipse cx="121" cy="21" rx="3.8" ry="2.4" fill="#ff7f86" opacity=".35" stroke="none"/>
<path d="M63 14 Q58 -28 96 -40 Q128 -46 138 -16 Q140 -2 134 6 Q126 -15 104 -19 Q86 -19 80 -5 Q76 6 76 16 Q68 20 63 14 Z" fill="url(#wHair)"/>
<circle cx="66" cy="6" r="4.6" fill="#c0392b"/><path d="M78 -2 Q76 10 77 20" fill="none" stroke="#552a17" stroke-width="1.4"/>
<path d="M80 -30 Q100 -40 120 -34" fill="none" stroke="#b5764d" stroke-width="3" stroke-linecap="round"/><path d="M72 -20 Q86 -30 104 -32" fill="none" stroke="#552a17" stroke-width="1.4"/>
<g id="brows" fill="none" stroke="#5a3420" stroke-width="2" stroke-linecap="round"><path d="M89 -5 Q95 -9.5 101 -6.5"/><path d="M110 -6.5 Q116 -9.5 121 -5.5"/></g>
<g id="eyes"><ellipse cx="95" cy="8" rx="6.6" ry="6" fill="#fff" stroke-width="1.3"/><circle cx="96.6" cy="8.8" r="4.4" fill="#5b3a1e" stroke="none"/><circle cx="96.8" cy="9" r="2.2" fill="#1d1410" stroke="none"/><circle cx="98.4" cy="6.6" r="1.4" fill="#fff" stroke="none"/><path d="M88 6 Q95 -0.5 102.5 4.5" fill="none" stroke="#2a1c16" stroke-width="2.7" stroke-linecap="round"/><path d="M88.4 5.6 L85.4 3.6 M89.4 4 L87 1.4" fill="none" stroke="#2a1c16" stroke-width="1.6" stroke-linecap="round"/>
<ellipse cx="116.6" cy="8" rx="5" ry="5.7" fill="#fff" stroke-width="1.3"/><circle cx="118" cy="8.8" r="3.9" fill="#5b3a1e" stroke="none"/><circle cx="118.2" cy="9" r="2" fill="#1d1410" stroke="none"/><circle cx="119.6" cy="6.8" r="1.2" fill="#fff" stroke="none"/><path d="M111 5 Q116.5 0.2 122.4 4.6" fill="none" stroke="#2a1c16" stroke-width="2.5" stroke-linecap="round"/><path d="M122.2 4.6 L124.8 2.8" fill="none" stroke="#2a1c16" stroke-width="1.6" stroke-linecap="round"/></g>
<g id="mouth_closed"><path d="M105 28 Q111 31.5 117 27.5" fill="none" stroke="#c2414b" stroke-width="2.6" stroke-linecap="round"/><path d="M107.5 30.6 Q111 33 114.5 30.4" fill="none" stroke="#e8808a" stroke-width="1.6" stroke-linecap="round"/></g>
<g id="mouth_open"><path d="M104 26.5 Q111 25 118 26.5 Q116 35.5 111 35.5 Q106 35.5 104 26.5 Z" fill="#7a2a2a" stroke="#c2414b" stroke-width="1.6"/><path d="M105.6 27 Q111 26.2 116.6 27 L116.1 28.8 Q111 28.2 106.1 28.8 Z" fill="#fff" stroke="none"/><path d="M107 32.5 Q111 30.5 115 32.5 Q113 35.3 111 35.3 Q108.5 35.3 107 32.5 Z" fill="#e2747a" stroke="none"/></g>
</g>
</svg>'''


# Same woman with a chin-length bob and straight bangs (no hair_back needed)
TOON_WOMAN_BOB_SVG = '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 -40 200 340" data-skel="h">
<defs><linearGradient id="wHair" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#8b4a2b"/><stop offset="1" stop-color="#6e3820"/></linearGradient></defs>
<g id="hair_back"></g>
<g id="leg_l">
<g data-shin="1"><path d="M86 220 L98 220 L96 286 L88 286 Z" fill="#efc4a8"/><path d="M86 222 L88 286 M98 222 L96 286" stroke="#3b2a22" stroke-width="2.2" fill="none"/>
<path d="M86 282 L97 282 Q99 288 108 290 Q112 292 111 296 L85 296 Q83 290 86 282 Z" fill="#b8282f" stroke="#3b2a22" stroke-width="2.2" stroke-linejoin="round"/></g>
<path d="M85 150 L100 150 L99 232 Q92 236 87 232 Z" fill="#efc4a8"/><path d="M85 152 L87 232 M100 152 L99 232" stroke="#3b2a22" stroke-width="2.2" fill="none"/>
</g>
<g id="leg_r">
<g data-shin="1"><path d="M102 220 L114 220 L112 286 L104 286 Z" fill="#f8d5bd"/><path d="M108 222 L114 222 L112 286 L108 286 Z" fill="#efc4a8"/><path d="M102 222 L104 286 M114 222 L112 286" stroke="#3b2a22" stroke-width="2.2" fill="none"/>
<path d="M102 282 L113 282 Q115 288 124 290 Q128 292 127 296 L101 296 Q99 290 102 282 Z" fill="#d6333b" stroke="#3b2a22" stroke-width="2.2" stroke-linejoin="round"/></g>
<path d="M100 150 L116 150 L115 232 Q108 236 102 232 Z" fill="#f8d5bd"/><path d="M100 152 L102 232 M116 152 L115 232" stroke="#3b2a22" stroke-width="2.2" fill="none"/>
</g>
<g id="arm_l">
<path d="M72 70 L86 70 L82 116 L70 114 Z" fill="#efc4a8"/><path d="M73 72 L71 114 M85 72 L81 116" stroke="#3b2a22" stroke-width="2.2" fill="none"/>
<path d="M70 62 Q77 53 88 60 L88 78 Q80 86 70 80 Z" fill="#ecebe7" stroke="#3b2a22" stroke-width="2.2" stroke-linejoin="round"/>
<g data-forearm="1"><circle cx="76" cy="112" r="6" fill="#efc4a8"/><path d="M70 110 L82 110 L80 150 L72 150 Z" fill="#efc4a8"/><path d="M70 112 L72 150 M82 112 L80 150" stroke="#3b2a22" stroke-width="2.2" fill="none"/>
<path d="M71 146 Q68 157 71 165 Q75 171 80 166 Q83 158 81 146 Z" fill="#efc4a8" stroke="#3b2a22" stroke-width="2.2" stroke-linejoin="round"/><path d="M81 151 Q85 155 82 160" fill="none" stroke="#3b2a22" stroke-width="1.8"/></g>
</g>
<g id="skirt" stroke="#3b2a22" stroke-width="2.2" stroke-linejoin="round">
<g data-pose="stand"><path d="M75 144 Q100 150 125 144 Q133 178 139 212 Q100 222 61 212 Q67 178 75 144 Z" fill="#d8333c"/><path d="M113 147 Q125 178 139 212 Q130 216 121 217 Q119 178 113 147 Z" fill="#b0242c" stroke="none"/><path d="M88 150 L80 214 M100 151 L100 218 M112 150 L119 215" fill="none" stroke="#a3222a" stroke-width="1.6"/></g>
<g data-pose="walk"><path d="M75 144 Q100 150 125 144 Q131 176 136 208 Q120 215 102 213 Q80 219 57 211 Q65 178 75 144 Z" fill="#d8333c"/><path d="M113 147 Q124 176 136 208 Q128 212 120 213 Q118 176 113 147 Z" fill="#b0242c" stroke="none"/><path d="M88 150 L76 213 M100 151 L98 214 M112 150 L117 212" fill="none" stroke="#a3222a" stroke-width="1.6"/></g>
<g data-pose="sit"><path d="M73 146 Q100 152 127 146 Q152 146 176 150 Q188 153 187 164 L186 190 Q174 195 163 190 L163 179 Q120 183 74 184 Q68 166 73 146 Z" fill="#d8333c"/><path d="M74 172 Q120 172 186 176 L186 190 Q174 195 163 190 L163 179 Q120 183 74 184 Z" fill="#b0242c" stroke="none"/><path d="M110 154 Q140 155 172 158 M176 158 L175 188 M168 160 L166 190" fill="none" stroke="#a3222a" stroke-width="1.6"/></g>
</g>
<g id="body" stroke="#3b2a22" stroke-width="2.2" stroke-linejoin="round">
<path d="M94 30 L106 30 L107 60 L93 60 Z" fill="#f8d5bd" stroke="none"/><path d="M94 30 L93 60 M106 30 L107 60" fill="none"/>
<path d="M94 31 L106 31 L106 41 Q100 46 94 41 Z" fill="#ecb99b" stroke="none"/>
<path d="M76 62 Q86 56 93 58 Q100 68 107 58 Q114 56 124 62 L121 112 Q100 118 79 112 Z" fill="#d8333c"/>
<path d="M114 60 Q122 60 124 63 L121 111 Q117 113 113 113 Q117 86 114 60 Z" fill="#b0242c" stroke="none"/>
<path d="M88 57 Q93 70 100 64 Q107 70 112 57 Q106 61 100 60 Q94 61 88 57 Z" fill="#ffffff"/>



<path d="M79 114 Q100 120 121 114 Q123 132 125 152 Q100 158 75 152 Q77 132 79 114 Z" fill="#d8333c"/><path d="M114 116 Q121 116 121 115 Q123 132 125 151 Q120 153 116 154 Q117 134 114 116 Z" fill="#b0242c" stroke="none"/>
<path d="M79 109 Q100 115 121 109 L121 117 Q100 123 79 117 Z" fill="#2b2b2b"/>
<path d="M76 60 L71 54 L70 64 Z M76 60 L82 54 L82 64 Z" fill="#2b2b2b" stroke-width="1.4"/><path d="M124 60 L118 54 L118 64 Z M124 60 L130 54 L130 64 Z" fill="#2b2b2b" stroke-width="1.4"/>
</g>
<g id="arm_r">
<path d="M114 70 L128 70 L130 116 L118 114 Z" fill="#f8d5bd"/><path d="M115 72 L119 114 M127 72 L129 116" stroke="#3b2a22" stroke-width="2.2" fill="none"/>
<path d="M112 60 Q123 53 130 62 L130 80 Q120 86 112 78 Z" fill="#ffffff" stroke="#3b2a22" stroke-width="2.2" stroke-linejoin="round"/><path d="M122 60 Q128 61 130 63 L130 79 Q127 82 123 83 Z" fill="#e3e1dc"/>
<g data-forearm="1"><circle cx="124" cy="112" r="6" fill="#f8d5bd"/><path d="M118 110 L130 110 L129 150 L120 150 Z" fill="#f8d5bd"/><path d="M125 111 L130 111 L129 150 L126 150 Z" fill="#ecb99b"/><path d="M118 112 L120 150 M130 112 L129 150" stroke="#3b2a22" stroke-width="2.2" fill="none"/>
<path d="M119 146 Q116 158 120 166 Q125 172 130 166 Q133 158 130 146 Z" fill="#f8d5bd" stroke="#3b2a22" stroke-width="2.2" stroke-linejoin="round"/><path d="M120 151 Q115 155 118 160" fill="none" stroke="#3b2a22" stroke-width="1.8"/></g>
</g>
<g id="head" stroke="#3b2a22" stroke-width="2.2" stroke-linejoin="round">
<path d="M60 20 Q52 -20 76 -36 Q100 -46 126 -38 Q142 -28 142 0 Q144 20 136 36 Q130 44 122 42 L80 46 Q64 44 60 20 Z" fill="#6e3820"/>
<path d="M76 -4 Q76 -26 102 -26 Q128 -26 130 0 Q131 14 128 22 Q123 35 112 41 Q105 44 100 43 Q87 41 81 31 Q76 22 76 -4 Z" fill="#f8d5bd"/>
<path d="M126 5 Q131 14 127 23 Q122 35 112 40 Q121 29 123 18 Z" fill="#ecb99b" stroke="none"/>
<path d="M124 10 Q128 17 123 19" fill="none" stroke="#d49a7c" stroke-width="1.8"/>
<ellipse cx="91" cy="22" rx="6" ry="3" fill="#ff7f86" opacity=".35" stroke="none"/><ellipse cx="121" cy="21" rx="3.8" ry="2.4" fill="#ff7f86" opacity=".35" stroke="none"/>
<path d="M62 22 Q56 -28 96 -40 Q130 -46 140 -14 Q142 0 138 10 L136 -8 Q120 -6 100 -7 Q86 -7 80 -6 Q78 10 80 30 Q82 40 78 46 Q66 44 62 22 Z" fill="url(#wHair)"/>
<path d="M86 -36 Q84 -20 86 -8 M100 -40 Q100 -22 102 -8 M116 -38 Q118 -22 118 -8" fill="none" stroke="#552a17" stroke-width="1.4"/>
<path d="M80 -30 Q100 -40 120 -34" fill="none" stroke="#b5764d" stroke-width="3" stroke-linecap="round"/>
<g id="brows" fill="none" stroke="#5a3420" stroke-width="2" stroke-linecap="round"><path d="M89 -5 Q95 -9.5 101 -6.5"/><path d="M110 -6.5 Q116 -9.5 121 -5.5"/></g>
<g id="eyes"><ellipse cx="95" cy="8" rx="6.6" ry="6" fill="#fff" stroke-width="1.3"/><circle cx="96.6" cy="8.8" r="4.4" fill="#5b3a1e" stroke="none"/><circle cx="96.8" cy="9" r="2.2" fill="#1d1410" stroke="none"/><circle cx="98.4" cy="6.6" r="1.4" fill="#fff" stroke="none"/><path d="M88 6 Q95 -0.5 102.5 4.5" fill="none" stroke="#2a1c16" stroke-width="2.7" stroke-linecap="round"/><path d="M88.4 5.6 L85.4 3.6 M89.4 4 L87 1.4" fill="none" stroke="#2a1c16" stroke-width="1.6" stroke-linecap="round"/>
<ellipse cx="116.6" cy="8" rx="5" ry="5.7" fill="#fff" stroke-width="1.3"/><circle cx="118" cy="8.8" r="3.9" fill="#5b3a1e" stroke="none"/><circle cx="118.2" cy="9" r="2" fill="#1d1410" stroke="none"/><circle cx="119.6" cy="6.8" r="1.2" fill="#fff" stroke="none"/><path d="M111 5 Q116.5 0.2 122.4 4.6" fill="none" stroke="#2a1c16" stroke-width="2.5" stroke-linecap="round"/><path d="M122.2 4.6 L124.8 2.8" fill="none" stroke="#2a1c16" stroke-width="1.6" stroke-linecap="round"/></g>
<g id="mouth_closed"><path d="M105 28 Q111 31.5 117 27.5" fill="none" stroke="#c2414b" stroke-width="2.6" stroke-linecap="round"/><path d="M107.5 30.6 Q111 33 114.5 30.4" fill="none" stroke="#e8808a" stroke-width="1.6" stroke-linecap="round"/></g>
<g id="mouth_open"><path d="M104 26.5 Q111 25 118 26.5 Q116 35.5 111 35.5 Q106 35.5 104 26.5 Z" fill="#7a2a2a" stroke="#c2414b" stroke-width="1.6"/><path d="M105.6 27 Q111 26.2 116.6 27 L116.1 28.8 Q111 28.2 106.1 28.8 Z" fill="#fff" stroke="none"/><path d="M107 32.5 Q111 30.5 115 32.5 Q113 35.3 111 35.3 Q108.5 35.3 107 32.5 Z" fill="#e2747a" stroke="none"/></g>
</g>
</svg>'''


# Natural-pose small mammal: plump body, big round ears, long thin tail, short legs (data-skel="q")
TOON_MOUSE_SVG = '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 -40 200 340" data-skel="q">
<g id="leg_l" stroke="#3b2a22" stroke-width="2.2" stroke-linejoin="round">
<path d="M50 238 Q60 226 72 236 Q74 256 66 272 L64 288 L56 288 Q52 268 50 238 Z" fill="#9c7656"/>
<path d="M50 286 Q58 282 70 286 Q74 292 72 295 L50 295 Q48 290 50 286 Z" fill="#e8a4a0"/>
</g>
<g id="leg_r" stroke="#3b2a22" stroke-width="2.2" stroke-linejoin="round">
<path d="M58 232 Q74 216 92 232 Q94 256 84 274 L82 289 L72 289 Q64 266 58 232 Z" fill="#b48a66"/>
<path d="M84 230 Q92 234 93 238 Q94 256 84 274 L83 288 L78 288 Q90 260 84 230 Z" fill="#9c7656" stroke="none"/>
<path d="M68 286 Q78 281 90 286 Q95 292 93 295 L67 295 Q65 290 68 286 Z" fill="#f2b3ae"/>
</g>
<g id="body" stroke="#3b2a22" stroke-width="2.2" stroke-linejoin="round">
<path d="M46 246 Q20 252 8 238 Q-2 226 4 210 Q8 202 14 206 Q8 222 18 232 Q30 242 48 238" fill="none" stroke="#e8a4a0" stroke-width="4" stroke-linecap="round"/>
<path d="M44 246 Q38 212 66 196 Q96 182 126 194 Q146 204 146 230 Q146 262 120 270 L68 272 Q46 268 44 246 Z" fill="#b48a66"/>
<path d="M120 196 Q146 206 146 232 Q144 262 120 270 Q136 244 120 196 Z" fill="#9c7656" stroke="none"/>
<path d="M76 258 Q104 270 132 254 Q130 268 116 272 L80 272 Q72 268 76 258 Z" fill="#f2e2cf"/>
<path d="M70 206 Q80 200 92 202" fill="none" stroke="#d2ab84" stroke-width="2.6" stroke-linecap="round"/>
</g>
<g id="arm_l" stroke="#3b2a22" stroke-width="2.2" stroke-linejoin="round">
<path d="M120 240 Q128 234 136 240 L134 288 L124 288 Z" fill="#9c7656"/>
<path d="M120 286 Q128 282 138 286 Q141 292 139 295 L119 295 Q117 290 120 286 Z" fill="#e8a4a0"/>
</g>
<g id="arm_r" stroke="#3b2a22" stroke-width="2.2" stroke-linejoin="round">
<path d="M134 238 Q143 231 152 238 L150 289 L138 289 Z" fill="#b48a66"/>
<path d="M146 238 Q151 239 152 242 L150 288 L146 288 Z" fill="#9c7656" stroke="none"/>
<path d="M134 286 Q144 281 155 286 Q158 292 156 295 L133 295 Q131 290 134 286 Z" fill="#f2b3ae"/>
</g>
<g id="head" stroke="#3b2a22" stroke-width="2.2" stroke-linejoin="round">
<path d="M112 222 Q106 194 126 178 Q140 170 158 180 Q154 200 150 228 Z" fill="#b48a66"/><path d="M148 184 Q156 200 150 226 L143 226 Q150 204 146 186 Z" fill="#9c7656" stroke="none"/><path d="M130 206 Q140 214 150 210 L150 226 Q138 228 128 222 Z" fill="#f2e2cf" stroke="none"/>
<circle cx="126" cy="124" r="22" fill="#b48a66"/><circle cx="126" cy="124" r="13" fill="#f2b3ae" stroke="none"/>
<circle cx="164" cy="120" r="20" fill="#b48a66"/><circle cx="164" cy="120" r="12" fill="#f2b3ae" stroke="none"/>
<path d="M120 172 Q114 140 140 132 Q170 126 184 146 Q198 156 199 166 Q199 178 186 182 Q170 192 146 190 Q122 188 120 172 Z" fill="#b48a66"/>
<path d="M162 170 Q186 164 198 168 Q196 180 184 184 Q168 188 158 182 Z" fill="#f2e2cf" stroke="none"/>
<ellipse cx="197" cy="165" rx="5" ry="4.2" fill="#e8848a"/>
<path d="M182 172 L208 168 M182 176 L206 178 M180 180 L202 188" fill="none" stroke="#3b2a22" stroke-width="1.3" stroke-linecap="round"/>
<ellipse cx="140" cy="172" rx="6" ry="3.4" fill="#ff8a8a" opacity=".35" stroke="none"/>
<g id="brows" fill="none" stroke="#3b2a22" stroke-width="2.2" stroke-linecap="round"><path d="M142 139 Q149 135 156 138"/><path d="M164 137 Q170 134 176 137"/></g>
<g id="eyes"><ellipse cx="150" cy="154" rx="7.6" ry="9" fill="#fff" stroke-width="1.5"/><circle cx="152.4" cy="155.2" r="5.4" fill="#2b1d16" stroke="none"/><circle cx="154.4" cy="152" r="1.8" fill="#fff" stroke="none"/>
<ellipse cx="169" cy="152.6" rx="5.6" ry="7.6" fill="#fff" stroke-width="1.5"/><circle cx="170.8" cy="153.8" r="4.2" fill="#2b1d16" stroke="none"/><circle cx="172.4" cy="151.2" r="1.4" fill="#fff" stroke="none"/></g>
<g id="mouth_closed"><path d="M180 180 Q186 184 192 179" fill="none" stroke="#3b2a22" stroke-width="2" stroke-linecap="round"/><rect x="183" y="181" width="5" height="4" fill="#fff" stroke-width="1"/></g>
<g id="mouth_open"><path d="M178 177 Q188 176 196 175 Q194 186 186 187 Q180 186 178 177 Z" fill="#6e2a24"/><rect x="183" y="177" width="5" height="4" fill="#fff" stroke-width="1"/></g>
</g>
</svg>'''


# Natural-pose six-legged insect: back legs in leg groups, middle + front legs in arm groups (data-skel="q")
TOON_BEETLE_SVG = '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 -40 200 340" data-skel="q">
<g id="leg_l" fill="none" stroke-linecap="round" stroke-linejoin="round">
<path d="M62 228 L44 252 L40 292" stroke="#3b2a22" stroke-width="7"/><path d="M62 228 L44 252 L40 292" stroke="#3a2618" stroke-width="3.6"/>
<path d="M36 292 L46 292" stroke="#3b2a22" stroke-width="3"/>
</g>
<g id="leg_r" fill="none" stroke-linecap="round" stroke-linejoin="round">
<path d="M76 230 L62 256 L60 292" stroke="#3b2a22" stroke-width="8"/><path d="M76 230 L62 256 L60 292" stroke="#5a3a24" stroke-width="4.4"/>
<path d="M55 292 L67 292" stroke="#3b2a22" stroke-width="3"/>
</g>
<g id="arm_l" fill="none" stroke-linecap="round" stroke-linejoin="round">
<path d="M104 232 L98 260 L100 292" stroke="#3b2a22" stroke-width="7"/><path d="M104 232 L98 260 L100 292" stroke="#3a2618" stroke-width="3.6"/><path d="M96 292 L106 292" stroke="#3b2a22" stroke-width="3"/>
<path d="M128 226 L140 254 L138 292" stroke="#3b2a22" stroke-width="7"/><path d="M128 226 L140 254 L138 292" stroke="#3a2618" stroke-width="3.6"/><path d="M134 292 L144 292" stroke="#3b2a22" stroke-width="3"/>
</g>
<g id="body" stroke="#3b2a22" stroke-width="2.2" stroke-linejoin="round">
<path d="M34 232 Q30 196 66 184 Q102 174 132 188 Q150 198 150 222 Q150 244 128 250 L56 252 Q36 250 34 232 Z" fill="#5a3a24"/>
<path d="M92 179 Q94 214 92 250" fill="none" stroke="#2b1a10" stroke-width="2.4"/>
<path d="M44 206 Q62 188 86 184" fill="none" stroke="#a87650" stroke-width="5" stroke-linecap="round" opacity=".8"/>
<path d="M100 186 Q120 184 138 196" fill="none" stroke="#a87650" stroke-width="4" stroke-linecap="round" opacity=".7"/>
<path d="M56 250 Q92 258 128 250 L126 256 Q92 264 58 256 Z" fill="#3a2618"/>
</g>
<g id="arm_r" fill="none" stroke-linecap="round" stroke-linejoin="round">
<path d="M116 234 L112 262 L116 292" stroke="#3b2a22" stroke-width="8"/><path d="M116 234 L112 262 L116 292" stroke="#5a3a24" stroke-width="4.4"/><path d="M111 292 L123 292" stroke="#3b2a22" stroke-width="3"/>
<path d="M142 226 L158 252 L158 292" stroke="#3b2a22" stroke-width="8"/><path d="M142 226 L158 252 L158 292" stroke="#5a3a24" stroke-width="4.4"/><path d="M153 292 L165 292" stroke="#3b2a22" stroke-width="3"/>
</g>
<g id="head" stroke="#3b2a22" stroke-width="2.2" stroke-linejoin="round">
<path d="M148 136 Q144 110 132 98" fill="none" stroke="#3b2a22" stroke-width="3" stroke-linecap="round"/><circle cx="131" cy="96" r="4" fill="#3a2618"/>
<path d="M164 134 Q170 108 184 98" fill="none" stroke="#3b2a22" stroke-width="3" stroke-linecap="round"/><circle cx="185" cy="96" r="4" fill="#3a2618"/>
<path d="M130 200 Q124 160 154 140 Q182 132 194 156 Q202 176 190 194 Q176 210 150 208 Q134 206 130 200 Z" fill="#6b4630"/>
<path d="M182 154 Q196 162 194 182 Q188 200 172 206 Q190 184 182 154 Z" fill="#553622" stroke="none"/>
<path d="M176 190 L186 200 L178 204 Z M186 186 L198 192 L190 198 Z" fill="#3a2618"/>
<ellipse cx="150" cy="176" rx="6" ry="3.4" fill="#ff8a8a" opacity=".3" stroke="none"/>
<g id="brows" fill="none" stroke="#2b1a10" stroke-width="2.4" stroke-linecap="round"><path d="M144 141 Q151 137 158 140"/><path d="M166 139 Q172 136 178 139"/></g>
<g id="eyes"><ellipse cx="152" cy="156" rx="8" ry="9.4" fill="#fff" stroke-width="1.5"/><circle cx="154.6" cy="157.4" r="5.4" fill="#2b1d16" stroke="none"/><circle cx="156.6" cy="154" r="1.8" fill="#fff" stroke="none"/>
<ellipse cx="172" cy="154.6" rx="6" ry="8" fill="#fff" stroke-width="1.5"/><circle cx="173.8" cy="155.8" r="4.2" fill="#2b1d16" stroke="none"/><circle cx="175.4" cy="153.2" r="1.4" fill="#fff" stroke="none"/></g>
<g id="mouth_closed"><path d="M160 180 Q168 185 176 179" fill="none" stroke="#2b1a10" stroke-width="2.2" stroke-linecap="round"/></g>
<g id="mouth_open"><path d="M158 177 Q168 176 178 175 Q176 188 168 189 Q160 188 158 177 Z" fill="#6e2a24"/></g>
</g>
</svg>'''


# Natural-pose squat amphibian: fat folded hind legs, short front legs, bulging eyes on top (data-skel="q")
TOON_TOAD_SVG = '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 -40 200 340" data-skel="q">
<g id="leg_l" stroke="#2f3d1e" stroke-width="2.2" stroke-linejoin="round">
<path d="M40 226 Q50 206 72 214 Q86 230 76 252 Q66 266 58 280 L48 282 Q40 254 40 226 Z" fill="#5f8a3a"/>
<path d="M40 280 Q54 276 76 282 Q82 288 80 294 L38 294 Q34 288 40 280 Z" fill="#5f8a3a"/>
</g>
<g id="leg_r" stroke="#2f3d1e" stroke-width="2.2" stroke-linejoin="round">
<path d="M52 224 Q66 200 92 212 Q106 230 94 254 Q84 268 76 282 L64 284 Q54 254 52 224 Z" fill="#79a84a"/>
<path d="M86 212 Q104 228 94 254 Q86 268 80 282 L74 282 Q96 250 86 212 Z" fill="#5f8a3a" stroke="none"/>
<path d="M58 282 Q74 277 98 283 Q104 289 102 295 L56 295 Q52 289 58 282 Z" fill="#79a84a"/>
<path d="M70 295 L72 289 M82 295 L84 289 M94 295 L95 289" fill="none" stroke="#2f3d1e" stroke-width="1.6"/>
</g>
<g id="body" stroke="#2f3d1e" stroke-width="2.2" stroke-linejoin="round">
<path d="M42 238 Q36 196 74 182 Q112 170 140 186 Q160 200 158 230 Q156 262 128 270 L74 272 Q46 266 42 238 Z" fill="#79a84a"/>
<path d="M134 186 Q160 200 158 232 Q154 262 128 270 Q148 236 134 186 Z" fill="#5f8a3a" stroke="none"/>
<path d="M78 252 Q114 272 148 246 Q146 266 128 272 L82 272 Q74 266 78 252 Z" fill="#e6dca0"/>
<circle cx="70" cy="204" r="4" fill="#5f8a3a" stroke="none"/><circle cx="88" cy="194" r="3.4" fill="#5f8a3a" stroke="none"/><circle cx="58" cy="226" r="3.2" fill="#5f8a3a" stroke="none"/><circle cx="106" cy="196" r="3" fill="#5f8a3a" stroke="none"/><circle cx="80" cy="216" r="2.6" fill="#5f8a3a" stroke="none"/>
</g>
<g id="arm_l" stroke="#2f3d1e" stroke-width="2.2" stroke-linejoin="round">
<path d="M122 236 Q130 230 137 236 L134 286 L124 286 Z" fill="#5f8a3a"/>
<path d="M118 284 Q128 280 140 285 Q143 291 141 295 L117 295 Q115 290 118 284 Z" fill="#5f8a3a"/>
</g>
<g id="arm_r" stroke="#2f3d1e" stroke-width="2.2" stroke-linejoin="round">
<path d="M136 236 Q145 229 153 236 L150 287 L139 287 Z" fill="#79a84a"/>
<path d="M146 236 Q152 237 153 240 L150 286 L146 286 Z" fill="#5f8a3a" stroke="none"/>
<path d="M132 285 Q144 280 158 285 Q161 291 159 295 L131 295 Q129 290 132 285 Z" fill="#79a84a"/>
<path d="M140 295 L141 290 M148 295 L149 290 M155 295 L155 290" fill="none" stroke="#2f3d1e" stroke-width="1.6"/>
</g>
<g id="head" stroke="#2f3d1e" stroke-width="2.2" stroke-linejoin="round">
<path d="M116 196 Q110 164 136 152 Q166 142 190 156 Q204 168 200 184 Q194 200 170 204 Q140 208 116 196 Z" fill="#79a84a"/>
<path d="M126 196 Q156 202 198 182 Q196 196 176 202 Q148 208 126 196 Z" fill="#e6dca0" stroke="none"/>
<circle cx="148" cy="152" r="15" fill="#79a84a"/><circle cx="172" cy="150" r="12.5" fill="#79a84a"/>
<circle cx="190" cy="168" r="1.6" fill="#2f3d1e" stroke="none"/>
<ellipse cx="136" cy="182" rx="6" ry="3.4" fill="#ff8a8a" opacity=".3" stroke="none"/>
<g id="brows" fill="none" stroke="#2f3d1e" stroke-width="2.2" stroke-linecap="round"><path d="M139 138 Q147 134 155 137"/><path d="M165 137 Q171 134 177 137"/></g>
<g id="eyes"><ellipse cx="148" cy="154" rx="9" ry="9.4" fill="#f4e27a" stroke-width="1.5"/><ellipse cx="150" cy="155" rx="5.6" ry="4" fill="#1d1d1d" stroke="none"/><circle cx="152.4" cy="152.4" r="1.8" fill="#fff" stroke="none"/>
<ellipse cx="172" cy="152.6" rx="7" ry="7.6" fill="#f4e27a" stroke-width="1.5"/><ellipse cx="173.6" cy="153.4" rx="4.4" ry="3.2" fill="#1d1d1d" stroke="none"/><circle cx="175.4" cy="151.2" r="1.4" fill="#fff" stroke="none"/></g>
<g id="mouth_closed"><path d="M140 180 Q168 190 198 178" fill="none" stroke="#2f3d1e" stroke-width="2.4" stroke-linecap="round"/></g>
<g id="mouth_open"><path d="M140 178 Q170 182 198 176 Q194 194 172 196 Q150 196 140 178 Z" fill="#7a2a2a"/><path d="M150 188 Q166 184 182 190 Q174 196 166 196 Q156 195 150 188 Z" fill="#e2747a" stroke="none"/></g>
</g>
</svg>'''


# Natural-pose medium mammal (dog): AI drawn, checked by hand (data-skel="q")
TOON_SHIBA_SVG = '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 -40 200 340" data-skel="q">
<defs>
<clipPath id="shiba_body"><ellipse cx="95" cy="220" rx="58" ry="30"/></clipPath>
<clipPath id="shiba_head"><ellipse cx="150" cy="160" rx="42" ry="36"/></clipPath>
<linearGradient id="shiba_fur" x1="0" y1="0" x2="0" y2="1">
<stop offset="0%" stop-color="#f2994a"/>
<stop offset="100%" stop-color="#d9762b"/>
</linearGradient>
<linearGradient id="shiba_fur_dark" x1="0" y1="0" x2="0" y2="1">
<stop offset="0%" stop-color="#c6681e"/>
<stop offset="100%" stop-color="#a8520f"/>
</linearGradient>
</defs>
<g id="leg_l">
<line x1="62" y1="228" x2="58" y2="286" stroke="#3b2a22" stroke-width="15" stroke-linecap="round"/>
<line x1="62" y1="228" x2="58" y2="286" stroke="#c6681e" stroke-width="10" stroke-linecap="round"/>
<ellipse cx="60" cy="291" rx="10" ry="5.5" fill="#e8d5be" stroke="#3b2a22" stroke-width="2.4"/>
</g>
<g id="leg_r">
<line x1="76" y1="230" x2="80" y2="286" stroke="#3b2a22" stroke-width="15" stroke-linecap="round"/>
<line x1="76" y1="230" x2="80" y2="286" stroke="#f2994a" stroke-width="10" stroke-linecap="round"/>
<ellipse cx="82" cy="291" rx="10" ry="5.5" fill="#fef3e2" stroke="#3b2a22" stroke-width="2.4"/>
</g>
<g id="body">
<path d="M 46 208 C 25 195 18 165 30 142 C 42 120 72 125 76 148 C 80 170 58 184 44 172 C 36 164 42 150 50 152 Q 54 154 50 160" fill="url(#shiba_fur)" stroke="#3b2a22" stroke-width="2.4" stroke-linejoin="round" stroke-linecap="round"/>
<path d="M 32 152 C 40 135 62 138 66 152 C 68 162 58 172 48 165" fill="none" stroke="#fef3e2" stroke-width="4" stroke-linecap="round"/>
<ellipse cx="95" cy="220" rx="58" ry="30" fill="url(#shiba_fur)"/>
<g clip-path="url(#shiba_body)">
<ellipse cx="98" cy="238" rx="46" ry="16" fill="#fef3e2"/>
<path d="M 130 200 Q 142 220 148 238" stroke="#fef3e2" stroke-width="16" stroke-linecap="round"/>
<ellipse cx="95" cy="236" rx="58" ry="18" fill="#3b2a22" opacity="0.08"/>
</g>
<ellipse cx="95" cy="220" rx="58" ry="30" fill="none" stroke="#3b2a22" stroke-width="2.4"/>
<path d="M 131 195 Q 139 207 145 217" fill="none" stroke="#e63946" stroke-width="6" stroke-linecap="round"/>
<path d="M 131 195 Q 139 207 145 217" fill="none" stroke="#3b2a22" stroke-width="6" stroke-linecap="round" opacity="0.15"/>
<circle cx="142" cy="214" r="4" fill="#ffc300" stroke="#3b2a22" stroke-width="1.5"/>
</g>
<g id="arm_l">
<line x1="128" y1="226" x2="126" y2="286" stroke="#3b2a22" stroke-width="15" stroke-linecap="round"/>
<line x1="128" y1="226" x2="126" y2="286" stroke="#c6681e" stroke-width="10" stroke-linecap="round"/>
<ellipse cx="126" cy="291" rx="10" ry="5.5" fill="#e8d5be" stroke="#3b2a22" stroke-width="2.4"/>
</g>
<g id="arm_r">
<line x1="142" y1="226" x2="144" y2="286" stroke="#3b2a22" stroke-width="15" stroke-linecap="round"/>
<line x1="142" y1="226" x2="144" y2="286" stroke="#f2994a" stroke-width="10" stroke-linecap="round"/>
<ellipse cx="144" cy="291" rx="10" ry="5.5" fill="#fef3e2" stroke="#3b2a22" stroke-width="2.4"/>
</g>
<g id="head">
<path d="M 118 138 L 110 92 L 136 118 Z" fill="url(#shiba_fur_dark)" stroke="#3b2a22" stroke-width="2.4" stroke-linejoin="round"/>
<path d="M 118 126 L 115 102 L 130 118 Z" fill="#e8b496"/>
<path d="M 155 125 L 175 92 L 182 135 Z" fill="url(#shiba_fur)" stroke="#3b2a22" stroke-width="2.4" stroke-linejoin="round"/>
<path d="M 160 124 L 173 102 L 177 130 Z" fill="#f5c2a8"/>
<ellipse cx="150" cy="160" rx="42" ry="36" fill="url(#shiba_fur)"/>
<g clip-path="url(#shiba_head)">
<path d="M 115 165 C 115 190 140 196 155 196 C 180 196 194 180 194 165 C 194 153 175 158 155 158 C 135 158 115 153 115 165 Z" fill="#fef3e2"/>
<ellipse cx="134" cy="141" rx="4.5" ry="3.5" fill="#fef3e2"/>
<ellipse cx="166" cy="141" rx="4.5" ry="3.5" fill="#fef3e2"/>
<ellipse cx="156" cy="170" rx="38" ry="26" fill="#3b2a22" opacity="0.06"/>
</g>
<ellipse cx="150" cy="160" rx="42" ry="36" fill="none" stroke="#3b2a22" stroke-width="2.4"/>
<path d="M 166 164 C 172 164 174 168 171 171 C 168 174 164 174 161 171 C 158 168 160 164 166 164 Z" fill="#221e1d" stroke="#3b2a22" stroke-width="1"/>
<ellipse cx="164.5" cy="166" rx="1.8" ry="0.9" fill="#fff" opacity="0.6"/>
<g id="brows">
<path d="M 128 137 Q 135 133 142 137" fill="none" stroke="#8c4a16" stroke-width="2.5" stroke-linecap="round"/>
<path d="M 158 137 Q 165 133 172 137" fill="none" stroke="#8c4a16" stroke-width="2.5" stroke-linecap="round"/>
</g>
<g id="eyes">
<ellipse cx="136" cy="153" rx="6.5" ry="8" fill="#fff" stroke="#3b2a22" stroke-width="2"/>
<ellipse cx="137" cy="154" rx="4.5" ry="6" fill="#5a3214"/>
<ellipse cx="137" cy="154" rx="2.2" ry="4.5" fill="#1a0c02"/>
<circle cx="139" cy="150" r="1.5" fill="#fff"/>
<ellipse cx="164" cy="153" rx="6.5" ry="8" fill="#fff" stroke="#3b2a22" stroke-width="2"/>
<ellipse cx="165" cy="154" rx="4.5" ry="6" fill="#5a3214"/>
<ellipse cx="165" cy="154" rx="2.2" ry="4.5" fill="#1a0c02"/>
<circle cx="167" cy="150" r="1.5" fill="#fff"/>
</g>
<g id="mouth_closed">
<path d="M 166 171 L 166 175 M 159 175 Q 163 178 166 175 Q 169 178 173 175" fill="none" stroke="#3b2a22" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
</g>
<g id="mouth_open">
<path d="M 159 175 Q 166 173 173 175 Q 172 185 166 185 Q 160 185 159 175 Z" fill="#7a1f2b" stroke="#3b2a22" stroke-width="2" stroke-linejoin="round"/>
<path d="M 162 181 Q 166 178 170 181 Q 166 184 162 181 Z" fill="#ff7b93"/>
</g>
</g>
</svg>'''


# Natural-pose bird (rooster) on the quadruped skeleton: two legs = leg_l/leg_r, wings = arm_l/arm_r
TOON_ROOSTER_SVG = '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 -40 200 340" data-skel="q">
<g id="leg_l" fill="none" stroke-linecap="round" stroke-linejoin="round">
<path d="M66 236 L62 287" stroke="#3b2a22" stroke-width="7.5"/><path d="M66 236 L62 287" stroke="#d99a1e" stroke-width="4"/>
<path d="M50 293 L62 287 L74 293 M62 287 L60 295" stroke="#3b2a22" stroke-width="5"/><path d="M50 293 L62 287 L74 293 M62 287 L60 295" stroke="#d99a1e" stroke-width="2.4"/>
</g>
<g id="leg_r" fill="none" stroke-linecap="round" stroke-linejoin="round">
<path d="M82 238 L84 288" stroke="#3b2a22" stroke-width="8"/><path d="M82 238 L84 288" stroke="#f2b630" stroke-width="4.4"/>
<path d="M72 294 L84 288 L98 294 M84 288 L82 296" stroke="#3b2a22" stroke-width="5.4"/><path d="M72 294 L84 288 L98 294 M84 288 L82 296" stroke="#f2b630" stroke-width="2.8"/>
</g>
<g id="body" stroke="#3b2a22" stroke-width="2.2" stroke-linejoin="round">
<path d="M50 206 Q26 186 18 150 Q30 154 38 170 Q34 140 44 116 Q52 140 54 168 Q60 150 72 140 Q70 168 64 196 Z" fill="#1f5a3e"/>
<path d="M44 118 Q50 142 52 166 M30 150 Q38 166 46 186" fill="none" stroke="#2f8a5e" stroke-width="2"/>
<path d="M40 212 Q38 180 68 168 Q102 158 126 176 Q140 190 134 214 Q126 240 92 244 L70 244 Q42 238 40 212 Z" fill="#b5462a"/>
<path d="M122 178 Q142 194 134 216 Q126 238 96 244 Q124 222 122 178 Z" fill="#963a22" stroke="none"/>
<path d="M78 236 Q104 244 128 224 Q126 240 104 245 L80 245 Q74 242 78 236 Z" fill="#e8a63a"/>
</g>
<g id="arm_l" stroke="#3b2a22" stroke-width="2.2" stroke-linejoin="round">
<path d="M70 186 Q96 176 120 188 Q114 196 100 196 Q84 196 70 186 Z" fill="#7a2e1a"/>
</g>
<g id="arm_r" stroke="#3b2a22" stroke-width="2.2" stroke-linejoin="round">
<path d="M62 196 Q94 182 124 196 Q134 212 122 224 Q98 234 74 222 Q56 210 62 196 Z" fill="#8e3420"/>
<path d="M74 210 Q96 214 118 206 M70 218 Q90 224 112 218 M80 200 Q100 198 120 200" fill="none" stroke="#5e2214" stroke-width="1.8" stroke-linecap="round"/>
</g>
<g id="head" stroke="#3b2a22" stroke-width="2.2" stroke-linejoin="round">
<path d="M116 210 Q110 178 128 160 L158 172 Q146 190 142 212 Z" fill="#e8a63a"/>
<path d="M120 206 L126 196 L130 208 L136 196 L140 210" fill="#f2c45a" stroke-width="1.6"/>
<path d="M136 138 Q132 122 142 124 Q144 110 155 115 Q161 104 170 113 Q180 112 175 128 Q170 140 152 140 Z" fill="#e02424"/>
<circle cx="154" cy="158" r="22" fill="#e8a63a"/>
<path d="M140 146 Q154 138 170 146 Q176 152 174 160 Q160 150 140 154 Z" fill="#f2c45a" stroke="none"/>
<path d="M172 156 L196 164 L172 172 Z" fill="#f2b630"/>
<path d="M166 176 Q174 190 166 197 Q156 194 160 176 Z" fill="#e02424"/>
<ellipse cx="146" cy="168" rx="5" ry="3" fill="#ff7f86" opacity=".35" stroke="none"/>
<g id="brows" fill="none" stroke="#3b2a22" stroke-width="2.2" stroke-linecap="round"><path d="M144 141 Q151 137 158 140"/><path d="M162 140 Q167 137 172 140"/></g>
<g id="eyes"><ellipse cx="152" cy="154" rx="6.6" ry="7.8" fill="#fff" stroke-width="1.5"/><circle cx="154.4" cy="155" r="4.4" fill="#2b1d16" stroke="none"/><circle cx="156" cy="152.4" r="1.5" fill="#fff" stroke="none"/>
<ellipse cx="167" cy="153" rx="4.6" ry="6.6" fill="#fff" stroke-width="1.5"/><circle cx="168.4" cy="154" r="3.3" fill="#2b1d16" stroke="none"/><circle cx="169.6" cy="152" r="1.1" fill="#fff" stroke="none"/></g>
<g id="mouth_closed"><path d="M174 164 L194 164" fill="none" stroke="#3b2a22" stroke-width="1.6"/></g>
<g id="mouth_open"><path d="M172 162 L195 165 L172 176 Z" fill="#6e2a24"/><path d="M172 166 L194 170 L172 178 Z" fill="#f2b630"/></g>
</g>
</svg>'''

CHIBI_SVG = r'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 -40 200 340" data-skel="2">
<defs>
  <linearGradient id="chibiHairG" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#9c6644"/>
    <stop offset="1" stop-color="#7f4f24"/>
  </linearGradient>
</defs>
<g id="leg_l" stroke="#5a3a2e" stroke-width="3" stroke-linejoin="round" stroke-linecap="round">
  <path d="M84 196 L100 196 L97 276 L83 276 Z" fill="#4ea8de"/>
  <path d="M84 196 L89 196 L87 275 L83 275 Z" fill="#3a86bd" stroke="none"/>
  <path d="M71 294 Q70 278 86 276 L98 276 Q100 286 98 294 Z" fill="#ff6b6b"/>
  <path d="M71 294 Q71 286 79 285 L84 294 Z" fill="#ffffff" stroke="none"/>
  <path d="M70 292 L99 292 L98 296 L71 296 Z" fill="#ffffff"/>
</g>
<g id="leg_r" stroke="#5a3a2e" stroke-width="3" stroke-linejoin="round" stroke-linecap="round">
  <path d="M100 196 L116 196 L117 276 L103 276 Z" fill="#56b4e9"/>
  <path d="M111 196 L116 196 L117 275 L112 275 Z" fill="#3a86bd" stroke="none"/>
  <path d="M102 294 Q100 286 102 276 L114 276 Q130 278 129 294 Z" fill="#ff6b6b"/>
  <path d="M129 294 Q129 286 121 285 L116 294 Z" fill="#ffffff" stroke="none"/>
  <path d="M101 292 L130 292 L129 296 L102 296 Z" fill="#ffffff"/>
</g>
<g id="arm_l" stroke="#5a3a2e" stroke-width="3" stroke-linejoin="round" stroke-linecap="round">
  <path d="M80 116 Q68 120 65 142 L79 145 Q84 128 86 120 Z" fill="#ffd166"/>
  <path d="M67 142 Q61 164 63 184 Q66 190 72 186 Q76 168 78 144 Z" fill="#ffe0cc"/>
  <circle cx="66" cy="186" r="7.5" fill="#ffe0cc"/>
</g>
<g id="body" stroke="#5a3a2e" stroke-width="3" stroke-linejoin="round" stroke-linecap="round">
  <rect x="92" y="90" width="16" height="26" rx="6" fill="#f8c6a8"/>
  <path d="M74 114 Q100 106 126 114 L128 194 Q100 202 72 194 Z" fill="#ffd166"/>
  <path d="M76 136 L124 136 L128 198 Q100 206 72 198 Z" fill="#56b4e9"/>
  <path d="M114 136 L124 136 L128 197 L116 200 Z" fill="#3a86bd" stroke="none"/>
  <path d="M80 113 L90 113 L89 142 L79 142 Z" fill="#56b4e9"/>
  <path d="M110 113 L120 113 L121 142 L111 142 Z" fill="#56b4e9"/>
  <circle cx="84" cy="142" r="4.5" fill="#ffbe0b"/>
  <circle cx="116" cy="142" r="4.5" fill="#ffbe0b"/>
  <path d="M86 154 L114 154 L112 176 Q100 182 88 176 Z" fill="#4ea8de"/>
  <polygon points="100,159 102.5,164 108,164.5 103.8,168 105,173.5 100,170.5 95,173.5 96.2,168 92,164.5 97.5,164" fill="#ffe066" stroke="#5a3a2e" stroke-width="1.8"/>
</g>
<g id="arm_r" stroke="#5a3a2e" stroke-width="3" stroke-linejoin="round" stroke-linecap="round">
  <path d="M120 116 Q132 120 135 142 L121 145 Q116 128 114 120 Z" fill="#ffd166"/>
  <path d="M133 142 Q139 164 137 184 Q134 190 128 186 Q124 168 122 144 Z" fill="#ffe0cc"/>
  <circle cx="134" cy="186" r="7.5" fill="#ffe0cc"/>
</g>
<g id="head" stroke="#5a3a2e" stroke-width="3" stroke-linejoin="round" stroke-linecap="round">
  <circle cx="100" cy="40" r="48" fill="#7f4f24"/>
  <circle cx="48" cy="58" r="9" fill="#ffe0cc"/>
  <path d="M46 55 Q49 58 46 61" fill="none" stroke="#d99a7e" stroke-width="2"/>
  <circle cx="152" cy="58" r="9" fill="#ffe0cc"/>
  <path d="M154 55 Q151 58 154 61" fill="none" stroke="#d99a7e" stroke-width="2"/>
  <ellipse cx="100" cy="56" rx="50" ry="44" fill="#ffe0cc"/>
  <path d="M62 82 Q100 100 138 82 Q122 100 100 100 Q78 100 62 82 Z" fill="#f8c6a8" stroke="none"/>
  <ellipse cx="66" cy="69" rx="9" ry="5" fill="#ff8fa3" opacity="0.6" stroke="none"/>
  <ellipse cx="134" cy="69" rx="9" ry="5" fill="#ff8fa3" opacity="0.6" stroke="none"/>
  <path d="M98 63 Q100 66 102 63" fill="none" stroke="#d99a7e" stroke-width="2.4"/>
  <path d="M98 4 Q94 -14 108 -18 Q103 -6 104 4 Z" fill="url(#chibiHairG)"/>
  <path d="M48 52 Q46 2 100 0 Q154 2 152 52 Q142 30 128 36 Q118 22 104 34 Q90 22 76 36 Q60 28 48 52 Z" fill="url(#chibiHairG)"/>
  <path d="M74 14 Q100 6 126 14" fill="none" stroke="#b08968" stroke-width="3.5" stroke-linecap="round"/>
  <polygon points="128,22 130.5,27 136,27.5 131.8,31 133,36.5 128,33.5 123,36.5 124.2,31 120,27.5 125.5,27" fill="#ffe066" stroke="#5a3a2e" stroke-width="1.8"/>
  <g id="brows" fill="none" stroke="#5a3a2e" stroke-width="3" stroke-linecap="round">
    <path d="M72 41 Q80 37 87 40"/>
    <path d="M113 40 Q120 37 128 41"/>
  </g>
  <g id="eyes">
    <ellipse cx="80" cy="57" rx="8.5" ry="10" fill="#ffffff" stroke="#5a3a2e" stroke-width="2.4"/>
    <ellipse cx="80" cy="58" rx="6" ry="7.5" fill="#4a2c1d" stroke="none"/>
    <circle cx="80" cy="59" r="3.5" fill="#2b1810" stroke="none"/>
    <circle cx="77.5" cy="54" r="2.8" fill="#ffffff" stroke="none"/>
    <circle cx="83" cy="61" r="1.4" fill="#ffffff" stroke="none"/>
    <path d="M70 53 Q80 44 90 53" fill="none" stroke="#5a3a2e" stroke-width="3" stroke-linecap="round"/>
    <ellipse cx="120" cy="57" rx="8.5" ry="10" fill="#ffffff" stroke="#5a3a2e" stroke-width="2.4"/>
    <ellipse cx="120" cy="58" rx="6" ry="7.5" fill="#4a2c1d" stroke="none"/>
    <circle cx="120" cy="59" r="3.5" fill="#2b1810" stroke="none"/>
    <circle cx="117.5" cy="54" r="2.8" fill="#ffffff" stroke="none"/>
    <circle cx="123" cy="61" r="1.4" fill="#ffffff" stroke="none"/>
    <path d="M110 53 Q120 44 130 53" fill="none" stroke="#5a3a2e" stroke-width="3" stroke-linecap="round"/>
  </g>
  <g id="mouth_closed">
    <path d="M91 77 Q95.5 82 100 77 Q104.5 82 109 77" fill="none" stroke="#5a3a2e" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>
  </g>
  <g id="mouth_open">
    <path d="M90 75 Q100 73 110 75 Q108 87 100 87 Q92 87 90 75 Z" fill="#9e2a2b" stroke="#5a3a2e" stroke-width="2.4" stroke-linejoin="round"/>
    <path d="M94 83 Q100 80 106 83 Q104 86.5 100 86.5 Q96 86.5 94 83 Z" fill="#ff758f" stroke="none"/>
  </g>
</g>
</svg>'''

CHIBI_GIRL_SVG = r'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 -40 200 340" data-skel="2">
<defs>
  <linearGradient id="chibiGirlHair" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#ffd859"/>
    <stop offset="1" stop-color="#e5a932"/>
  </linearGradient>
</defs>
<g id="leg_l" stroke="#5a3a2e" stroke-width="3" stroke-linejoin="round" stroke-linecap="round">
  <path d="M85 214 L98 214 L96 254 L86 254 Z" fill="#ffe0cc"/>
  <path d="M86 252 L96 252 L96 278 L85 278 Z" fill="#ffffff"/>
  <path d="M73 294 Q72 280 86 276 L97 276 Q99 286 97 294 Z" fill="#3d2b24"/>
  <path d="M84 277 L97 279" stroke="#5a3a2e" stroke-width="2.2"/>
  <path d="M72 292 L98 292 L97 296 L73 296 Z" fill="#ffffff"/>
</g>
<g id="leg_r" stroke="#5a3a2e" stroke-width="3" stroke-linejoin="round" stroke-linecap="round">
  <path d="M102 214 L115 214 L114 254 L104 254 Z" fill="#ffe0cc"/>
  <path d="M104 252 L114 252 L115 278 L104 278 Z" fill="#ffffff"/>
  <path d="M103 294 Q101 286 103 276 L114 276 Q128 280 127 294 Z" fill="#3d2b24"/>
  <path d="M103 279 L116 277" stroke="#5a3a2e" stroke-width="2.2"/>
  <path d="M102 292 L128 292 L127 296 L103 296 Z" fill="#ffffff"/>
</g>
<g id="body" stroke="#5a3a2e" stroke-width="3" stroke-linejoin="round" stroke-linecap="round">
  <!-- Long back hair behind torso and arms (tapered softly so it never looks boxy) -->
  <path d="M58 84 Q52 122 56 154 Q66 168 80 158 Q90 168 100 160 Q110 168 120 158 Q134 168 144 154 Q148 122 142 84 Z" fill="#e5a932"/>
  <path d="M64 98 Q60 128 63 148 M136 98 Q140 128 137 148" fill="none" stroke="#c98d1e" stroke-width="2.4"/>
  <!-- Neck -->
  <rect x="92" y="90" width="16" height="26" rx="6" fill="#f8c6a8"/>
  <!-- Flared Storybook Dress -->
  <path d="M80 114 Q100 108 120 114 L122 152 Q100 156 78 152 Z" fill="#5ca4ea"/>
  <path d="M78 152 Q100 156 122 152 Q138 192 146 226 Q100 240 54 226 Q62 192 78 152 Z" fill="#5ca4ea"/>
  <path d="M112 154 L122 152 Q138 192 146 226 Q130 232 118 233 Z" fill="#3f87d4" stroke="none"/>
  <!-- White Collar & Pinafore Apron -->
  <path d="M86 114 Q100 126 114 114 Q100 110 86 114 Z" fill="#ffffff"/>
  <path d="M84 118 L92 118 L92 152 L82 152 Z" fill="#ffffff"/>
  <path d="M108 118 L116 118 L118 152 L108 152 Z" fill="#ffffff"/>
  <path d="M80 152 H120 Q128 188 130 214 Q100 224 70 214 Q72 188 80 152 Z" fill="#ffffff"/>
  <path d="M80 150 Q100 156 120 150 L122 158 Q100 164 78 158 Z" fill="#ffffff"/>
</g>
<g id="arm_l" stroke="#5a3a2e" stroke-width="3" stroke-linejoin="round" stroke-linecap="round">
  <path d="M84 114 Q68 114 66 134 Q68 144 82 142 Z" fill="#5ca4ea"/>
  <path d="M68 140 Q62 162 63 182 Q66 188 72 184 Q76 166 78 142 Z" fill="#ffe0cc"/>
  <circle cx="66" cy="186" r="7.5" fill="#ffe0cc"/>
</g>
<g id="arm_r" stroke="#5a3a2e" stroke-width="3" stroke-linejoin="round" stroke-linecap="round">
  <path d="M116 114 Q132 114 134 134 Q132 144 118 142 Z" fill="#5ca4ea"/>
  <path d="M132 140 Q138 162 137 182 Q134 188 128 184 Q124 166 122 142 Z" fill="#ffe0cc"/>
  <circle cx="134" cy="186" r="7.5" fill="#ffe0cc"/>
</g>
<g id="head" stroke="#5a3a2e" stroke-width="3" stroke-linejoin="round" stroke-linecap="round">
  <!-- Upper back hair cap (stays above y=88 so chin and neck connect cleanly) -->
  <circle cx="100" cy="40" r="48" fill="#e5a932"/>
  <!-- Cute Round Ears -->
  <circle cx="48" cy="58" r="8.5" fill="#ffe0cc"/>
  <path d="M46 55 Q49 58 46 61" fill="none" stroke="#d99a7e" stroke-width="2"/>
  <circle cx="152" cy="58" r="8.5" fill="#ffe0cc"/>
  <path d="M154 55 Q151 58 154 61" fill="none" stroke="#d99a7e" stroke-width="2"/>
  <!-- Chubby Face -->
  <ellipse cx="100" cy="56" rx="48" ry="43" fill="#ffe0cc"/>
  <path d="M64 82 Q100 99 136 82 Q120 99 100 99 Q80 99 64 82 Z" fill="#f8c6a8" stroke="none"/>
  <!-- Rosy Blush Cheeks -->
  <ellipse cx="67" cy="69" rx="9" ry="5" fill="#ff8fa3" opacity="0.6" stroke="none"/>
  <ellipse cx="133" cy="69" rx="9" ry="5" fill="#ff8fa3" opacity="0.6" stroke="none"/>
  <!-- Tiny Nose -->
  <path d="M98 63 Q100 66 102 63" fill="none" stroke="#d99a7e" stroke-width="2.4"/>
  <!-- Fluffy Bangs & Short Cheek-Framing Side Locks (end at y=102) -->
  <path d="M48 54 Q48 2 100 0 Q152 2 152 54 Q142 32 128 38 Q116 22 100 35 Q84 22 72 38 Q58 32 48 54 Z" fill="url(#chibiGirlHair)"/>
  <path d="M48 50 Q46 84 58 102 Q66 90 62 66 Q58 50 54 44 Z" fill="url(#chibiGirlHair)"/>
  <path d="M152 50 Q154 84 142 102 Q134 90 138 66 Q142 50 146 44 Z" fill="url(#chibiGirlHair)"/>
  <path d="M72 15 Q100 7 128 15" fill="none" stroke="#fff2a6" stroke-width="3.2" stroke-linecap="round"/>
  <!-- Black Ribbon Headband & Cute Bow -->
  <path d="M56 26 Q100 4 144 26 L140 33 Q100 12 60 33 Z" fill="#2d2a32"/>
  <path d="M100 8 L84 -2 Q80 8 88 13 Z M100 8 L116 -2 Q120 8 112 13 Z" fill="#2d2a32"/>
  <circle cx="100" cy="8" r="5" fill="#2d2a32"/>
  <!-- Brows -->
  <g id="brows" fill="none" stroke="#5a3a2e" stroke-width="2.8" stroke-linecap="round">
    <path d="M72 41 Q80 37 87 40"/>
    <path d="M113 40 Q120 37 128 41"/>
  </g>
  <!-- Big Sparkling Kawaii Eyes with Eyelashes -->
  <g id="eyes">
    <ellipse cx="80" cy="57" rx="8.5" ry="10" fill="#ffffff" stroke="#5a3a2e" stroke-width="2.4"/>
    <ellipse cx="80" cy="58" rx="6" ry="7.5" fill="#2d86a8" stroke="none"/>
    <circle cx="80" cy="59" r="3.5" fill="#184e68" stroke="none"/>
    <circle cx="77.5" cy="54" r="2.8" fill="#ffffff" stroke="none"/>
    <circle cx="83" cy="61" r="1.4" fill="#ffffff" stroke="none"/>
    <path d="M70 53 Q80 44 90 53" fill="none" stroke="#5a3a2e" stroke-width="3" stroke-linecap="round"/>
    <path d="M70 51 L66 47 M73 48 L70 44" fill="none" stroke="#5a3a2e" stroke-width="2.2" stroke-linecap="round"/>
    <ellipse cx="120" cy="57" rx="8.5" ry="10" fill="#ffffff" stroke="#5a3a2e" stroke-width="2.4"/>
    <ellipse cx="120" cy="58" rx="6" ry="7.5" fill="#2d86a8" stroke="none"/>
    <circle cx="120" cy="59" r="3.5" fill="#184e68" stroke="none"/>
    <circle cx="117.5" cy="54" r="2.8" fill="#ffffff" stroke="none"/>
    <circle cx="123" cy="61" r="1.4" fill="#ffffff" stroke="none"/>
    <path d="M110 53 Q120 44 130 53" fill="none" stroke="#5a3a2e" stroke-width="3" stroke-linecap="round"/>
    <path d="M130 51 L134 47 M127 48 L130 44" fill="none" stroke="#5a3a2e" stroke-width="2.2" stroke-linecap="round"/>
  </g>
  <g id="mouth_closed">
    <path d="M93 77 Q100 83 107 77" fill="none" stroke="#5a3a2e" stroke-width="2.6" stroke-linecap="round"/>
  </g>
  <g id="mouth_open">
    <path d="M90 75 Q100 73 110 75 Q108 87 100 87 Q92 87 90 75 Z" fill="#9e2a2b" stroke="#5a3a2e" stroke-width="2.4" stroke-linejoin="round"/>
    <path d="M94 83 Q100 80 106 83 Q104 86.5 100 86.5 Q96 86.5 94 83 Z" fill="#ff758f" stroke="none"/>
  </g>
</g>
</svg>'''

PAPER_SVG = r'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 -40 200 340" data-skel="2">
<g id="leg_l">
  <rect x="85" y="196" width="14" height="82" rx="4" fill="#6b705c"/>
  <path d="M72 296 Q74 276 90 276 L99 276 L99 296 Z" fill="#b56576"/>
  <path d="M74 292 H99" stroke="#f4f1de" stroke-width="2" stroke-dasharray="4 3"/>
</g>
<g id="leg_r">
  <rect x="103" y="196" width="14" height="82" rx="4" fill="#585d4b"/>
  <path d="M102 296 L102 276 L112 276 Q128 276 130 296 Z" fill="#b56576"/>
  <path d="M102 292 H128" stroke="#f4f1de" stroke-width="2" stroke-dasharray="4 3"/>
</g>
<g id="body">
  <rect x="92" y="92" width="16" height="24" rx="4" fill="#e6ccb2"/>
  <path d="M71 117 L131 117 L137 204 L67 204 Z" fill="#000" opacity=".14"/>
  <path d="M68 114 L128 114 L134 200 L64 200 Z" fill="#e07a5f"/>
  <path d="M74 120 L122 120 L127 194 L71 194 Z" fill="none" stroke="#f4f1de" stroke-width="2" stroke-dasharray="5 4"/>
  <circle cx="100" cy="144" r="7" fill="#f2cc8f"/>
  <circle cx="100" cy="170" r="7" fill="#f2cc8f"/>
</g>
<g id="arm_l">
  <path d="M76 122 L62 184 L74 186 L86 126 Z" fill="#f2cc8f"/>
  <path d="M76 126 L66 178" fill="none" stroke="#f4f1de" stroke-width="2" stroke-dasharray="4 4"/>
  <circle cx="67" cy="186" r="7" fill="#ede0d4"/>
</g>
<g id="arm_r">
  <path d="M124 122 L138 184 L126 186 L114 126 Z" fill="#e0b879"/>
  <path d="M124 126 L134 178" fill="none" stroke="#f4f1de" stroke-width="2" stroke-dasharray="4 4"/>
  <circle cx="133" cy="186" r="7" fill="#e6ccb2"/>
</g>
<g id="head">
  <circle cx="103" cy="60" r="46" fill="#000" opacity=".14"/>
  <circle cx="100" cy="57" r="46" fill="#ede0d4"/>
  <path d="M52 52 Q54 6 100 6 Q146 6 148 52 Q128 32 100 36 Q72 32 52 52 Z" fill="#3d405b"/>
  <path d="M70 16 Q100 10 130 16" fill="none" stroke="#f2cc8f" stroke-width="2" stroke-dasharray="4 4"/>
  <ellipse cx="70" cy="70" rx="7" ry="4" fill="#e07a5f" opacity=".35"/>
  <ellipse cx="130" cy="70" rx="7" ry="4" fill="#e07a5f" opacity=".35"/>
  <g id="brows" fill="none" stroke="#3d405b" stroke-width="3" stroke-linecap="round">
    <path d="M72 46 Q80 42 88 46"/><path d="M112 46 Q120 42 128 46"/>
  </g>
  <g id="eyes">
    <circle cx="80" cy="60" r="5" fill="#2b2d42"/><circle cx="120" cy="60" r="5" fill="#2b2d42"/>
  </g>
  <g id="mouth_closed">
    <path d="M90 78 Q100 85 110 78" fill="none" stroke="#b56576" stroke-width="3" stroke-linecap="round"/>
  </g>
  <g id="mouth_open">
    <ellipse cx="100" cy="80" rx="8" ry="6" fill="#b56576"/>
  </g>
</g>
</svg>'''
