function prop(p,st){const n=p.name;g.save();g.translate(p.x,p.y);g.scale(p.s,p.s);
  if(n=='phone'){g.rotate(-1.2);rr(-24,-42,48,82,9,'#1b1730',6);rr(-18,-35,36,66,5,'#9fe0ff',0);glow(0,0,120,'rgba(160,220,255,.45)');}
  else if(n=='torch'){rr(-40,-16,75,32,8,'#c9c3d4',6);const q=g.createLinearGradient(35,0,420,0);q.addColorStop(0,'rgba(255,240,170,.6)');q.addColorStop(1,'rgba(255,240,170,0)');g.fillStyle=q;path(()=>{g.moveTo(35,-14);g.lineTo(420,-90);g.lineTo(420,90);g.lineTo(35,14);});g.fill();}
  else if(n=='boat'||n=='pocketboat'){poly([[-62,-24],[62,-24],[36,10],[-36,10]],'#d8382f',6);line([[0,-24],[0,-92]],7,'#6b4226');poly([[4,-90],[46,-52],[4,-46]],'#fff3e0',5);}
  else if(n=='sandal'){ell(0,-8,48,17,'#3a6ad8',6);line([[-20,-18],[6,-8],[-20,2]],6,'#f4f0ff');}
  else if(n=='cycle'){for(const x of[-95,95]){path(()=>g.arc(x,-62,62,0,TAU));g.lineWidth=13;g.strokeStyle=INK;g.stroke();g.lineWidth=4;g.strokeStyle='#c9c3d4';g.stroke();const a=st.roll+x;for(let k=0;k<3;k++)line([[x-58*Math.cos(a+k),-62-58*Math.sin(a+k)],[x+58*Math.cos(a+k),-62+58*Math.sin(a+k)]],3,'#c9c3d4');}
    for(const l of[[[-95,-62],[-25,-150],[60,-145],[95,-62]],[[-95,-62],[0,-62],[-25,-150]],[[0,-62],[60,-145],[52,-180],[20,-190]]])limb(l,11,'#1f8a5a');limb([[-25,-150],[-32,-172]],10,'#1f8a5a');rr(-60,-186,56,18,9,'#3a2a30',5);}
  else if(n=='chain'){for(let i=0;i<9;i++){path(()=>g.ellipse(i*24-100,-10+Math.sin(i*1.7)*8,16,9,i%2*1.2,0,TAU));g.lineWidth=11;g.strokeStyle=INK;g.stroke();g.lineWidth=5;g.strokeStyle='#c9d2de';g.stroke();}}
  else if(n=='stone'){ell(0,-18,62,32,'#8a8698');line([[-28,-30],[4,-38]],4,'#b9b6c8');}
  else if(n=='key'){ell(0,-20,18,18,'#f2c23c',6);ell(0,-20,6,6,INK,0);limb([[18,-20],[68,-20]],9,'#f2c23c');line([[58,-20],[58,-2]],9,'#f2c23c');glow(20,-20,90,'rgba(255,230,120,.6)');}
  else if(n=='splash'){splashFx((st.t*.9)%1.7);}
  else if(n=='splash_old'){const u=0;g.globalAlpha=Math.max(0,1-u/1.6);for(const k of[0,.45,.9]){path(()=>g.ellipse(0,0,60+(u+k)*170,(60+(u+k)*170)*.3,0,0,TAU));g.lineWidth=9;g.strokeStyle='#dff4ff';g.stroke();}for(let i=0;i<14;i++){const a=-Math.PI*(i/13),v=130+((i*53)%90);ell(Math.cos(a)*v*u,Math.sin(a)*v*u*1.6+u*u*140,10,14,'#cfeaff',3);}g.globalAlpha=1;}
  else if(n=='bananas')bananas(0,0);
  else if(n=='cloth'){rr(-17,-55,34,110,15,'#f4f8ff',6);line([[-4,-40],[-4,40]],4,'#bfd8ee');}
  else if(n=='fishbone'){line([[-45,0],[40,0]],6,'#f4f0e8');for(let i=-3;i<3;i++)line([[i*12,-13],[i*12+8,0],[i*12,13]],5,'#f4f0e8');ell(-52,0,13,10,'#f4f0e8',4);}
  else if(n=='prints'){for(let i=0;i<7;i++){const x=-190+i*65,y=(i%2?-20:18)-i*9;ell(x,y,30,16,'#3a2a2a',0);for(let k=0;k<4;k++)ell(x+34,y-13+k*9,5,4,'#3a2a2a',0);}}
  else if(n=='vallam'||n=='vallam_amma'){const b=Math.sin(st.t*2)*5;g.translate(0,b);if(n=='vallam_amma'){g.save();path(()=>g.rect(-300,-600,600,560));g.clip();g.translate(-40,70);g.scale(.62,.62);figure_({who:'amma',f:1,turn:.6,emo:'scared',arm:'hold',arm0:'hold',au:1,open:0,shape:'mid',lx:.5,ly:0,tiltH:0,blink:0,bob:0,walk:0,props:[],t:st.t});g.restore();}poly([[-170,-40],[170,-40],[110,22],[-110,22]],'#6b4226',7);line([[-150,-22],[150,-22]],6,'#8a5a34');line([[60,-40],[170,-150]],10,'#8a5a34');for(const k of[1,1.35])line([[-200*k,28+k*6],[200*k,28+k*6]],5,'rgba(220,240,255,.45)');}
  else if(n=='tawa'){ell(0,0,110,26,'#2e2a36');ell(0,-6,80,17,'#e8ad48',5);}
  else if(n=='shards'){for(const[x,y]of[[-60,0],[-10,14],[34,-6],[70,10],[10,-20]])poly([[x,y-18],[x+24,y+8],[x-16,y+10]],'rgba(210,240,255,.9)',4);}
  else if(n=='steps_wet'){for(let i=0;i<6;i++){const y=250-i*48,x=(i%2?26:-26);g.fillStyle='rgba(120,190,235,.75)';path(()=>g.ellipse(x,y,17*(1-i*.05),26*(1-i*.05),0,0,TAU));g.fill();for(let k=0;k<4;k++){path(()=>g.arc(x-16+k*11,y-34,5,0,TAU));g.fill();}}}
  else if(n=='blanket'){rr(-120,-40,240,170,60,'#e86aa0');for(let i=-2;i<=2;i++)line([[i*40,-30],[i*48,110]],5,'#c04a80');ell(-30,40,13,10,'#fff',4);ell(30,40,13,10,'#fff',4);ell(-28,42,6,6,INK,0);ell(32,42,6,6,INK,0);}
  else if(n=='drawer'){rr(-115,-190,230,200,8,'#5a3a30');rr(-130,-110,260,90,8,'#7c5040');rr(-70,-135,140,40,8,'#1b1730',6);rr(-60,-130,120,28,5,'#9fe0ff',0);glow(0,-130,220,'rgba(160,220,255,.6)');}
  else if(n=='shutter'){rr(-90,-110,180,220,6,'#1a1638');const a=Math.abs(Math.sin(st.t*5));for(const s of[-1,1])rr(s<0?-90:90-80*a-8,-110,80*a+8,220,4,'#7c4327',6);}
  g.restore();}
