const $=id=>document.getElementById(id);
const esc=t=>String(t||'').replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/"/g,'&quot;');
const ALIAS=D.alias||{};          // dezelfde persoon op een tweede plek
const UNKNOWN=D.onbekend||{};
const gen=n=>31-Math.clz32(n);
// de takken komen uit data/config.json (standaard de grootouders, of de overgrootouders als er daar vijf of meer van bekend zijn)
const PALET=['#e77a61','#e9ac61','#b6cc6f','#5fb4a0','#58a2d0','#5e74d5','#a677d2','#dc6d93'], MENG={2:'#d6c968',3:'#af91e5',4:'#e8995c',5:'#88d394',6:'#5899e3',7:'#d877c9'};
const TAKKEN=D.takken||[], TAK=Object.fromEntries(TAKKEN), KLEUR=Object.fromEntries(TAKKEN.map(([k],i)=>[k,PALET[(TAKKEN.length>4?i:i*2+(i>1?1:0))%8]]));
Object.entries(KLEUR).forEach(([k,v])=>document.documentElement.style.setProperty('--b'+k,v));
const takNr=n=>{for(let m=n;m>1;m>>=1) if(TAK[m]) return m; return 0};
const kleur=n=>KLEUR[takNr(n)]||MENG[n]||'#3853ae';
const tk=n=>'--tak:'+(takNr(n)?'var(--b'+takNr(n)+')':'var(--gold)');
const real=n=>ALIAS[n]||n;
function get(n){
  const r=real(n), p=D.p[r];
  if(p) return {n,r,name:p[0],b:p[1],d:p[2],pl:p[3],job:p[4],fact:p[5],st:p[6],src:p[7],ghost:false};
  const kv=D.kv[n>>1], nm=kv&&kv[n&1];
  return nm?{n,r:n,name:nm,b:'',d:'',pl:'',job:'',fact:'',st:'',src:[],ghost:true}:null;
}
const BEGIN=(D.p[1]||['het begin'])[0];
const yr=s=>{const m=(s||'').match(/\d{4}/g);return m?((s.includes('±')?'±':'')+m[m.length-1]):''};
const years=q=>{const b=yr(q.b),d=yr(q.d);return b&&d?b+'–'+d:b?'* '+b:d?'† '+d:''};
const van=n=>D.s.filter(s=>s[3].includes(n)||s[3].includes(real(n)));
/* Elk verhaal hoort bij één hoofdpersoon: die draagt de stip en de tekst, de anderen krijgen een verwijzing.
   s = [rubriek, titel, tekst, personen, bronnen, niveau (3 bijzonder, 2 verhaal, 1 aantekening), hoofdpersoon, tijdlijn, stukken, jaar, beelden] */
const hoofd=s=>real(s[6]), opNiveau=(a,b)=>b[5]-a[5];
const stories=n=>van(n).filter(s=>hoofd(s)===real(n)).sort(opNiveau);
const genoemd=n=>van(n).filter(s=>hoofd(s)!==real(n)).sort(opNiveau);
const NIVEAU=['','Aantekening','Verhaal','Bijzonder verhaal'];
// tekens in schermpixels, gelijk in cirkel, blad en lijst
const STER=[...Array(10)].map((_,i)=>{const r=i%2?2:4.7,a=i*Math.PI/5;return (r*Math.sin(a)).toFixed(2)+' '+(-r*Math.cos(a)).toFixed(2)}).join('L');
const TEKEN=['','<circle r="2.9" fill="#ffffff" stroke="#141826" stroke-width="1.3"/>',
  '<circle r="4" fill="#141826" stroke="#ffffff" stroke-width="1.7"/>',
  `<circle r="6" fill="#141826" stroke="#ffffff" stroke-width="1"/><path d="M${STER}Z" fill="#f0c97c"/>`];
const TEKENR=[0,3.55,4.85,6.5];
const merk=l=>`<svg class="mk" viewBox="-7 -7 14 14" role="img" aria-label="${NIVEAU[l]}">${TEKEN[l]}</svg>`;
const sibs=n=>D.sib[real(n)];
const WORD=['','vader','grootvader','overgrootvader','betovergrootvader','oudvader','oudgrootvader','oudovergrootvader','oudbetovergrootvader'];
function relation(n){
  if(n===1) return 'Hier begint de boom';
  const g=gen(n), f=!(n&1);
  let w=g<WORD.length?WORD[g]:'voorvader';
  if(!f) w=w.replace('vader','moeder');
  return w[0].toUpperCase()+w.slice(1)+(g>8?', '+g+' generaties terug':'')+(takNr(n)?', kant '+esc(TAK[takNr(n)]):'');
}
const first=q=>{const m=(q.fact||'').match(/^Roepnaam (\S+)/);return m?m[1]:q.name.split(' ')[0]};
const chip=n=>{const q=get(n);return q?`<button class="chip" data-n="${n}">${esc(q.name)}</button>`:''};
const jump=r=>D.p[r]?r:Number(Object.keys(ALIAS).find(k=>ALIAS[k]===r)||r);

/* De cirkel. Persoon in het midden, daaromheen de ouders (vader boven, moeder onder) en de grootouders met naam.
   Alle oudere generaties staan er zonder naam omheen; elke ring is smaller dan de vorige. */
