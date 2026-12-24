from mkscene import mk
mk('admit',381,409,'''      <g data-clip><rect x="-200" y="-300" width="1610" height="1112" rx="94" fill="#000" fill-opacity=".19" filter="url(#ad-b)" transform="translate(0 40)"/></g>
      <rect x="-200" y="-300" width="1611" height="1113" rx="94" fill="#fefefe"/>
      <g data-cam="dlg"><text x="215.5" y="197" text-anchor="end" style="font-variation-settings:'opsz' 32" font-family="Inter VF" font-size="108.2" font-weight="400" letter-spacing="-.3" fill="#5f6368">standup</text>
      <text x="31.8" y="592.4" style="font-variation-settings:'opsz' 32" font-family="Inter VF" font-size="136.6" font-weight="590" letter-spacing="-2.2" fill="#1a73e8">View all</text></g>
      <g id="ad-pill"><rect width="584" height="272" rx="136" fill="#e8f0fe"/><text x="117" y="183.4" style="font-variation-settings:'opsz' 32" font-family="Inter VF" font-size="130" font-weight="590" letter-spacing="-1.4" fill="#1a73e8">Admit</text></g>
      <g data-bot="hand" data-fill="#000"/>''',js='      const [x, y, w, h] = RT.at(RT.T.pillm, f); pill.setAttribute("transform", `translate(${x} ${y}) scale(${w / 584} ${(h + 1.5) / 272})`);',pre='\n    const pill = document.getElementById("ad-pill");',defs='<filter id="ad-b" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="62"/></filter>')