function splashFx(u){const k=Math.max(0,1-u/1.7);
  for(const[d,r0]of[[0,70],[.25,40],[.55,20]]){if(u<d)continue;const r=r0+(u-d)*190;for(let i=0;i<22;i++){const a=i/22*TAU+((i*7)%5)*.05;lens(Math.cos(a)*r*(1+.06*Math.sin(i*5)),Math.sin(a)*r*.27,r*.17,5+6*k,'rgba(235,248,255,'+(.8*k)+')');}}
  const h=Math.sin(Math.min(1,u/.8)*Math.PI);for(let i=-3;i<=3;i++){g.fillStyle='rgba(225,243,255,'+(.85*k)+')';g.beginPath();g.moveTo(i*22-18,0);g.quadraticCurveTo(i*30,-h*(230-Math.abs(i)*45),i*46,-h*(190-Math.abs(i)*40));g.quadraticCurveTo(i*30+12,-h*(150-Math.abs(i)*30),i*22+18,0);g.fill();}
  for(let i=0;i<46;i++){const a=-Math.PI*(.08+.84*((i*37)%46)/45),v=150+((i*53)%190),x=Math.cos(a)*v*u,y=Math.sin(a)*v*u*1.9+u*u*230;if(y<12)ell(x,y,3+(i%4)*2,4+(i%4)*3,'rgba(235,248,255,'+k+')',0);}
  for(let i=0;i<12;i++)ell((i-6)*14*(1+u),((i*5)%7-3)*3,26*k+4,11*k+2,'rgba(255,255,255,'+(.6*k)+')',0);}