let cur=0, root=1, frame=0, bezig=false;
const VB=404, RMAX=200, DRAAI=90;
let MIDDEN=30, OUDER=95, GROOT=139;          // bij grotere letters worden de ringen met namen breder, zie ringen()
const P2=(rad,a)=>[rad*Math.sin(a*Math.PI/180),-rad*Math.cos(a*Math.PI/180)];
const under=(m,n)=>{const k=gen(m)-gen(n);return k>=0&&(m>>k)===n};
const rustig=()=>matchMedia('(prefers-reduced-motion: reduce)').matches;
let extra=null;
function known(){return extra||(extra=slots().concat([1]).filter(n=>get(n)))}
const memo=f=>{const c=new Map(), g=n=>{if(!c.has(n))c.set(n,f(n));return c.get(n)};g.leeg=()=>c.clear();return g};
const maxDepth=memo(n=>known().reduce((K,m)=>under(m,n)?Math.max(K,gen(m)-gen(n)):K,1));
const bekend=memo(n=>!!get(n)), lijnen=memo(n=>[2*n,2*n+1].reduce((t,x)=>t+(bekend(x)?lijnen(x):0),0)||1);
const stipNiveau=memo(n=>{const q=get(n);return q&&!q.ghost&&!ALIAS[n]&&stories(n).length?stories(n)[0][5]:0});
function radius(k,K){            // binnen- en buitenstraal van ring k, als er K ringen zijn
  if(k===1) return [MIDDEN,OUDER];
  if(k===2) return [OUDER,GROOT];
  const f=.8, w=Math.min(15,(RMAX-GROOT)*(1-f)/(1-f**Math.max(1,K-2))), tot=i=>GROOT+w*(1-f**i)/(1-f);
  return [tot(k-3),tot(k-2)];
}
// plek van vak n als persoon r in het midden staat
function place(n,r,K){
  const g=gen(n), gr=gen(r), k=g-gr;
  if(under(n,r)){
    if(!k) return {a0:-180,a1:180,r0:0,r1:MIDDEN};
    const d=Math.min(k,8), m=k>8?n>>(k-8):n, [r0,r1]=radius(k,K);
    let da=360/(1<<d), a0=-180+(m-(r<<d))*da;
    // vanaf ring 9 even breed als het kind; zijn beide ouders bekend, dan verdeeld naar het aantal lijnen erachter
    for(let j=k-9;j>=0;j--){const x=n>>j; if(bekend(x^1)){const e=lijnen(x), f=lijnen(x^1); if(x&1)a0+=da*f/(e+f); da*=e/(e+f)}}
    return {a0:a0+DRAAI,a1:a0+da+DRAAI,r0,r1};
  }
  // buiten de gekozen tak: dichtklappen
  const pos=x=>(x-(1<<gen(x)))/(1<<gen(x)), f=pos(n), w=1/(1<<g), fr=pos(r), wr=1/(1<<gr);
  const cl=v=>DRAAI-180+360*Math.max(0,Math.min(1,(v-fr)/wr));
  if(k<=0) return {a0:cl(f),a1:cl(f+w),r0:0,r1:0};
  const [r0,r1]=radius(k,Math.max(K,k));
  return {a0:cl(f),a1:cl(f+w),r0,r1};
}
function path(s){
  if(s.r1-s.r0<.3||s.a1-s.a0<.02) return '';
  const a1=s.a0+Math.min(s.a1-s.a0,359.99), big=a1-s.a0>180?1:0;
  const p=(r,a)=>P2(r,a).map(v=>v.toFixed(2)).join(' ');
  return `M${p(s.r0,s.a0)}A${s.r0} ${s.r0} 0 ${big} 1 ${p(s.r0,a1)}L${p(s.r1,a1)}A${s.r1} ${s.r1} 0 ${big} 0 ${p(s.r1,s.a0)}Z`;
}
function slots(){
  const o=[];for(let n=2;n<256;n++)o.push(n);
  Object.keys(D.p).map(Number).concat(Object.keys(ALIAS).map(Number),Object.keys(D.kv).flatMap(k=>[2*k,2*k+1])).filter(n=>n>=256&&get(n)).forEach(n=>o.push(n));
  return [...new Set(o)];
}
// alle vakken die bij middelpunt r zichtbaar zijn, ook de lege plekken van ouders en grootouders
const visible=memo(r=>[...new Set(known().filter(m=>m!==r&&under(m,r)).concat([2*r,2*r+1,4*r,4*r+1,4*r+2,4*r+3]))]);
/* namen */
function names(q){
  const t=q.name.replace(/[()]/g,'').split(' ');
  let i=t.findIndex((w,j)=>j>0&&/^(van|de|den|der|ten|ter|du)$/i.test(w));
  if(i<0) i=t.length-1;
  return [first(q), i>0?t.slice(i).join(' '):''];
}
let maat=0;
const px1=()=>{if(!maat){const r=$('fan').getBoundingClientRect();maat=Math.max(1,Math.min(r.width,r.height))/VB}return maat};   // schermpixels per eenheid
// tekstgrootte van het toestel: 1 = gewoon (16 px)
let tekst=0;
const letter=()=>tekst||(tekst=parseFloat(getComputedStyle(document.documentElement).fontSize)/16);
function ringen(){const f=Math.max(0,Math.min(1,(letter()/px1()-1.05)/.6));MIDDEN=30+4*f;OUDER=95+14*f;GROOT=139+28*f}
/* telefoon: de cirkel zo groot dat wat eronder staat helemaal past, of dat de rand van het scherm tussen twee regels valt */
function passend(){
  const R=$('rol'), E=$('eerst'), zet=(k,v)=>E.style.setProperty(k,v);
  if(!smal()){E.removeAttribute('style');R.style.removeProperty('--eerst');return}
  const hoog=R.clientHeight; if(!hoog) return;
  const top=innerWidth-12, laag=Math.min(top,248), wens=Math.min(top,Math.max(laag,hoog*.6)), K=$('kaart');
  const vast=['naarverhaal','legenda','bediening'].reduce((t,i)=>{const e=$(i), c=getComputedStyle(e);return t+(e.hidden?0:e.offsetHeight+parseFloat(c.marginTop)+parseFloat(c.marginBottom))},parseFloat(getComputedStyle($('stage')).paddingTop));
  let fan=hoog-vast-K.offsetHeight, over=0;
  if(fan<laag){                              // past niet: kies de snede tussen twee onderdelen van de kaart die het dichtst bij de gewenste maat ligt
    const y0=$('fan').getBoundingClientRect(), boven0=y0.top-R.getBoundingClientRect().top+R.scrollTop;
    const snede=[...document.querySelectorAll('#bediening button:not([hidden])'),...K.children].map(e=>hoog-boven0-(e.getBoundingClientRect().bottom-y0.bottom)-1).filter(f=>f>=laag&&f<=top).sort((a,b)=>Math.abs(a-wens)-Math.abs(b-wens));
    fan=snede.length?snede[0]:Math.min(top,Math.max(laag,hoog-vast));
  }else{
    over=fan-top; fan=Math.min(fan,top);
    const kop=cur===1&&$('persoon').querySelector('h3'), nodig=kop?kop.getBoundingClientRect().bottom-$('persoonpag').getBoundingClientRect().top+8:1e4;
    over=over>nodig?nodig:0;                 // ruimte genoeg: het kopje van wat eronder volgt alvast laten zien
  }
  zet('--fan',Math.floor(fan)+'px'); zet('--eerst',over?hoog-Math.ceil(over)+'px':'100%');
  maat=0;
}
const pen=document.createElement('canvas').getContext('2d');
const wijd=memo(t=>{pen.font='400 100px FE,Georgia,serif';return pen.measureText(t).width/100});
const knip=sn=>{const i=sn.lastIndexOf(' ');return i>0?[sn.slice(0,i),sn.slice(i+1)]:null};
const helft=sn=>{const w=sn.split(' ');if(w.length<4)return [];const l=i=>w.slice(0,i).join(' ').length, i=w.map((_,i)=>i).slice(1).sort((a,b)=>Math.abs(2*l(a)-sn.length)-Math.abs(2*l(b)-sn.length))[0];return [[w.slice(0,i).join(' '),w.slice(i).join(' ')]]};
// manieren om een naam over regels te verdelen
const splits=(fn,sn)=>helft(sn).map(h=>[fn,...h]).concat([[fn,sn].filter(Boolean)],knip(sn)?[[fn,...knip(sn)],[fn+' '+knip(sn)[0],knip(sn)[1]]]:[]);
// inkt met het hoogste contrast op de kleur zoals die op de achtergrond uitkomt
const licht=c=>{const v=c.map(x=>{x/=255;return x<=.03928?x/12.92:((x+.055)/1.055)**2.4});return .2126*v[0]+.7152*v[1]+.0722*v[2]};
const rgb=h=>[1,3,5].map(i=>parseInt(h.slice(i,i+2),16));
const inkt=(n,r)=>{const a=+dekking(n,r), L=licht(rgb(kleur(n)).map((c,i)=>c*a+[243,241,236][i]*(1-a)));return (L+.05)/.069>.97/(L+.05)?'#141826':'#fffaf0'};
const LEEG='#5b6070';                        // inkt voor 'onbekend'
const regel=(t,y,fs)=>`<tspan x="0" y="${y.toFixed(2)}" font-size="${fs.toFixed(2)}">${esc(t)}</tspan>`;
// namen van ouders (recht) en grootouders (met de ring mee); de letter volgt de tekstgrootte van het toestel zolang het past
const naamPx=p=>p*letter()*Math.max(1,px1()*.8)/px1();
function namen(){
  const S=px1();
  let h='';
  [2,3].forEach(i=>{                         // vader boven, moeder onder
    const n=2*root+i-2, q=get(n), op=i===2?-1:1, ink=q?inkt(n,root):LEEG, l=q?teken(n):0, ster=l?2*TEKENR[l]*maatT(l)/S+5:0;
    const blok=t=>{                          // grootste letter waarbij elke regel binnen het halfrond past, zo veel mogelijk in het midden
      for(let fs=naamPx(21);;fs*=.97){
        const hoog=t.length*fs*1.08, vrij=OUDER-MIDDEN-6-hoog-ster;
        for(const u of [.5,.4,.3,.2,.1,0]){
          const y0=MIDDEN+3+Math.max(0,vrij)*u, top=op<0?-y0-hoog:y0, ys=y0+hoog+ster/2;
          if(fs<4||vrij>=0&&t.every((r,j)=>[.2,.95].every(z=>Math.hypot(wijd(r)*fs/2,top+(j+z)*fs*1.08)<OUDER-4))&&(!l||ys+ster/2<OUDER-1)) return {fs,t,top,ys:op*ys};
        }
      }};
    const b=(q?splits(...names(q)):[['onbekend']]).map(blok).sort((a,b)=>b.fs-a.fs||a.t.length-b.t.length)[0];
    h+=`<text fill="${ink}">${b.t.map((r,j)=>regel(r,b.top+(j*1.08+.88)*b.fs,q?b.fs:Math.min(b.fs,naamPx(15)))).join('')}</text>`;
    if(l) h+=stip(n,0,b.ys);
  });
  for(let n=4*root;n<4*root+4;n++){          // grootouders: twee regels langs de ring
    const q=get(n); if(!q&&!get(n>>1)) continue;
    const s=place(n,root,maxDepth(root)), am=(s.a0+s.a1)/2, om=Math.cos(am*Math.PI/180)<0, [fn,sn]=q?names(q):['onbekend',''], mid=(OUDER+GROOT)/2;
    const l0=q?teken(n):0, kap=(l0?66:80)*Math.PI/180;
    const krimp=(t,fs)=>{while(t.some(l=>wijd(l)*fs>(mid-(t.length-1)*fs*.55-fs*.35)*kap))fs*=.97;return fs};
    const past=t=>krimp(t,Math.min(naamPx(q?19:15),...t.map(l=>mid*kap/wijd(l)),(GROOT-OUDER-7)/(t.length*1.1))), t=splits(fn,sn).sort((a,b)=>past(b)-past(a)||a.length-b.length)[0], fs=past(t);
    t.forEach((l,j)=>{                       // boven leest de bovenste regel buiten, onder juist binnen
      const v=((t.length-1)/2-j)*fs*1.1, r=om?mid-v+fs*.35:mid+v-fs*.35, d=l0?(om?-1:1)*5:0, p=a=>P2(r,a+d).map(x=>x.toFixed(2)).join(' '), id='g'+n+j;
      h+=`<path id="${id}" fill="none" d="M${p(om?s.a1:s.a0)}A${r.toFixed(2)} ${r.toFixed(2)} 0 0 ${om?0:1} ${p(om?s.a0:s.a1)}"/><text font-size="${fs.toFixed(2)}" fill="${q?inkt(n,root):LEEG}"><textPath href="#${id}" startOffset="50%">${esc(l)}</textPath></text>`;
    });
    if(l0){const w=Math.max(...t.map(wijd))*fs/2, a=am+(om?1:-1)*((w+(TEKENR[l0]*maatT(l0)+8)/S)/mid*180/Math.PI-5);h+=stip(n,...P2(mid,a))}
  }
  return h;
}
/* verhalen in de cirkel: ster = bijzonder, stip = gewoon verhaal. Een aantekening is een klein ringetje:
   niet in de hele cirkel, wel als er iemand anders in het midden staat en het vak groot genoeg is. */