const layerC=document.createElement('canvas');layerC.width=1280;layerC.height=720;const layerX=layerC.getContext('2d');
function softly(px,fn){if(!px){fn();return;}const main=g,T=main.getTransform();layerX.setTransform(1,0,0,1,0,0);layerX.clearRect(0,0,1280,720);layerX.setTransform(T);g=layerX;fn();g=main;main.save();main.setTransform(1,0,0,1,0,0);main.filter=`blur(${px}px)`;main.drawImage(layerC,0,0);main.restore();}
function swimmer(e,st){const hx=e.x+e.f*82,wl=e.y-118,b=Math.sin(st.t*5)*9;
  g.save();path(()=>g.rect(X0,-900,X1-X0,wl+900));g.clip();g.translate(e.x,e.y+b+14);g.scale(e.s,e.s);figure_({...e,t:st.t});g.restore();
  WT=(st.t*.9)%1;for(let r=0;r<3;r++){const u=(WT+r/3)%1,rx=95+u*170;for(let i=0;i<20;i++){const a=i/20*TAU;lens(hx+Math.cos(a)*rx,wl+Math.sin(a)*rx*.24,rx*.16,7*(1-u)+2,'rgba(230,246,255,'+(.85*(1-u))+')');}}
  for(let i=0;i<9;i++)ell(hx-80+i*20,wl+4+Math.sin(st.t*7+i*2)*6,22,9,'rgba(90,140,175,.95)',0);
  for(const s of[-1,1]){const up=Math.max(0,Math.sin(st.t*7+s*1.6));ell(hx+s*92,wl-up*28,22,15,'#c9803e',6);for(let k=0;k<4;k++)ell(hx+s*(98+k*14),wl-40*up-((st.t*90+k*31)%55),5,8,'rgba(225,244,255,'+(up*.9)+')',0);}}
function drawWorld(st){SETS[st.set](st);}
const cache={};const WATERY=['dam_night','dam_eve','village','drain','shore_night','shore_eve'];
function bgImage(st){const wp=WATERY.includes(st.set)?Math.floor(st.gt*12)%24:0;WT=wp/24;const key=st.set+'|'+wp+'|'+st.blur+'|'+(st.door||0).toFixed(2)+'|'+(st.figure||0).toFixed(1);if(!cache[key]){const keys=Object.keys(cache);if(keys.length>28)delete cache[keys[0]];
  const c=document.createElement('canvas');c.width=2400;c.height=1500;const k=c.getContext('2d');k.scale(.5,.5);k.translate(-X0,900);g=k;drawWorld(st);
  if(st.blur){const c2=document.createElement('canvas');c2.width=2400;c2.height=1500;const k2=c2.getContext('2d');k2.drawImage(c,0,0);k2.filter=`blur(${st.blur}px)`;k2.drawImage(c,0,0);cache[key]=c2;}else cache[key]=c;g=X;}return cache[key];}