function teken(n){
  const l=stipNiveau(n); if(l!==1) return l;
  if(root===1) return 0; if(gen(n)-gen(root)<3) return 1;
  const s=place(n,root,maxDepth(root)); return s.r1-s.r0>7&&(s.a1-s.a0)*Math.PI/180*s.r0>11?1:0;
}
let plekken=[];                              // [nummer, x, y, straal] van elk getekend teken
const maatT=l=>Math.max(.9,Math.min(1.45,px1()*.95))*(l===3?1.08:.92)*(1+Math.max(0,letter()-1)*.4);
function stip(n,x,y){const l=teken(n), m=maatT(l)/px1();plekken.push([n,x,y,TEKENR[l]*m]);return `<g transform="translate(${x.toFixed(2)} ${y.toFixed(2)}) scale(${m.toFixed(3)})">${TEKEN[l]}</g>`}
function tekens(){                           // buitenste ringen: op hun eigen plek, en waar ze elkaar raken een klein stukje uit elkaar
  const K=maxDepth(root), S=px1();
  let l=visible(root).filter(n=>gen(n)-gen(root)>2&&teken(n)).map(n=>{const s=place(n,root,K),[x,y]=P2((s.r0+s.r1)/2,(s.a0+s.a1)/2);return {n,x,y,ox:x,oy:y,r:TEKENR[teken(n)]*maatT(teken(n))/S}});
  // een ringetje dat een ander teken zou raken, blijft weg
  l=l.filter(a=>teken(a.n)>1||!l.some(b=>b!==a&&(teken(b.n)>1||b.n<a.n)&&Math.hypot(a.x-b.x,a.y-b.y)<a.r+b.r+1));
  for(let i=0;i<60;i++){
    for(const a of l) for(const b of l) if(a.n<b.n){
      let dx=b.x-a.x, dy=b.y-a.y, d=Math.hypot(dx,dy)||.01, te=(a.r+b.r+.5/S)-d; if(te<=0) continue;
      if(d<.1){dx=1;dy=0;d=1} te*=.5/d; a.x-=dx*te;a.y-=dy*te;b.x+=dx*te;b.y+=dy*te}
    for(const a of l){a.x+=(a.ox-a.x)*.04;a.y+=(a.oy-a.y)*.04;const d=Math.hypot(a.x,a.y),m=Math.max(GROOT+a.r+.5,Math.min(203-a.r,d));a.x*=m/d;a.y*=m/d}
  }
  return l.sort((a,b)=>teken(a.n)-teken(b.n)).map(a=>stip(a.n,a.x,a.y)).join('');
}
const dekking=(n,r)=>{const q=get(n), k=gen(n)-gen(r);return (k===1?1:k===2?.96:(q.ghost?.3:(q.st==='W'||q.st==='D')?.6:1)*(k%2?1:.84)).toFixed(2)};
const vulling=(n,r)=>!bekend(n)?'fill="#1418260d"':n===1?'fill="url(#kind)"':`fill="${kleur(n)}" fill-opacity="${dekking(n,r)}"`;
// heel smalle vakken krijgen een dunnere rand, anders blijft er geen kleur over
const segment=(n,s,r)=>{const b=Math.min((s.a1-s.a0)*Math.PI/180*s.r1,s.r1-s.r0);return `<path d="${path(s)}" ${vulling(n,r)}${b<5&&b>.01?` stroke-width="${(b*.18).toFixed(2)}"`:''} data-f="${n}"/>`};
function centre(){
  const q=get(root), [fn,sn]=names(q), lines=(sn.length>9&&knip(sn)?[fn,...knip(sn)]:[fn,sn]).filter(Boolean), R=MIDDEN;
  const past=l=>Math.min(naamPx(20),(l.length>2?1.6:1.74)*R/Math.max(...l.map(wijd)),1.4*R/(l.length*1.1)); let fs=past(lines);
  if(fs*px1()<13*letter()&&!/\.$/.test(fn)){lines.length=1;fs=past(lines)}      // de volledige naam staat op de kaart eronder
  return `<circle cx="0" cy="0" r="${R-1.5}" fill="${root===1?'#fffdf8':kleur(root)}" stroke="${root>1?'#ffffff':'#3853ae'}" stroke-width="${root>1?2.6:1.8}" data-f="${root}"/>`
    +`<text font-size="${fs.toFixed(1)}" fill="#141826">${lines.map((l,i)=>regel(l,(i-(lines.length-1)/2)*fs*1.1+fs*.34,fs)).join('')}</text>`;
}
/* lagen: vakken, aanwijzen, namen, tekens, midden */
function lagen(v,n,s,m){
  const rand=Math.min(1.1,1.8/px1()).toFixed(2);
  const half=`<defs><linearGradient id="kind" x1="0" y1="0" x2="0" y2="1"><stop offset=".1" stop-color="${MENG[2]}"/><stop offset=".9" stop-color="${MENG[3]}"/></linearGradient></defs>`;
  const kloof=root===1?`<path d="M-205 0H${-MIDDEN+1.5}M${MIDDEN-1.5} 0H205" stroke="#f3f1ec" stroke-width="4.2" fill="none"/>`:'';
  $('fan').innerHTML=half+`<g id="vakken" stroke="#f3f1ec" stroke-width="${rand}">${v}</g><g pointer-events="none">${kloof}</g><g id="wijs" fill="none" stroke="#141826" stroke-width="${(3/px1()).toFixed(2)}" pointer-events="none"></g><g id="namen" pointer-events="none">${n}</g><g id="stippen" pointer-events="none">${s}</g><g id="midden">${m}</g>`;
}
function drawFan(){
  ringen(); const K=maxDepth(root); plekken=[]; wijst=0; tipWeg();
  lagen(visible(root).map(n=>segment(n,place(n,root,K),root)).join(''),namen(),tekens(),centre());
  $('legenda').innerHTML=legenda();
}
function zoomTo(r){              // rustig naar een ander middelpunt
  cancelAnimationFrame(frame); bezig=false;
  if(r===root||rustig()||!$('stage').offsetWidth){root=r;drawFan();return}
  const from=root, K0=maxDepth(from), K1=maxDepth(r);
  root=r; bezig=true; plekken=[]; tipWeg();
  // alleen vakken die in begin- of eindbeeld echt te zien zijn
  const begin=[...new Set([...visible(from),...visible(r),from,r])].map(n=>({n,a:place(n,from,K0)}));
  ringen();                                       // ringbreedtes van het eindbeeld, ook als de cirkel van maat verandert
  const list=begin.map(x=>({...x,b:place(x.n,r,K1)})).filter(x=>path(x.a)||path(x.b));
  lagen(list.map(x=>segment(x.n,x.a,r)).join(''),'','','');
  const V=[...$('vakken').children]; let t0=null;
  const step=now=>{
    t0??=now;
    const t=Math.min(1,(now-t0)/700), e=t<.5?4*t*t*t:1-Math.pow(-2*t+2,3)/2, mix=(x,y)=>x+(y-x)*e;
    if(t===1){bezig=false;drawFan();$('namen').classList.add('op');$('stippen').classList.add('op');return}
    list.forEach((x,i)=>V[i].setAttribute('d',path({a0:mix(x.a.a0,x.b.a0),a1:mix(x.a.a1,x.b.a1),r0:mix(x.a.r0,x.b.r0),r1:mix(x.a.r1,x.b.r1)})));
    frame=requestAnimationFrame(step);
  };
  frame=requestAnimationFrame(step);
}
function knoppen(){              // terug naar het kind, en naar het begin
  const kind=cur>1&&get(cur>>1);
  $('bediening').classList.toggle('leeg',!kind); $('terug').hidden=!kind; $('zfit').hidden=cur<4;
  if(!kind) return;
  $('zfit').lastElementChild.textContent='Naar '+BEGIN.replace(/^(\S\.) /,'$1\u00a0');
  $('terug').lastElementChild.textContent='Terug naar '+names(kind).filter(Boolean).join(' ').replace(/^(\S\.) /,'$1\u00a0');
  // klein cirkeltje: waar in het geheel zijn we?
  const p=(r,a)=>P2(r,a).map(v=>v.toFixed(1)).join(' '), s=place(root,1,maxDepth(1)), m=(s.a0+s.a1)/2, b=Math.min(179,Math.max(12,(s.a1-s.a0)/2));
  $('mini').innerHTML=TAKKEN.map(([k])=>{const s=place(k,1,9);return `<path d="M${p(11,s.a0+5)}A11 11 0 0 1 ${p(11,s.a1-5)}" stroke="${KLEUR[k]}" stroke-width="2.6" fill="none"/>`}).join('')
    +`<path d="${path({a0:m-b,a1:m+b,r0:0,r1:8.5})}" fill="${kleur(root)}" stroke="none"/>`;
}
let melding=0;
function meld(t){
  const m=$('melding'); m.textContent=t; m.classList.add('aan');
  clearTimeout(melding); melding=setTimeout(()=>m.classList.remove('aan'),5000);
}
/* tikken: een teken gaat naar die persoon, een naam naar die ouder of grootouder, het midden een generatie terug.
   Een vak zonder naam hoort bij de grootouder waar het achter ligt. */
const doel=n=>n>>Math.max(0,gen(n)-gen(root)-2);
function raak(e){                // op of vlak bij een ster of stip in de buitenste ringen?
  if(!e.clientX&&!e.clientY) return 0;
  const b=$('fan').getBoundingClientRect(), S=px1(), x=(e.clientX-b.left-b.width/2)/S, y=(e.clientY-b.top-b.height/2)/S, ruim=e.pointerType==='mouse'?3:13;
  if(Math.hypot(x,y)<GROOT-2) return 0;
  const p=plekken.filter(p=>gen(p[0])-gen(root)>2).map(p=>[Math.hypot(p[1]-x,p[2]-y)-p[3]-(teken(p[0])===3?2/S:0),p[0]]).sort((a,b)=>a[0]-b[0])[0];
  return p&&p[0]*S<ruim?p[1]:0;
}
function fanTap(n){
  if(bezig) return;
  if(n===root){if(root>1)terug();return}
  const t=doel(n);
  if(get(t)){go('p'+t);return}
  const kind=get(t>>1);
  meld((UNKNOWN[t]||'Niet gevonden')+': '+(t&1?'moeder':'vader')+' van '+(kind?kind.name:'onbekend')+'.');
}
const terug=()=>pad[idx-1]==='p'+(cur>>1)?gaTerug():go('p'+(cur>>1));
/* aanwijzen met muis of toetsenbord */
let wijst=0;
function wijsAan(n,x,y){
  const g=$('wijs'); if(!g) return;
  if(!n){wijst=0;g.innerHTML='';tipWeg();return}
  const K=maxDepth(root);
  if(n!==wijst){
    let h=''; for(let m=n;m>root;m>>=1) h+=`<path d="${path(place(m,root,K))}"${m===n?'':' opacity=".55"'}/>`;
    g.innerHTML=h; wijst=n;
    const q=get(n), l=stipNiveau(n);
    $('tip').innerHTML=q?`<b>${esc(q.name)}</b>${[relation(n),years(q)].filter(Boolean).join('<br>')}${l?`<br>${merk(l)} ${esc(stories(n)[0][1])}`:''}`:`<b>${esc(UNKNOWN[n]||'Niet gevonden')}</b>`;
  }
  if(x==null){const b=$('fan').getBoundingClientRect(), s=place(n,root,K), p=P2(s.r1*.9,(s.a0+s.a1)/2);x=b.left+b.width/2+p[0]*px1();y=b.top+b.height/2+p[1]*px1()+30}
  const t=$('tip'); t.classList.add('aan');
  const w=t.offsetWidth, hh=t.offsetHeight;
  t.style.transform=`translate(${Math.round(Math.max(8,Math.min(innerWidth-w-8,x+18)))}px,${Math.round(y+22+hh>innerHeight-8?y-hh-16:y+22)}px)`;
}
function tipWeg(){$('tip').classList.remove('aan')}
function toetsen(e){
  if(bezig||e.ctrlKey||e.metaKey||e.altKey) return;
  const l=[2*root,2*root+1,4*root,4*root+1,4*root+3,4*root+2].filter(bekend), i=l.indexOf(wijst);
  if(e.key==='Enter'||e.key===' '){e.preventDefault();if(wijst)fanTap(wijst);return}
  if(e.key==='Backspace'&&cur>1){e.preventDefault();terug();return}
  if(e.key==='Home'){e.preventDefault();go('p1');return}
  const d=/^Arrow(Right|Down)$/.test(e.key)?1:/^Arrow(Left|Up)$/.test(e.key)?-1:0; if(!d||!l.length) return;
  e.preventDefault(); const m=l[i<0?(d>0?0:l.length-1):(i+d+l.length)%l.length];
  wijsAan(m); $('stem').textContent=get(m).name+', '+relation(m);
}
let s0=0, t0=0, glijdt=false;
function opnieuw(){              // draaien, een andere schermmaat of een andere tekstgrootte
  if(glijdt||!$('fan').getBoundingClientRect().width) return;
  maat=tekst=0; passend(); const s=px1(), t=letter(); if(Math.abs(s-s0)<.002&&t===t0) return;
  s0=s; t0=t; cancelAnimationFrame(frame); bezig=false; drawFan();
}
function luister(){
  const f=$('fan');
  f.addEventListener('pointermove',e=>{
    if(e.pointerType!=='mouse'||bezig) return;
    const d=e.target.closest('[data-f]'), n=raak(e)||(d?doel(+d.dataset.f):0);
    wijsAan(n===root?0:n,e.clientX,e.clientY);
  });
  f.addEventListener('pointerleave',()=>{if(wijst)wijsAan(0)}); f.addEventListener('blur',()=>{if(wijst)wijsAan(0)});
  f.addEventListener('click',e=>{const t=!bezig&&raak(e), d=e.target.closest('[data-f]');if(t)go('p'+t);else if(d)fanTap(+d.dataset.f)});
  f.addEventListener('keydown',toetsen);
  $('zfit').addEventListener('click',()=>go('p1')); $('terug').addEventListener('click',terug);
  $('rol').addEventListener('scroll',()=>$('app').classList.toggle('gelezen',$('rol').scrollTop>140),{passive:true});
  if(window.ResizeObserver){const o=new ResizeObserver(opnieuw);[f,$('maat'),$('rol'),$('legenda')].forEach(e=>o.observe(e))}
  window.addEventListener('resize',opnieuw);
  // kader om de cirkel alleen bij bediening met het toetsenbord
  document.addEventListener('pointerdown',()=>$('app').classList.add('muis'),true); document.addEventListener('keydown',()=>$('app').classList.remove('muis'),true);
}
/* de gekozen persoon */
const GLOSS=[[/\bdiaken/i,'Een diaken zorgde in de gereformeerde kerk voor de armen.'],
 [/\bouderling/i,'Een ouderling bestuurde de gereformeerde gemeente mee en hield toezicht op de leden.'],
 [/\bkoster/i,'Een koster zorgde voor het kerkgebouw, vaak naast het werk als schoolmeester of voorzanger.'],
 [/\bkommies/i,'Een kommies was een ambtenaar, vaak bij de belastingen of de douane.'],
 [/dienstbaar/i,'Dienstbaar betekent: in dienst als knecht of meid.'],
 [/bouwman|bouwvrouw/i,'Bouwman of bouwvrouw is een oud woord voor boer of boerin.'],
 [/\bgezworene/i,'Een gezworene had een eed afgelegd en bestuurde een dorp of polder mee. Het was een ambt naast het gewone werk.'],
 [/\bschepen\b/i,'Een schepen zat in de schepenbank: die bestuurde een dorp of stad, sprak recht en legde akten vast.'],
 [/\bschout\b/i,'De schout vertegenwoordigde de heer in een dorp of stad: hij zat de rechtbank voor, handhaafde de orde en vervolgde overtreders.'],
 [/\bschulte|scholtus/i,'Schulte of scholtus is de oostelijke naam voor schout.'],
 [/verwalter/i,'Verwalter betekent waarnemend: iemand die een ambt tijdelijk voor een ander uitoefende.'],
 [/baljuw/i,'De baljuw leidde namens de graaf of een heer de rechtspraak in een hele streek.'],
 [/keurnoot/i,'Een keurnoot zat als getuige naast de schout wanneer een akte of rechtszaak werd behandeld.'],
 [/dijkgraaf/i,'De dijkgraaf was de voorzitter van een polder- of waterschapsbestuur.'],
 [/heemraad/i,'Een heemraad zat in het bestuur van een polder of waterschap en hield toezicht op dijken, sluizen en sloten.'],
 [/waarsman/i,'Een waarsman was een bestuurder van een polder of waterschap.'],
 [/waartman/i,'Wat een waartman precies deed, is niet zeker. Waarschijnlijk werkte hij in de waarden, het buitendijkse land langs de rivier.'],
 [/buurmeester|buurtmeester/i,'Een buurmeester bestuurde een buurschap en de grond die de buren samen gebruikten, meestal een jaar lang.'],
 [/armmeester|heilige-?geestmeester/i,'Een armmeester of heilige-geestmeester beheerde het geld en brood voor de armen.'],
 [/kerkmeester/i,'Een kerkmeester beheerde het kerkgebouw en het geld van de kerk.'],
 [/\bgaarder/i,'Een gaarder inde belastingen, in Holland onder meer die op trouwen en begraven.'],
 [/collecteur/i,'Een collecteur haalde belastingen of accijnzen op.'],
 [/ontvanger/i,'Een ontvanger inde gelden, meestal belastingen.'],
 [/rentmeester/i,'Een rentmeester beheerde goederen en geld voor een eigenaar of de overheid.'],
 [/\bpander/i,'Een pander was een gerechtsdienaar die onder meer beslag legde bij wie niet betaalde.'],
 [/beziender/i,'Een beziender was een controleur die goederen nakeek, onder meer bij een tol.'],
 [/procureur/i,'Een procureur trad bij de rechtbank op namens een partij, ongeveer zoals een advocaat.'],
 [/pensionaris/i,'Een pensionaris was de juridisch adviseur en woordvoerder van een stad.'],
 [/\bassessor/i,'Een assessor was bijzitter of plaatsvervanger in een bestuur of rechtbank.'],
 [/leenman/i,'Een leenman had grond of een recht in leen van een heer, en moest dat bij elke opvolging opnieuw laten bevestigen.'],
 [/\bknaap\b/i,'Een knaap was een man van adel die (nog) geen ridder was.'],
 [/\bmeijer\b/i,'Een meijer pachtte en beheerde een boerderij voor de eigenaar.'],
 [/tiendpachter/i,'Een tiendpachter huurde het recht om de tienden te innen, een tiende deel van de oogst.'],
 [/faktoor/i,'Een faktoor deed zaken als vertegenwoordiger van een koopman.'],
 [/grutter/i,'Een grutter verkocht grutten en andere droge kruidenierswaren.'],
 [/tapper/i,'Een tapper hield een tapperij, een eenvoudig café.'],
 [/kastelein/i,'Een kastelein hield een herberg; in de Middeleeuwen was het ook de beheerder van een kasteel.'],
 [/kuiper/i,'Een kuiper maakte en repareerde houten vaten.'],
 [/veerman/i,'Een veerman zette mensen en goederen over de rivier.'],
 [/loods\b/i,'Een loods bracht schepen veilig door lastig vaarwater.'],
 [/busschieter/i,'Een busschieter bediende het geschut op een schip of in een vesting.'],
 [/veldwachter/i,'De veldwachter was de dorpspolitie.'],
 [/dagloner|daglonerster|dagloonster|daghuurder/i,'Een dagloner werkte per dag, zonder vast dienstverband.'],
 [/wachtmeester/i,'Een wachtmeester was een onderofficier, meestal bij de cavalerie.'],
 [/droogscheerder/i,'Een droogscheerder schoor geweven wollen stof glad.'],
 [/wolscheider/i,'Een wolscheider sorteerde wol op kwaliteit.'],
 [/wolkaarder|schrobbelaar/i,'Een wolkaarder kamde ruwe wol uit voor het spinnen; een schrobbelaar deed de eerste, grove bewerking.'],
 [/\bvlaker/i,'Een vlaker klopte wol schoon.'],
 [/vachtbloter/i,'Een bloter haalde de wol van schapenvellen.'],
 [/blekersknecht|bleekersknecht/i,'Een bleker legde linnen of katoen op het veld te bleken.'],
 [/striepjeswerker/i,'Een striepjeswerker weefde waarschijnlijk gestreepte stof.'],
 [/rokjeswever/i,'Een rokjeswever weefde waarschijnlijk stof voor rokken.'],
 [/wieldraaier/i,'Een wieldraaier draaide het grote wiel waarmee garen of touw werd gesponnen.'],
 [/draadtrekker/i,'Een draadtrekker trok metaal tot draad.'],
 [/kabinetwerker/i,'Een kabinetwerker was een meubelmaker.'],
 [/warmoezier/i,'Een warmoezier teelde groenten.'],
 [/kremer/i,'Een kremer was een handelaar die vaak met zijn waar rondtrok.'],
 [/kooijker/i,'Een kooiker beheerde een eendenkooi, waar wilde eenden werden gevangen.'],
 [/olieslager/i,'Een olieslager perste olie uit zaden.'],
 [/melkslijter/i,'Een melkslijter verkocht melk.'],
 [/opperman/i,'Een opperman bracht stenen en specie naar de metselaar.'],
 [/chirurgijn/i,'Een chirurgijn was een heelmeester die het vak in de praktijk leerde en vaak ook schoor.'],
 [/vroedmeester/i,'Een vroedmeester was een mannelijke verloskundige.'],
 [/postiljon/i,'Een postiljon reed de postwagen of bracht de post te paard.'],
 [/\bvoerman/i,'Een voerman vervoerde goederen met paard en wagen.'],
 [/sjouwer/i,'Een sjouwer droeg ladingen, vaak in de haven.'],
 [/herenknecht/i,'Een herenknecht was de huisknecht van een heer.']];