window.draw=function(st){g=X;X.setTransform(1,0,0,1,0,0);X.fillStyle='#000';X.fillRect(0,0,1280,720);
  const k=1280/W*st.cam[2];const bg=bgImage(st);g=X;X.setTransform(k,0,0,k,640-st.cam[0]*k,360-st.cam[1]*k);
  X.drawImage(bg,X0,-900,4800,3000);
  for(const p of st.back)prop(p,st);
  const sleeper=e=>{const bx=e.x+125,hx=bx-255,br=Math.sin(st.t*2.1)*4;
    g.save();g.translate(hx,708);g.rotate(-1.22);g.scale(.84,.84);head(PEOPLE[e.who],{...e,back:false,turn:.25,t:st.t,emo:e.emo,lx:0});g.restore();
    const top=()=>{g.moveTo(hx+62,722+br);g.bezierCurveTo(hx+110,668+br,hx+170,650+br,hx+240,688+br);g.bezierCurveTo(hx+300,712+br,hx+330,704,hx+385,678);g.bezierCurveTo(hx+430,668,hx+455,715,hx+500,712);g.bezierCurveTo(hx+535,668,hx+575,672,hx+600,730);g.lineTo(hx+612,838);
      for(let k=0;k<6;k++){const x=hx+612-k*92;g.quadraticCurveTo(x-23,872-(k%2)*16,x-46,842);g.quadraticCurveTo(x-69,824,x-92,844);}g.lineTo(hx+52,790);g.closePath();};
    path(top);fs('#3f8f9a',7);g.save();path(top);g.clip();g.fillStyle='rgba(10,30,55,.22)';g.fillRect(hx,790,660,120);
    for(const[x0,y0,x1,y1,x2,y2]of[[110,690,160,760,135,850],[240,700,255,770,300,848],[385,688,370,760,395,858],[500,718,470,775,478,845],[180,745,260,790,360,775],[430,760,500,800,590,780]]){g.beginPath();g.moveTo(hx+x0,y0);g.quadraticCurveTo(hx+x1,y1,hx+x2,y2);g.lineWidth=7;g.strokeStyle='rgba(10,45,65,.5)';g.stroke();g.beginPath();g.moveTo(hx+x0+13,y0);g.quadraticCurveTo(hx+x1+13,y1,hx+x2+13,y2);g.lineWidth=5;g.strokeStyle='rgba(215,250,250,.4)';g.stroke();}
    g.restore();g.beginPath();g.moveTo(hx+62,724+br);g.bezierCurveTo(hx+95,678+br,hx+130,668+br,hx+160,664+br);g.bezierCurveTo(hx+140,705,hx+128,750,hx+118,794);g.lineTo(hx+58,790);g.closePath();fs('#e9f6f4',6);
    limb([[hx+150,735+br],[hx+215,722+br],[hx+262,738+br]],26,PEOPLE[e.who].sleeve);hand(hx+275,744+br,.3,PEOPLE[e.who].skin,'relax',1,.8);};
  const sleeveArm=(who,sh,hn,bend,ang,sc)=>{const d=PEOPLE[who],E=[(sh[0]+hn[0])/2+bend[0],(sh[1]+hn[1])/2+bend[1]];limb([sh,E],40*sc,d.sleeve);limb([E,hn],29*sc,d.skin);hand(hn[0],hn[1],ang,d.skin,'relax',hn[0]>sh[0]?1:-1,sc);};
  const shoulders=e=>{const d=PEOPLE[e.who],sc=e.s*d.s,cr=e.crouch?70:0;return[-1,1].map(q=>[e.x+q*66*sc,e.y+(-250+cr+(e.crouch?18:0))*sc]);};
  const cycleAt=(x,y,f,s)=>{g.save();g.translate(x,y);g.scale(f*s*1.15,s*1.15);prop({name:'cycle',x:0,y:0,s:1},{...st,roll:x/70});g.restore();};
  const holding=e=>{const h=e.held_dog,sc=e.s*PEOPLE[e.who].s,[l,r]=shoulders(e),cx=e.x+84,cy=e.y-92*sc+Math.sin(st.t*3)*3;
    sleeveArm(e.who,r,[cx+75,cy-70],[46,36],-.6,1);
    g.save();g.translate(cx,cy);dog({...h,f:1,turn:.1,walk:0,t:st.t,sniff:false,bob:0},['#c9803e','#8a4a24']);g.restore();
    sleeveArm(e.who,l,[cx+28,cy-52],[-34,66],-.2,1.05);
    for(let k=0;k<6;k++)ell(cx-70+k*30,cy-20+((st.t*90+k*37)%110),4,8,'rgba(220,242,255,.95)',0);};
  const spinDog=e=>{const q=e.spin,a=q*TAU;g.save();g.translate(e.x+Math.sin(a)*120,e.y+(Math.cos(a)-1)*34);g.scale(e.s,e.s);
    for(let i=0;i<3;i++){g.beginPath();g.ellipse(-Math.sin(a)*30,-70-i*52,165-i*14,36,0,a+i*2,a+i*2+2.1);g.lineWidth=8;g.strokeStyle='rgba(255,255,255,.9)';g.stroke();}
    if(q>.36&&q<.64)dogBack(['#c9803e','#8a4a24']);else figure_({...e,t:st.t,f:q<.5?1:-1,turn:q<.5?.6:-.6,walk:st.t*20});g.restore();};
  const draw1=e=>{if(e.spin!==undefined){spinDog(e);return;}
    if(e.cycle&&!e.sit){if(e.ride)cycleAt(e.x+e.f*37*e.s,e.y,e.f,e.s);else if(e.arm=='bars')cycleAt(e.x+e.f*62*e.s,e.y,e.f,e.s);else cycleAt(e.cyc_at,e.y,e.f,e.s);}
    if(e.lie){sleeper(e);return;}if(e.swim){swimmer(e,st);return;}
    g.save();if(e.win){path(()=>g.rect(...WIN));g.clip();}if(e.clip){path(()=>g.rect(X0,-900,X1-X0,e.clip+900));g.clip();}g.translate(e.x,e.y);g.scale(e.s,e.s);
    if(!e.sit&&!e.clip&&!e.win){g.fillStyle='rgba(20,5,30,.25)';path(()=>g.ellipse(0,0,110,18,0,0,TAU));g.fill();}figure_({...e,t:st.t});g.restore();
    if(e.win)bigWindowFrame();
    if(e.cycle&&e.arm=='bars'&&!e.ride){const sc=e.s;cycleAt(e.x+e.f*62*sc,e.y,e.f,sc);}
    if(e.held_dog)holding(e);
    if(e.sniff){for(let k=0;k<3;k++){const u=(st.t*2+k/3)%1;g.beginPath();g.arc(e.x+e.f*(130+u*60),e.y-40-k*16,10+u*16,e.f>0?-.8:2.3,e.f>0?.8:3.9);g.lineWidth=5;g.strokeStyle='rgba(255,255,255,'+(1-u)+')';g.stroke();}}};
  const wins=st.ch.filter(e=>e.win),rest=st.ch.filter(e=>!e.win);
  for(const e of wins)softly(st.focus&&st.focus!=e.who?5:0,()=>draw1(e));
  for(const e of rest){softly(st.focus&&st.focus!=e.who?5:0,()=>draw1(e));if(st.set=='teashop'&&e.who=='chaya'){rr(-905,610,570,48,8,'#c9b79c');rr(-885,656,530,200,6,'#8a5a36');for(let i=1;i<6;i++)line([[-885+i*88,660],[-885+i*88,850]],4);}}
  for(const e of rest)if(e.grab){const[l,r]=shoulders(e),t=e.grab;sleeveArm(e.who,l,[t[0],t[1]],[10,60],.2,.95);sleeveArm(e.who,r,[t[2],t[3]],[0,-50],.6,.95);}
  if(TABLE_SETS.includes(st.set))table();
  for(const p of st.front)prop(p,st);
  X.setTransform(1,0,0,1,0,0);
  if(st.night){g.fillStyle='rgba(20,20,80,.18)';g.fillRect(0,0,1280,720);}
  if(st.rain){for(let i=0;i<190;i++){const x=(i*137.5)%1340-30,len=22+(i%5)*7,y=((i*89)%760+st.gt*950*(1+(i%3)*.12))%760-30;line([[x,y],[x-6,y+len]],2+(i%3==0),'rgba(200,220,255,.55)');}}
  return cv.toDataURL('image/jpeg',.92);}