function oudeWoorden(q,r){
  const x=D.det[r]||{}, vrij=[q.fact||''].concat((x.beroep||[]).map(a=>a[1]),(x.weetje||[]).map(a=>a[0])).join(' ')
    .replace(/\b(de|op|zijn|twee|drie|vier|met|alle) schepen\b/gi,'');
  const l=GLOSS.filter(g=>new RegExp(g[0].source).test(vrij)&&!g[0].test(q.job||''));
  return l.length?'<h3>Oude woorden</h3><ul class="woorden">'+l.map(g=>`<li>${g[1]}</li>`).join('')+'</ul>':'';
}
const aantal=(n,een,meer)=>n+' '+(n===1?een:meer);
const bronnen=l=>`<ul class="akt">${l.map(x=>x[0]?`<li><a href="${esc(x[0])}" target="_blank" rel="noopener">${esc(x[1])}</a></li>`:`<li class="zonder">${esc(x[1])}</li>`).join('')}</ul>`;
const alineas=t=>t.split('\n\n').map(a=>`<p>${esc(a)}</p>`).join('');
function ouderKnop(n){
  const q=get(n), wie=n&1?'Moeder':'Vader';
  if(!q) return `<button class="ouder" disabled><small>${wie}</small><b>${esc(UNKNOWN[n]||'niet gevonden')}</b></button>`;
  return `<button class="ouder" data-n="${n}" style="${tk(n)}"><small>${[wie,years(q)].filter(Boolean).join(', ')}</small><b>${esc(q.name)}</b></button>`;
}
function broersZussen(n){
  const s=sibs(n); if(!s) return '';
  const pa=get(2*n), ma=get(2*n+1), tot=s.l.length+s.h;
  let h=`<h3 id="broers">Broers en zussen</h3><p class="klein">Andere kinderen van ${esc(pa?pa.name:'de vader')} en ${esc(ma?ma.name:'de moeder')}, gevonden in openbare bronnen op de namen van beide ouders. Mogelijk niet compleet. Halfbroers en halfzussen staan er niet bij.</p>`;
  if(s.l.length) h+=`<details${s.l.length<=6?' open':''}><summary>${s.h?s.l.length+' van de '+tot+' broers en zussen':aantal(tot,'broer of zus','broers en zussen')}</summary><ul class="sib">${s.l.map(x=>{
    const inhoud=`<b>${esc(x[0])}</b><small>${[x[1],x[2]].filter(Boolean).map(esc).join(', ')}</small>`;
    return `<li>${x[3]?`<a href="${esc(x[3])}" target="_blank" rel="noopener">${inhoud}</a>`:`<span class="r">${inhoud}</span>`}</li>`}).join('')}</ul></details>`;
  if(s.h) h+=`<p class="klein">${s.l.length?'Daarnaast ':''}${aantal(s.h,'broer of zus','broers en zussen')} van wie geen overlijden is gevonden. Die ${s.h===1?'staat':'staan'} hier niet, omdat ${s.h===1?'hij of zij nog kan leven':'ze nog kunnen leven'}.</p>`;
  return h;
}
function jaren(r){
  const x=D.det[r]; if(!x) return '';
  const bron=(u,l)=>u?`<a href="${esc(u)}" target="_blank" rel="noopener">${esc(l||'bron')}</a>`:`<span class="zonder">${esc(l||'')}</span>`;
  const rijen=[].concat((x.beroep||[]).map(a=>[a[0],'Werk',a[1],a[2],a[3]]),(x.adres||[]).map(a=>[a[0],'Woonde',a[1],a[2],a[3]]));
  rijen.sort((a,b)=>String(a[0]).replace(/\D/g,'').slice(0,4)-String(b[0]).replace(/\D/g,'').slice(0,4));
  let h='';
  if(rijen.length) h+='<h3>Door de jaren heen</h3><ul class="tijd">'+rijen.map(a=>`<li><span>${esc(a[0])}</span><div><small>${a[1]}</small> ${esc(a[2])}${bron(a[3],a[4])}</div></li>`).join('')+'</ul>';
  if(x.weetje&&x.weetje.length) h+='<h3>Uit de bronnen</h3><ul class="tijd los">'+x.weetje.map(a=>`<li><div>${esc(a[0])}${bron(a[1],a[2])}</div></li>`).join('')+'</ul>';
  return h;
}
const tijdlijn=r=>r&&r.length?'<h5>Tijdlijn, voor zover bekend</h5><ul class="tijd dag'+(r.some(a=>/1[5-9]\d\d/.test(a[0]))?' jaren':'')+'">'+r.map(a=>`<li><span>${esc(a[0])}</span><div>${esc(a[1])}</div></li>`).join('')+'</ul>':'';
const stukken=r=>(r||[]).map(a=>`<details class="stuk"><summary>Het stuk zelf: ${esc(a[0])}</summary><blockquote>${esc(a[1]).replace(/\n/g,'<br>')}</blockquote><p>${esc(a[2])}</p><p><a href="${esc(a[3])}" target="_blank" rel="noopener">${esc(a[4])}</a></p></details>`).join('');
const smal=()=>!matchMedia('(min-width:1000px)').matches;
const zacht=()=>rustig()?'auto':'smooth';
const levend=n=>D.living.includes(real(n));
const lijn=n=>{const l=[];for(let m=n>>1;m;m>>=1)l.push(m);return l};
// beeld bij een verhaal: [bestand, breedte, hoogte, onderschrift, maker, jaar, licentie, pagina, naam van de collectie]
const licentie=t=>{const m=/^CC BY(-SA)? (\d\.\d)/.exec(t);return m?`<a href="https://creativecommons.org/licenses/by${m[1]?'-sa':''}/${m[2]}/" target="_blank" rel="noopener">${esc(t)}</a>`:esc(t)};
const beeld=a=>`<figure class="beeld"><img src="${esc(a[0])}" width="${+a[1]}" height="${+a[2]}" loading="lazy" decoding="async" alt="${esc(a[3])}"><figcaption>${esc(a[3])} <span>${esc([a[4],a[5]].filter(Boolean).join(', '))}. ${a[7]?`<a href="${esc(a[7])}" target="_blank" rel="noopener">${esc(a[8]||'Bron')}</a>`:esc(a[8]||'')}${a[6]?', '+licentie(a[6]):''}.</span></figcaption></figure>`;
// de tekst onder een verhaal: gelijk in de leesstand en bij de persoon
function verhaalTekst(s,r){
  const others=[...new Set(s[3].map(real))].filter(x=>x!==r&&get(x)).slice(0,7);
  const foto=s[10]||[];
  return (foto.length?beeld(foto[0]):'')+alineas(s[2])+tijdlijn(s[7])+stukken(s[8])+foto.slice(1).map(beeld).join('')+`<details class="bron"><summary>Bronnen bij dit verhaal (${s[4].length})</summary>${bronnen(s[4])}</details>`
    +(others.length?`<p class="bijschrift">Ook in dit verhaal:</p><div class="chips">${others.map(x=>chip(jump(x))).join('')}</div>`:'');
}
function verder(n){
  const q=get(n), r=q.r; let h='';
  if(q.ghost) h+=`<p>Van deze persoon is alleen de naam bekend, uit de gegevens van het kind.</p>`;
  else{
    const rows=[];
    if(q.b) rows.push(['* Geboren',esc(q.b)]);
    if(q.d) rows.push(['† Overleden',esc(q.d)]);
    if(q.pl) rows.push(['Plaats',esc(q.pl)]);
    if(q.job) rows.push(['Beroep',esc(q.job)+GLOSS.filter(g=>g[0].test(q.job)).map(g=>`<small>${g[1]}</small>`).join('')]);
    if(rows.length) h+='<dl>'+rows.map(x=>`<dt>${x[0]}</dt><dd>${x[1]}</dd>`).join('')+'</dl>';
    else h+=levend(n)?'<p>Van levende familieleden staan hier alleen voorletter en achternaam.</p>':'<p>Geen data of plaats gevonden.</p>';
    if(q.fact) h+=`<p class="fact">${esc(q.fact)}</p>`;
  }
  if(!q.ghost) h+=oudeWoorden(q,r);
  if(D.note[r]) h+=`<div class="warn">${esc(D.note[r])}</div>`;
  else if(q.st==='D') h+='<div class="warn">Overgenomen uit een stamboom van derden, niet met een akte gecontroleerd.</div>';
  else if(q.st==='W') h+='<div class="warn">Waarschijnlijk, niet met een akte bewezen.</div>';
  const st=stories(n), ook=genoemd(n);
  if(st.length) h+=`<h3>${st.length>1?'Verhalen':'Verhaal'}</h3>`+st.map(s=>s[5]>1||st.length===1?`<div class="inverhaal"><h4>${merk(s[5])}<span>${esc(s[1])}</span></h4>${verhaalTekst(s,r)}</div>`
      :`<details class="kv"><summary>${merk(1)}<span>${esc(s[1])}</span></summary>${verhaalTekst(s,r)}</details>`).join('');
  if(ook.length) h+='<h3>Ook genoemd in</h3>'+ook.map(s=>verhaalRij(s,'over '+(get(hoofd(s))||{name:'de familie'}).name)).join('');
  h+=jaren(r);
  h+=broersZussen(n);
  if(n>1){
    const man=n&~1;
    if(get(n^1)) h+=`<h3>Partner</h3>${D.m[man]?`<p>Getrouwd ${esc(D.m[man])} met</p>`:''}<div class="chips">${chip(n^1)}</div>`;
    h+=`<h3>De lijn naar ${esc(BEGIN)}</h3><p class="bijschrift">Van kind op kind, vanaf ${esc(q.name)}.</p><div class="chips lijn">${lijn(n).map(chip).join('')}</div>`;
  }
  if(D.corr[r]) h+=`<h3>Anders dan op een eerdere stamboom</h3><p>${esc(D.corr[r])}</p>`;
  if(q.src.length) h+='<h3>Akten en bronnen</h3>'+bronnen(q.src);
  else if(q.st==='F') h+='<h3>Bron</h3><p>Gegevens van de familie.</p>';
  h+=`<p class="klein">Nummer ${n}${ALIAS[n]?', '+((D.aliasw||[]).includes(n)?'waarschijnlijk ':'')+'dezelfde persoon als nummer '+ALIAS[n]:''}.</p>`;
  return h;
}
const verhaalRij=(s,onder)=>`<button class="row vr" data-v="${D.s.indexOf(s)}" style="${tk(hoofd(s))}">${merk(s[5])}<span><b>${esc(s[1])}</b><small>${esc(onder)}</small></span></button>`;
// kleine legenda bij de cirkel, alleen met tekens die er staan
const legenda=()=>[[3,'bijzonder verhaal'],[2,'verhaal'],[1,'aantekening']].filter(([l])=>plekken.some(p=>stipNiveau(p[0])===l)).map(([l,t])=>`<span><i>${merk(l)}</i>${t}</span>`).join('');
/* hoeveel voorouders heeft iemand? Zelfde telling als het totaal: wie via twee lijnen voorouder is, telt een keer.
   Loopt de lijn hier dood omdat dezelfde persoon elders in de boom verder is uitgezocht, dan telt het vervolg daar mee. */
const boven=memo(n=>{
  const wie=new Set(), gezien=new Set(), heeft=p=>bekend(2*p)||bekend(2*p+1); let rij=[n], diep=0;
  for(let d=0;rij.length;d++){
    diep=d; const straks=[];
    rij.forEach(p=>{
      if(!heeft(p)) p=known().find(m=>m!==p&&real(m)===real(p)&&heeft(m))||p;
      if(gezien.has(p)) return; gezien.add(p);
      [2*p,2*p+1].filter(bekend).forEach(o=>{if(real(o)!==real(n))wie.add(real(o));straks.push(o)});
    });
    rij=straks;
  }
  return {aantal:wie.size,diep};
});
function bovenTekst(n){const b=boven(n);return b.aantal?`<p class="boven"><b>${getal(b.aantal)}</b> ${b.aantal===1?'voorouder':'voorouders'}, tot ${aantal(b.diep,'generatie','generaties')} terug</p>`:''}
function drawPerson(){
  const n=cur, q=get(n), st=stories(n), ook=st.length?0:genoemd(n).length, s=sibs(n), t=telling(), k=$('kaart');
  k.style.cssText=$('persoonpag').style.cssText=tk(n);
  if(n===1){                    // het begin: het totaal en wat er te doen is
    const diep=Math.max(0,t.G.length-1), lees=alleVerhalen.length?'<button class="knop" data-ga="verhalen">Verhalen lezen</button>':'';
    const totaal=`<p class="totaal"><b>${getal(t.mensen)}</b><span>${t.mensen===1?'voorouder':'voorouders'} gevonden, tot ${aantal(diep,'generatie','generaties')} terug</span></p>`;
    k.innerHTML=`${totaal}<div class="paar">${lees}<button class="knop licht" data-ga="cijfers">In cijfers</button></div>`;
    $('persoon').innerHTML=`${totaal}<div class="paar">${lees}<button class="knop licht" data-ga="zoek">Naam zoeken</button><button class="knop licht" data-ga="cijfers">In cijfers</button></div>
      <h3>Begin bij een familie</h3><div class="takken">${TAKKEN.map(([k,v])=>`<button data-n="${k}" style="--tak:var(--b${k})">${esc(v)}</button>`).join('')}</div>`;
    return;
  }
  const extra=[st.length?aantal(st.length,'verhaal','verhalen'):ook?'genoemd in '+aantal(ook,'verhaal','verhalen'):'',s&&s.l.length+s.h?aantal(s.l.length+s.h,'broer of zus','broers en zussen'):''].filter(Boolean).join(', ');
  const kop=`<h2 tabindex="-1"${q.name.length>26?' class="lang"':''}>${esc(q.name)}</h2><p class="rel">${relation(n)}${years(q)?', <span>'+years(q)+'</span>':''}</p>${bovenTekst(n)}`;
  k.innerHTML=`${kop}<button class="knop" id="meer"><span>${levend(n)?'Bekijk de familie':'Lees over '+esc(first(q))}</span>${extra?`<small>${st.length?merk(st[0][5]):''}${extra}</small>`:''}</button>`;
  $('persoon').innerHTML=`${kop}<div class="ouders">${ouderKnop(2*n)}${ouderKnop(2*n+1)}</div><div class="verder">${verder(n)}</div>`;
}
/* verhalen: een gewone lange pagina, van boven naar beneden te lezen */
let vNiv=0, vTak=0, vPlek=0, vGetekend='';
const takKeuze=nu=>`<option value="0">Alle families</option>`+TAKKEN.map(([k,v])=>`<option value="${k}"${nu===k?' selected':''}>${esc(v)}</option>`).join('');
const inTak=(s,t)=>!t||takNr(hoofd(s))===t;
// de lijst loopt van nu naar vroeger; verhalen zonder jaartal (namen, familieverbanden) staan onderaan
const PERIODE=[[1940,'1940 tot nu'],[1900,'1900 tot 1940'],[1850,'1850 tot 1900'],[1800,'1800 tot 1850'],[1700,'1700 tot 1800'],[1,'Vóór 1700']];
const perNr=s=>s[9]?PERIODE.findIndex(p=>s[9]>=p[0]):PERIODE.length;
const periode=s=>(PERIODE[perNr(s)]||[0,'Zonder jaartal'])[1];
// per periode eerst de bijzondere verhalen, dan de gewone, dan de aantekeningen; daarbinnen van nieuw naar oud
const alleVerhalen=D.s.filter(s=>get(hoofd(s))).sort((a,b)=>perNr(a)-perNr(b)||b[5]-a[5]||(b[9]||0)-(a[9]||0)||hoofd(a)-hoofd(b));
const reeks=()=>alleVerhalen.filter(s=>(!vNiv||s[5]===vNiv)&&inTak(s,vTak));
const over=s=>{const q=get(hoofd(s));return [q.name,years(q)].filter(Boolean).join(', ')};
const MEERV=['Alle','Aantekeningen','Verhalen','Bijzondere verhalen'];
function drawVerhalen(){
  const stand=vNiv+'/'+vTak; if(stand===vGetekend) return; vGetekend=stand;
  const r=reeks(), nr=s=>D.s.indexOf(s), tel=l=>alleVerhalen.filter(s=>(!l||s[5]===l)&&inTak(s,vTak)).length;
  $('verhalen').innerHTML=`<h2 tabindex="-1">Verhalen lezen</h2>
   <p class="intro">Tik op een titel om het verhaal te lezen. Van nu terug in de tijd; per periode staan de bijzondere verhalen voorop.</p>
   <div class="keuzes"><div role="group" aria-label="Soort verhaal" class="niveaus">${[0,3,2,1].map(l=>`<button data-niv="${l}" aria-pressed="${vNiv===l}">${l?merk(l):''}<span>${MEERV[l]}</span><small>${tel(l)}</small></button>`).join('')}</div>
   <label class="veld"><span>Familietak</span><select id="verhaaltak">${takKeuze(vTak)}</select></label></div>
   `
   +(PERIODE.map(p=>p[1]).concat('Zonder jaartal').map(naam=>{
      const groep=r.filter(s=>periode(s)===naam); if(!groep.length) return '';
      const artikel=s=>{const h=hoofd(s), q=get(h), n=jump(h), foto=s[10]&&s[10].length, onder=over(s);
        return `<details class="verhaal" id="v${nr(s)}" style="${tk(h)}"><summary>${merk(s[5])}<span><b>${esc(s[1])}</b><small>${esc(onder)}${foto?', met foto':''}</small></span></summary>
    <div class="binnen"><p class="soort">${NIVEAU[s[5]]}${s[9]?', '+s[9]:''}</p>
    <button class="over" data-n="${n}"><span><b>${esc(q.name)}</b><small>${[relation(n),years(q)].filter(Boolean).join(', ')}</small></span><i>Bekijk in de stamboom</i></button>
    <div class="leestekst">${verhaalTekst(s,h)}</div><button class="genlink" data-dicht>Sluit dit verhaal</button></div></details>`};
      const kort=vNiv?[]:groep.filter(s=>s[5]===1), groot=vNiv?groep:groep.filter(s=>s[5]>1);
      return `<h2 class="periode">${naam}</h2>`+groot.map(artikel).join('')
        +(kort.length?`<details class="notities"><summary><span>Korte aantekeningen uit deze tijd (${kort.length})</span></summary>${kort.map(artikel).join('')}</details>`:'');
    }).join('')||(alleVerhalen.length?'<p>Bij deze familie staat geen verhaal van dit soort. Kies hierboven Alle.</p>':'<p>Er staan nog geen verhalen in deze stamboom.</p>'));
}
/* zoeken */
const GROUP=[BEGIN,'Ouders','Grootouders','Overgrootouders','Betovergrootouders','Oudouders','Oudgrootouders','Oudovergrootouders','Oudbetovergrootouders'];
const groep=g=>GROUP[g]||g+' generaties terug';
let filter=0;
// zonder accenten en per woord, zodat 'anna jansen' ook Anna Maria Hendrika Jansen vindt
const plat=t=>t.normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase();
const zoektekst=memo(n=>{const q=get(n);return plat(q.name+' '+q.pl+' '+q.job)});
function drawList(){
  const f=plat($('zoek').value.trim()), woorden=f.split(/\s+/), past=t=>woorden.every(w=>t.includes(w));
  let h='',last=-1,tel=0,telZus=0,telV=0;
  known().filter(n=>!ALIAS[n]).sort((a,b)=>a-b).forEach(n=>{
    const q=get(n);
    if(f&&!past(zoektekst(n))||filter&&takNr(n)!==filter) return;
    tel++;
    if(gen(n)!==last){h+=(last<0?'':'</div>')+`<h3>${esc(groep(last=gen(n)))}</h3><div class="rijen">`}
    h+=`<button class="row${q.ghost?' ghost':''}" data-n="${n}" style="${tk(n)}"><span><b>${esc(q.name)}${!q.ghost&&stories(n).length?' '+merk(stories(n)[0][5]):''}</b><small>${[years(q),esc(q.job||q.pl)].filter(Boolean).join(', ')}</small></span></button>`;
  });
  if(h) h+='</div>';
  if(f.length>2){
    let z='';
    const vs=alleVerhalen.filter(s=>inTak(s,filter)&&past(plat(s[1]+' '+s[2]+' '+s[3].map(x=>(get(x)||{}).name||'').join(' ')))); telV=vs.length;
    if(telV) h+=`<h3>In de verhalen</h3><div class="rijen">${vs.map(s=>verhaalRij(s,over(s))).join('')}</div>`;
    Object.entries(D.sib).forEach(([c,s])=>{
      if(filter&&takNr(+c)!==filter) return;
      s.l.filter(x=>past(plat(x[0]))).forEach(x=>{
        telZus++;z+=`<button class="row" data-broers data-n="${jump(+c)}" style="${tk(+c)}"><span><b>${esc(x[0])}</b><small>${[esc(x[1]),'broer of zus van '+esc(get(jump(+c)).name)].filter(Boolean).join(', ')}</small></span></button>`})});
    if(z) h+=`<h3>Broers en zussen van voorouders</h3><div class="rijen">${z}</div>`;
  }
  const delen=[tel?aantal(tel,'persoon','personen'):'',telV?aantal(telV,'verhaal','verhalen'):'',telZus?aantal(telZus,'broer of zus','broers en zussen')+' van voorouders':''].filter(Boolean);
  $('gevonden').textContent=!f&&!filter?'Typ een deel van een naam, of blader door alle voorouders hieronder.':delen.length?'Gevonden: '+delen.join(', ')+'.':'Niets gevonden. Probeer een korter stuk van de naam'+(filter?', of kies Alle families':'')+'.';
  $('lijst').innerHTML=h; $('wis').disabled=!f&&!filter;
}
/* in cijfers: het totaal en de opbouw per generatie */
const getal=x=>x.toLocaleString('nl-NL');
let cijf=null;
function telling(){
  if(cijf) return cijf;
  const vakken=known().filter(n=>n>1), mensen=[...new Set(vakken.map(real))];
  const jaar=t=>((t||'').match(/\d{4}/)||[''])[0];
  const zelf=new Set(mensen.map(n=>{const q=get(n);return plat(q.name)+'|'+jaar(q.b)}));
  const zus=new Set();
  Object.values(D.sib).forEach(s=>s.l.forEach(x=>{const k=plat(x[0])+'|'+jaar(x[1]);if(!zelf.has(k))zus.add(k)}));
  const G=[];
  vakken.forEach(n=>{const g=gen(n);G[g]=G[g]||{tot:0,tak:{},uniek:new Set()};G[g].tot++;G[g].uniek.add(real(n));const t=takNr(n);G[g].tak[t]=(G[g].tak[t]||0)+1});
  let oudst=0,oj=9999;
  mensen.forEach(n=>{const q=get(n),j=+jaar(q.b);if(j>1200&&j<oj&&(q.st==='A'||q.st==='W')){oj=j;oudst=n}});
  const st={};
  mensen.forEach(n=>{const q=get(n),k=q.ghost?'G':q.st;st[k]=(st[k]||0)+1});
  return cijf={mensen:mensen.length,zus:zus.size,G,oudst,st};
}
function drawCijfers(){
  const t=telling(), max=Math.max(1,...t.G.filter(Boolean).map(g=>g.tot));
  const rijen=t.G.map((g,i)=>{
    if(!i||!g) return '';
    const vol=2**i, delen=[0].concat(TAKKEN.map(x=>x[0])).filter(k=>g.tak[k]).map(k=>`<i style="flex:${g.tak[k]};background:${k?'var(--b'+k+')':'var(--gold)'}"></i>`).join('');
    return `<li><span>${esc(groep(i))}</span><em>${g.tot===vol?(vol===2?'allebei':'alle '+getal(vol)):getal(g.tot)+' van '+getal(vol)}${g.tot>g.uniek.size?`<small>waarvan ${getal(g.tot-g.uniek.size)} dubbel</small>`:''}</em><div style="width:${Math.max(2,100*g.tot/max).toFixed(1)}%">${delen}</div></li>`;
  }).join('');
  const zeker=[['A','met een akte bevestigd'],['W','waarschijnlijk'],['D','uit stambomen van anderen'],['F','uit familiegegevens'],['G','alleen de naam bekend']]
    .filter(x=>t.st[x[0]]).map(x=>`<li><em>${getal(t.st[x[0]])}</em><span>${x[1]}</span></li>`).join('');
  const o=t.oudst&&get(t.oudst);
  $('cijfers').innerHTML=`<h2 tabindex="-1">In cijfers</h2><p class="totaal"><b>${getal(t.mensen)}</b><span>${t.mensen===1?'voorouder':'voorouders'} gevonden, tot ${aantal(Math.max(0,t.G.length-1),'generatie','generaties')} terug</span></p>`
    +`<p>${t.zus?`Daarbij ${t.zus===1?'is':'zijn'} ${getal(t.zus)} van hun broers en zussen genoteerd. `:''}Wie via twee lijnen voorouder is, telt één keer.</p>`
    +`<h3>Generatie voor generatie</h3><p class="bijschrift">Elke familie heeft een eigen kleur. Geteld zijn de plekken in de stamboom. Wie via twee lijnen voorouder is, vult twee plekken; dat staat er als dubbel bij.</p><ol class="kroon">${rijen}</ol>`
    +`<h3>Hoe zeker is het?</h3><ul class="zeker">${zeker}</ul>`
    +(o?`<h3>Verst terug</h3><button class="row" data-n="${jump(t.oudst)}" style="${tk(t.oudst)}"><span><b>${esc(o.name)}</b><small>${years(o)}, oudste voorouder met een jaartal uit een akte of een waarschijnlijke koppeling</small></span></button>`:'');
}
/* Navigatie. Elke stap is een adres (#p12, #p12+, #verhalen, #v3, #zoek, #cijfers) zodat de terugknop van de browser meewerkt.
   pad en idx houden bij waar we vandaan komen, plek onthoudt hoe ver er gescrold was. */
let pad=[], idx=0, wil=null, plek=[];
const PAG={verhalen:'lijstpag',zoek:'zoekpag',cijfers:'cijferpag'};
const scroller=()=>{const v=$('app').dataset.view;return $(v==='cirkel'?(smal()?'rol':'persoonpag'):PAG[v])};
function select(n){
  if(n===cur) return;
  const fan=$('fan'), voor=fan.getBoundingClientRect();
  fan.getAnimations?.().forEach(a=>a.cancel()); glijdt=false;
  cur=n;
  drawPerson(); $('persoonpag').scrollTop=$('rol').scrollTop=0;
  knoppen(); passend();
  const na=fan.getBoundingClientRect();
  if(na.width){maat=0; s0=px1(); t0=letter()}      // de nieuwe maat is al bekend: de draaiing niet afbreken
  zoomTo(n);
  // wordt de cirkel door de kaart eronder groter of kleiner, dan glijdt hij mee in plaats van te verspringen
  if(!rustig()&&fan.animate&&voor.width&&na.width){
    const k=Math.min(voor.width,voor.height)/Math.min(na.width,na.height);
    const dx=voor.left+voor.width/2-na.left-na.width/2, dy=voor.top+voor.height/2-na.top-na.height/2;
    if(Math.abs(k-1)>.01||Math.abs(dx)>1||Math.abs(dy)>1){
      glijdt=true;                                 // tijdens het glijden meet het scherm de verschaalde maat: niet opnieuw tekenen
      const a=fan.animate([{transform:`translate(${dx}px,${dy}px) scale(${k})`},{transform:'none'}],{duration:700,easing:'cubic-bezier(.65,0,.35,1)'});
      a.onfinish=()=>{glijdt=false;opnieuw()};
    }
  }
}
function apply(h,terug){
  let m, view='cirkel';
  const oud=$('app').dataset.view;
  if(h==='cijfers') view='cijfers';
  else if(h==='zoek') view='zoek';
  else if(h==='verhalen') view='verhalen';
  else if((m=h.match(/^v(\d+)$/))&&D.s[+m[1]]&&get(hoofd(D.s[+m[1]]))) view='verhalen';
  else m=h.match(/^p(\d+)(\+?)$/);
  $('app').dataset.view=view; wijsAan(0); $('melding').classList.remove('aan');
  document.querySelectorAll('#nav button').forEach(b=>{b.dataset.ga===(view==='cijfers'?'cirkel':view)?b.setAttribute('aria-current','page'):b.removeAttribute('aria-current')});
  if(view==='cijfers') drawCijfers();
  else if(view==='verhalen'){if(m&&!reeks().includes(D.s[+m[1]]))vNiv=vTak=0;drawVerhalen()}
  else if(view==='zoek'){if(!$('lijst').firstChild)drawList()}
  else{
    if(oud!=='cirkel') opnieuw();
    const n=m&&get(+m[1])?+m[1]:1; select(n);
    // net gekomen vanuit een verhaal: een duidelijke weg terug. Wie verder tikt is klaar met dat verhaal;
    // het tabblad Verhalen onthoudt waar je was.
    const s=idx>0&&/^v(\d+|erhalen)$/.test(pad[idx-1]||''), k=$('naarverhaal'); k.hidden=!s; if(s) k.dataset.stap=-1;
  }
  const el=scroller(), doel=view==='verhalen'&&m&&$(h);
  el.scrollTop=terug?plek[idx]||0:view==='verhalen'&&!m?vPlek:0;        // Verhalen opent waar je gebleven was
  if(!terug&&doel){for(let d=doel.closest('details');d;d=d.parentElement.closest('details'))d.open=true; el.scrollTop+=doel.getBoundingClientRect().top-el.getBoundingClientRect().top-66;doel.querySelector('summary').focus({preventScroll:true})}
  else if(!terug&&view==='cirkel'&&m&&m[2]&&smal()) el.scrollTo({top:$('persoonpag').offsetTop-$('rol').offsetTop-62,behavior:zacht()});
  else if(view!=='cirkel'){const k=el.querySelector('h2');if(k)k.focus({preventScroll:true})}
  knoppen();
}
const bewaar=()=>{plek[idx]=scroller().scrollTop;if($('app').dataset.view==='verhalen')vPlek=plek[idx]};
function go(h){
  if(h===wil){apply(h,true);return}
  bewaar(); wil=h;
  idx++;pad.length=plek.length=idx;pad[idx]=h;try{location.hash=h;history.replaceState({i:idx},'')}catch(e){}
  apply(h);
}
function gaTerug(k=-1){
  const van=idx, naar=idx+k;
  try{history.go(k)}catch(e){}
  // mocht de geschiedenis hier niet beschikbaar zijn: zelf teruggaan
  setTimeout(()=>{if(idx===van&&pad[naar]!=null){bewaar();idx=naar;wil=pad[idx];apply(wil,true)}},400);
}
function gewijzigd(){
  const h=location.hash.slice(1), st=history.state; let i=st&&st.i;
  if(i==null) i=h===wil?idx:pad[idx-1]===h?idx-1:idx+1;
  if(i===idx&&h===wil) return;
  bewaar(); const terug=i<idx||pad[i]===h; idx=i; pad[i]=h; wil=h; apply(h,terug);
}
window.addEventListener('popstate',gewijzigd); window.addEventListener('hashchange',gewijzigd);
document.addEventListener('click',e=>{
  const op=q=>e.target.closest(q); let b;
  if(op('#naarverhaal')){gaTerug(+$('naarverhaal').dataset.stap);return}
  if(b=op('[data-ga]')){
    const g=b.dataset.ga;
    if(g==='cirkel'){if($('app').dataset.view!=='cirkel')go('p'+(cur||1));else if($('rol').scrollTop>40&&smal())$('rol').scrollTo({top:0,behavior:zacht()});else go('p1')}
    else if(g==='verhalen'&&$('app').dataset.view==='verhalen')$('lijstpag').scrollTo({top:0,behavior:zacht()});
    else{go(g); if(g==='zoek'&&!smal())$('zoek').focus()}
    return;
  }
  if(b=op('[data-terug]')){
    const h='p'+cur;
    if($('app').dataset.view==='cirkel') $('rol').scrollTo({top:0,behavior:zacht()}); else if((pad[idx-1]||'p1')===h&&idx) gaTerug(); else go(h);
    return;
  }
  if(b=op('[data-dicht]')){const d=b.closest('details');d.open=false;d.scrollIntoView({block:'nearest'});d.querySelector('summary').focus({preventScroll:true});return}
  if(op('#naarboven')){$('lijstpag').scrollTo({top:0,behavior:zacht()});return}
  if(b=op('[data-niv]')){vNiv=+b.dataset.niv;drawVerhalen();$('lijstpag').scrollTop=0;$('verhalen').querySelector(`[data-niv="${vNiv}"]`).focus({preventScroll:true});return}
  if(b=op('[data-v]')){go('v'+b.dataset.v);return}
  if(op('#wis')){$('zoek').value='';filter=0;$('zoektak').value='0';drawList();$('zoek').focus();return}
  if(op('#meer')){$('rol').scrollTo({top:$('persoonpag').offsetTop-$('rol').offsetTop-62,behavior:zacht()});return}
  if(!(b=op('[data-n]'))) return;
  if(b.hasAttribute('data-broers')){          // broer of zus gezocht: meteen de lijst tonen
    go('p'+b.dataset.n+'+');
    const d=$('broers'), det=d&&d.parentElement.querySelector('#broers ~ details'); if(det) det.open=true;
    if(d) d.scrollIntoView(); return;
  }
  go('p'+b.dataset.n);
});
document.addEventListener('change',e=>{
  if(e.target.id==='verhaaltak'){vTak=+e.target.value;drawVerhalen();$('verhaaltak').focus({preventScroll:true})}
  if(e.target.id==='zoektak'){filter=+e.target.value;drawList()}
});
$('zoek').addEventListener('input',drawList);
$('zoek').addEventListener('keydown',e=>{if(e.key==='Enter')$('zoek').blur()});
$('lijst').addEventListener('touchmove',()=>$('zoek').blur(),{passive:true});
$('zoektak').innerHTML=takKeuze(0);
try{idx=history.state&&history.state.i||0;if(!history.state)history.replaceState({i:0},'')}catch(e){}
wil=pad[idx]=location.hash.slice(1);
$('legenda').innerHTML=legenda();
apply(wil); s0=px1(); t0=letter(); luister();
if(document.fonts&&document.fonts.ready) document.fonts.ready.then(()=>{wijd.leeg();if(!bezig)drawFan()});
