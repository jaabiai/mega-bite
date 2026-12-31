// every character is drawn with its feet at (0,0), facing the viewer; st.f = +1/-1 is the side it is turned to
const EMO={neutral:[0,0,0,.3,1],happy:[.3,-.2,0,.8,1],sad:[.1,-1,.25,-.7,1],angry:[-.4,1.3,.1,-.6,1],surprised:[1,-.3,0,0,1.15],shock:[1.2,-.5,0,-.2,1.25],scared:[.8,-1.1,0,-.5,1.18],bored:[-.2,0,.48,-.15,1],
 sly:[0,.7,.35,.7,1],innocent:[.6,-.5,0,.5,1.12],suspicious:[-.3,.8,.4,-.25,1],determined:[-.3,1,.12,.1,1],plead:[.7,-1.2,0,-.3,1.2],sleep:[0,0,1,.1,1],sleepy:[-.1,0,.65,0,1],emotional:[.3,-1,.3,-.35,1],effort:[-.5,1,.85,-.6,1],alert:[.5,0,0,0,1.15]};
function hand(x,y,a,skin,pose,flip=1,s=1){g.save();g.translate(x,y);g.rotate(a);g.scale(s,s*flip);
  const F={open:[[-.55,62],[-.19,74],[.17,71],[.55,55]],point:[[-.45,76],[.0,18],[.28,18],[.55,17]],fist:[[-.4,20],[-.1,22],[.2,21],[.5,18]],relax:[[-.42,48],[-.13,55],[.17,52],[.48,42]],
    grip:[],one:[[-.3,74],[0,18],[.3,18],[.55,16]],two:[[-.3,72],[.05,72],[.3,18],[.55,16]],three:[[-.35,70],[-.02,74],[.3,66],[.55,16]]}[pose]||[];
  const parts=F.map(([an,l])=>[[14*Math.cos(an),14*Math.sin(an)*1.6],[(14+l*.75)*Math.cos(an*.7),(14+l*.75)*Math.sin(an*.7)+an*14]]);if(pose!='grip')parts.push(pose=='fist'?[[0,-14],[22,-24]]:[[0,-14],[29,-39]]);else parts.length=0;
  for(const p of parts)line(p,14+OL*1.5);ell(6,0,23,22,INK,OL*1.7);for(const p of parts)line(p,14,skin);ell(6,0,23,22,skin,0);g.restore();}

const PEOPLE={
 appu:{s:.88,skin:'#d99566',top:'#ffc52e',sleeve:'#ffc52e',bottom:'#3b6bb0',hair:'curly',hc:'#2a1a2e'},
 amma:{s:1.04,tall:58,skin:'#cf8a5e',top:'#14877a',sleeve:'#14877a',bottom:'#0f6a62',hair:'bun',hc:'#241428',skirt:true,bindi:true,ear:true,lash:true},
 gran:{s:.9,skin:'#c2865c',top:'#f4efe2',sleeve:'#f4efe2',bottom:'#e9e2d0',hair:'gran',hc:'#e8e4ee',skirt:true,glasses:true,wrinkle:true,lash:true},
 neethu:{s:.9,skin:'#e0a072',top:'#ee4f8f',sleeve:'#ee4f8f',bottom:'#7a4ab0',hair:'pony',hc:'#2a1622',skirt:true,ear:true,lash:true},
 maniyan:{s:.98,tall:36,skin:'#b9764a',top:'#4f9a4a',sleeve:'#4f9a4a',bottom:'#8a3f7a',hair:'band',hc:'#20121a',skirt:true,stache:1},
 mash:{s:1.04,tall:44,skin:'#cc9270',top:'#f7f7fb',sleeve:'#f7f7fb',bottom:'#efe8d2',hair:'mash',hc:'#d9d6e2',skirt:true,glasses:true,stache:.8,wrinkle:true},
 chaya:{s:.95,skin:'#b9774e',top:'#f1ece4',sleeve:'#b9774e',bottom:'#8a6a3a',hair:'bald',hc:'#4a3a44',skirt:true,stache:.9},
 suresh:{s:1.04,tall:44,skin:'#8a5a46',top:'#35549a',sleeve:'#35549a',bottom:'#27304f',hair:'short',hc:'#140c16',shadow:true}};

function eyes(st,d){const[br,tilt,lid0,,wide]=EMO[st.emo]||EMO.neutral,lid=Math.max(lid0,st.blink);
  for(const s of[-1,1]){const x=s*42,y=2,w=23,h=28*wide;
    if(lid>.92){line([[x-w,y+2],[x,y+13],[x+w,y+2]],8);}else{g.save();path(()=>g.ellipse(x,y,w,h,0,0,TAU));g.fillStyle='#fffdf8';g.fill();g.clip();
      const px=x+st.lx*8,py=y+st.ly*9+2,k=(st.emo=='shock'||st.emo=='scared')?.72:1;ell(px,py,15*k,19*k,'#321552',0);ell(px,py+2,8*k,11*k,'#12051f',0);ell(px-5,py-7,5,6,'#fff',0);
      if(lid>0){g.fillStyle=d.skin;g.fillRect(x-w-4,y-h-8,2*w+8,2*h*lid+8);line([[x-w-4,y-h+2*h*lid],[x+w+4,y-h+2*h*lid]],7);}g.restore();path(()=>g.ellipse(x,y,w,h,0,0,TAU));g.lineWidth=5;g.strokeStyle=INK;g.stroke();
      if(d.lash)line([[x+s*w,y-11],[x+s*(w+10),y-21]],5);}
    const by=-38-br*14;line([[x-s*24,by+tilt*10],[x,by-7],[x+s*25,by-tilt*5+2]],11,d.hair=='gran'||d.hair=='mash'?'#8c8798':INK);}}
function mouth(y,st){const c=(EMO[st.emo]||EMO.neutral)[3];let v=st.open,sh=st.shape;
  if(v<.07&&(st.emo=='shock'||st.emo=='surprised'))v=.55,sh='round';
  if(v<.07){line([[-21,y-c*8],[0,y+c*14],[21,y-c*8]],6);return;}
  const w={round:14,wide:30,open:24,mid:21}[sh]*(.8+.2*v),h={round:19,wide:13,open:27,mid:19}[sh]*v+4;
  const f=()=>{g.moveTo(-w,y-c*4);g.quadraticCurveTo(0,y-h*.45,w,y-c*4);g.quadraticCurveTo(w*.7,y+h,0,y+h);g.quadraticCurveTo(-w*.7,y+h,-w,y-c*4);};
  path(f);g.fillStyle='#4a0f24';g.fill();g.save();g.clip();if(h>11)rr(-w,y-h*.5,2*w,h*.55,3,'#fff',0);ell(3,y+h,w*.7,h*.42,'#e2607a',0);g.restore();path(f);g.lineWidth=5;g.strokeStyle=INK;g.stroke();}
function hairBack(d){if(d.hair=='bun')ell(62,-100,60,56,d.hc);if(d.hair=='pony'){limb([[60,-70],[145,-50],[128,70]],56,d.hc);}if(d.hair=='gran')ell(0,-108,48,40,d.hc);}
function curls(d,back){seed=11;const c=[];for(let i=0;i<24;i++){const a=Math.PI*(1.0+i/23),r=103+rnd()*9;c.push([Math.cos(a)*r,Math.sin(a)*r-2,23+rnd()*10]);}for(let i=0;i<12;i++)c.push([-72+i*13+rnd()*6,-92+Math.abs(i-5.5)*4+rnd()*13-(i%2)*8,25]);
  if(back)for(let i=0;i<30;i++)c.push([(rnd()-.5)*170,(rnd()-.5)*140,30]);
  for(const p of c)ell(p[0],p[1],p[2],p[2],INK,OL*1.6);for(const p of c)ell(p[0],p[1],p[2],p[2],d.hc,0);for(const p of c)line([[p[0]-11,p[1]-4],[p[0]-2,p[1]-16],[p[0]+10,p[1]-9]],4,'#5b3f68');}
function hairFront(d){const h=d.hair,hc=d.hc;
  if(h=='curly')curls(d,false);
  else if(h=='bun'||h=='pony'||h=='gran'){path(()=>{g.moveTo(-108,18);g.bezierCurveTo(-135,-92,-58,-126,0,-123);g.bezierCurveTo(60,-126,135,-92,108,18);g.bezierCurveTo(103,-42,70,-80,5,-93);g.bezierCurveTo(-56,-80,-103,-42,-108,18);});fs(hc);line([[0,-121],[5,-95]],4,h=='bun'?'#c8202e':'#6a4a70');line([[-38,-110],[-88,-72],[-99,-24]],4,'rgba(150,120,170,.7)');line([[38,-110],[88,-72],[99,-24]],4,'rgba(150,120,170,.7)');}
  else if(h=='short'||h=='mash'||h=='band'){path(()=>{g.moveTo(-108,0);g.bezierCurveTo(-130,-110,-60,-135,5,-130);g.bezierCurveTo(80,-135,130,-95,108,0);g.bezierCurveTo(100,-50,60,-70,20,-72);g.bezierCurveTo(-10,-95,-90,-70,-108,0);});fs(hc);
    if(h=='mash'){path(()=>g.ellipse(0,-84,62,34,0,0,TAU));g.fillStyle=d.skin;g.fill();line([[-30,-118],[0,-126],[30,-116]],5,hc);}
    if(h=='band'){line([[-105,-62],[0,-84],[105,-62]],30);line([[-105,-62],[0,-84],[105,-62]],18,'#e03a3a');}}
  else if(h=='bald'){for(const s of[-1,1])ell(s*102,-22,17,34,hc,6);line([[-30,-100],[20,-106]],4,'rgba(255,255,255,.6)');}}
function head(d,st){const sk=d.skin;hairBack(d);
  if(st.back){ell(0,0,108,112,sk);for(const e of[-1,1])ell(e*108,14,20,27,sk);if(d.hair=='curly')curls(d,true);else if(d.hair!='bald')ell(0,-12,108,108,d.hc);else hairFront(d);if(d.hair=='bun')ell(0,48,60,52,d.hc);return;}
  for(const e of[-1,1]){ell(e*107,14,20,27,sk);if(d.ear){ell(e*110,45,10,10,'#f2b92c',5);ell(e*110,63,7,11,'#f2b92c',4);}}
  cel(()=>{g.ellipse(0,0,108,112,0,0,TAU)},sk,'rgba(120,45,45,.28)',-22,-16);
  g.save();g.translate(st.turn*20,0);
  if(d.shadow){g.fillStyle='rgba(20,8,30,.72)';path(()=>g.ellipse(0,6,88,92,0,0,TAU));g.fill();ell(-36,0,9,5,'#dfe6ff',0);ell(36,0,9,5,'#dfe6ff',0);mouth(62,st);}
  else{eyes(st,d);g.globalAlpha=.38;for(const s of[-1,1])ell(s*70,38,19,10,'#e8605a',0);g.globalAlpha=1;line([[3+st.turn*6,25],[12+st.turn*8,39],[-2+st.turn*6,42]],5,'#6b2f2a');mouth(64,st);
    if(d.wrinkle){line([[-30,-66],[0,-70],[30,-66]],4,'rgba(110,50,40,.6)');for(const s of[-1,1])line([[s*26,50],[s*36,70]],4,'rgba(110,50,40,.6)');}
    if(d.stache){line([[-34*d.stache,56],[-10,44],[0,50]],13,d.hair=='mash'?'#d9d6e2':INK);line([[34*d.stache,56],[10,44],[0,50]],13,d.hair=='mash'?'#d9d6e2':INK);}
    if(d.glasses){for(const s of[-1,1]){path(()=>g.arc(s*42,2,34,0,TAU));g.lineWidth=7;g.strokeStyle='#4a2a1a';g.stroke();}line([[-9,0],[9,0]],7,'#4a2a1a');}
    if(d.bindi)ell(0,-60,8,9,'#d32230',4);}
  g.restore();if(st.tear){for(const s of[-1,1])ell(s*44+st.turn*20,42+((st.t*30)%34),6,10,'#bfe8ff',3);}
  if(st.emo=='effort'||st.emo=='scared')ell(92,-44,9,15,'#bfe8ff',4);
  hairFront(d);}

// hand targets relative to the shoulder centre, for facing f: [fx,fy,fpose, bx,by,bpose] (f = front arm, b = back arm)
const POSES={down:[62,165,'relax',-62,165,'relax'],phone:[52,72,'relax',-6,86,'relax'],hold:[45,95,'relax',-25,100,'relax'],call:[70,-30,'relax',-62,165,'relax'],ear:[82,-62,'relax',-62,165,'relax'],offer:[165,65,'open',-62,165,'relax'],
 chin:[22,-12,'relax',-30,110,'relax'],stir:[120,60,'fist',-62,165,'relax'],shrug:[150,40,'open',-150,40,'open'],explain:[138,30,'open',-138,62,'open'],point:[190,-12,'point',-62,165,'relax'],point_l:[195,15,'point',-62,165,'relax'],
 raise:[105,-150,'open',-62,165,'relax'],hips:[72,128,'fist',-72,128,'fist'],bars:[120,100,'fist',62,108,'fist'],selfie:[165,-75,'fist',-62,165,'relax'],both_up:[125,-165,'open',-125,-165,'open'],behind:[20,135,'fist',-20,135,'fist'],
 broom:[62,70,'fist',5,135,'fist'],torch:[170,45,'fist',-62,165,'relax'],umbrella:[55,30,'fist',-62,165,'relax'],reach:[170,175,'open',95,190,'open'],clutch:[14,70,'fist',-14,76,'fist'],plead:[40,35,'open',20,38,'open'],
 cover:[62,-20,'open',-62,-20,'open'],shush:[10,-40,'one',-62,165,'relax'],one:[105,5,'one',-62,165,'relax'],two:[105,5,'two',-62,165,'relax'],three:[105,5,'three',-62,165,'relax'],sackhold:[-70,-20,'fist',60,150,'relax'],shock:[120,-35,'open',-120,-35,'open'],sleep:[62,150,'relax',-62,150,'relax']};
function human(st){const d=PEOPLE[st.who],f=st.f,hips=-150,tall=d.tall||0;const A=POSES[st.arm0]||POSES.down,B=POSES[st.arm]||POSES.down,u=st.au;
  const tgt=i=>[A[i]+(B[i]-A[i])*u,A[i+1]+(B[i+1]-A[i+1])*u,(u>.5?B:A)[i+2]];
  g.save();if(st.sit)g.translate(0,62);const crouch=st.crouch?1:0;
  // legs
  if(st.ride){for(const s of[-1,1]){const a=st.walk+(s>0?0:Math.PI),px=f*(-37)+Math.cos(a)*34*f,py=-78+Math.sin(a)*30;limb([[s*14,hips-tall+4],[f*48+Math.cos(a)*16,(hips-tall+py)/2-26],[px,py]],36,d.skin);ell(px+f*12,py+4,30,13,'#5a3a2a');}}
  else if(!st.sit&&!st.lie){for(const s of[-1,1]){const sw=st.walk?Math.sin(st.walk+(s>0?0:Math.PI)):0,fx=s*42+sw*46*f,lift=st.walk?Math.max(0,Math.cos(st.walk+(s>0?0:Math.PI)))*22:0;
      limb([[s*34,hips+10-tall],[s*38+sw*20*f+crouch*60*f,hips+80-crouch*10-tall*.5],[fx,-16-lift]],40,d.skirt?d.skin:d.bottom);const bare=st.barefoot&&s==f;ell(fx+f*14,-10-lift,34,15,bare?d.skin:(st.who=='appu'?'#d8382f':'#5a3a2a'));
      if(bare)for(let k=0;k<3;k++)ell(fx+f*(30+k*5),-16+k*4-lift,5,5,d.skin,3);else line([[fx+f*4,-20-lift],[fx+f*24,-12-lift]],6,'#f4f0ff');}}
  if(st.sit&&!st.table){for(const s of[-1,1]){limb([[s*34,hips+10],[s*52+f*40,hips+20],[s*46+f*52,-50]],40,d.skirt?d.skin:d.bottom);ell(s*46+f*66,-44,32,15,st.who=='appu'?'#d8382f':'#5a3a2a');}}
  g.translate(0,crouch*(70+tall*.6)+st.bob-(st.sit?tall*.55:tall)-(st.ride?6:0));
  const hem=-42+(st.sit?tall*.55:tall);
  if(st.ride){rr(-62,hips-30,124,66,24,d.bottom);}else if(d.skirt&&!st.sit&&!st.lie){poly([[-68,hips-20],[68,hips-20],[88-crouch*10,hem],[-88,hem]],d.bottom);line([[-86,hem-13],[86,hem-13]],9,'#f2b92c');}
  else if(!d.skirt)rr(-62,hips-30,124,58,18,d.bottom);else rr(-70,hips-30,140,60,20,d.bottom);
  const sy=-262,lean=(st.arm=='reach'?.28:st.who=='gran'?.07:0)*f;g.translate(0,hips);g.rotate(lean);g.translate(0,-hips);
  const fa=tgt(0),ba=tgt(3);if(st.table){fa[1]=Math.min(fa[1],78);ba[1]=Math.min(ba[1],78);}
  const arm=(sh,t,flip)=>{const S=[sh*66,sy+12],Hn=[f*t[0],sy+t[1]];const mx=(S[0]+Hn[0])/2,my=(S[1]+Hn[1])/2,E=[mx+sh*(Math.abs(Hn[0]-S[0])<90?42:12),my+(Hn[1]<S[1]?40:22)];
    limb([S,E],40,d.sleeve);limb([E,Hn],29,d.skin);limb([E,[E[0]+(Hn[0]-E[0])*.18,E[1]+(Hn[1]-E[1])*.18]],36,d.sleeve);const ph=(st.props||[]).some(p=>p.name=='phone'&&sh==((p.i==0||st.arm=='ear'||st.arm=='call')?f:-f));hand(Hn[0],Hn[1],Math.atan2(Hn[1]-E[1],Hn[0]-E[0]),d.skin,ph?'grip':t[2],flip,1);return Hn;};
  const behind=st.arm=='behind';let hb;if(behind||st.back){hb=arm(-f,ba,-f);}
  rr(-24,-312,48,44,16,d.skin);
  const body=()=>{g.moveTo(-72,hips+4);g.quadraticCurveTo(-92,-270,-30,-284);g.quadraticCurveTo(0,-268,30,-284);g.quadraticCurveTo(92,-270,72,hips+4);g.closePath();};
  cel(body,d.top,'rgba(20,5,50,.25)',-24,0);
  if(st.who=='amma'){g.save();path(body);g.clip();poly([[20,-290],[80,-260],[-40,-140],[-95,-140],[-95,-175]],'#1ea08c',6);line([[22,-286],[-90,-168]],12,'#f0852a');g.restore();line([[-26,-278],[0,-245],[26,-278]],6,'#f2b92c');ell(0,-240,8,9,'#f2b92c',4);}
  if(st.who=='gran'){line([[34,-280],[-58,-150]],20,'#d9b23a');}
  if(st.who=='appu'){line([[-28,-280],[0,-254],[28,-280]],10,'#e8901c');line([[0,-254],[0,-210]],5);ell(0,-236,4,4,'#fff',3);ell(0,-217,4,4,'#fff',3);}
  if(st.who=='mash'){line([[0,-272],[0,-155]],5,'#b9b4c8');rr(18,-235,34,40,4,'#f7f7fb',4);line([[30,-240],[30,-222]],5,'#2f5ad8');}
  if(st.who=='chaya'){line([[-34,-280],[-20,-215],[20,-215],[34,-280]],5,'#c9c0b4');}
  if(st.who=='suresh'){line([[0,-272],[0,-155]],5);rr(14,-240,38,42,4,'#2c4682',4);}
  if(!behind&&!st.back&&!st.grab&&!st.held_dog)hb=arm(-f,ba,-f);
  g.save();g.translate(st.turn*8,-366+(st.emo=='sleep'?3:0));g.rotate(st.tiltH);g.scale(.92,.92);head(d,st);g.restore();
  const hf=(st.grab||st.held_dog)?[0,0]:arm(f,fa,f);if(behind)hb=hb;
  st.hands=[hf,hb];for(const p of st.props||[])held(p,(p.i==0||(p.name=='phone'&&(st.arm=='ear'||st.arm=='call')))?hf:hb,f,st);
  g.restore();}

function held(p,h,f,st){const[x,y]=h;const n=p.name;
  if(n=='phone'){const sk=PEOPLE[st.who].skin;g.save();g.translate(x,y-30);g.rotate(st.arm=='ear'||st.arm=='call'?-f*.3:f*.08);rr(-25,-48,50,90,10,'#1b1730',6);rr(-19,-41,38,72,5,st.arm=='ear'||st.arm=='call'?'#3a3560':'#9fe0ff',0);
    for(let k=0;k<3;k++){limb([[-f*34,2+k*17],[-f*17,6+k*17]],13,sk);}limb([[f*20,44],[f*27,22],[f*14,10]],15,sk);ell(f*4,48,22,14,sk,5);g.restore();}
  else if(n=='paper'){g.save();g.translate(x+f*10,y-34);g.rotate(f*.12);rr(-34,-46,68,88,4,'#fffdf2',5);for(let i=0;i<5;i++)line([[-22,-28+i*13],[20-(i%2)*10,-28+i*13]],4,'#8a86a0');g.restore();}
  else if(n=='boat'){g.save();g.translate(x+f*22,y-4);g.scale(.75,.75);prop({name:'boat',x:0,y:0,s:1},st);g.restore();}
  else if(n=='fish'){g.save();g.translate(x+f*34,y-6);g.rotate(.15);ell(0,0,36,14,'#b9c6d8',5);poly([[34*f,0],[56*f,-15],[56*f,15]],'#8fa0b8',5);ell(-22*f,-3,4,4,INK,0);g.restore();}
  else if(n=='torch'){rr(x-f*5-(f<0?70:0),y-16,75,32,8,'#c9c3d4',6);const q=g.createLinearGradient(x+f*70,0,x+f*520,0);q.addColorStop(0,'rgba(255,240,170,.65)');q.addColorStop(1,'rgba(255,240,170,0)');g.fillStyle=q;path(()=>{g.moveTo(x+f*68,y-14);g.lineTo(x+f*520,y-110);g.lineTo(x+f*520,y+150);g.lineTo(x+f*68,y+14);});g.fill();}
  else if(n=='ladle'){limb([[x,y+20],[x+f*30,y-60]],10,'#8a5a34');ell(x+f*36,y-72,22,16,'#c9d2de',6);}
  else if(n=='brush'){limb([[x-f*10,y+12],[x+f*44,y-30]],9,'#3aa0e0');rr(x+f*40-10,y-48,22,16,4,'#fff',5);}
  else if(n=='stick'){limb([[x,y],[x+f*40,y-105]],8,'#3b3f5c');g.save();g.translate(x+f*46,y-130);g.rotate(f*.2);rr(-24,-40,48,76,9,'#1b1730',6);ell(0,-24,5,5,'#9fe0ff',0);g.restore();}
  else if(n=='broom'){limb([[x-f*10,y-70],[x+f*55,y+125]],13,'#a9763a');for(let i=-3;i<=3;i++)line([[x+f*55,y+125],[x+f*55+i*13,y+185]],8,'#c9a24a');}
  else if(n=='sack'){const j=st.jitter||0,s=[x-f*6+j*9,y+40+Math.abs(j)*5];if(j){for(const q of[-1,1])line([[s[0]+q*86,s[1]-30],[s[0]+q*112,s[1]-44]],6,'#fff');ell(s[0]+j*18,s[1]+10+j*14,30,24,'#c9a56a',5);}ell(s[0],s[1],66,82,'#c9a56a');line([[s[0]-20,s[1]-70],[s[0]+20,s[1]-72]],12,'#7a5a30');rr(s[0]-25,s[1]-8,50,30,3,'#b08a50',4);}
  else if(n=='rope'){line([[x,y],[x+f*40,y+90],[x+f*120,y+80]],9,'#b9925a');}
  else if(n=='key'){g.save();g.translate(x,y-18);ell(0,-12,15,15,'#f2c23c',6);ell(0,-12,5,5,INK,0);limb([[0,3],[0,40]],8,'#f2c23c');line([[0,32],[14,32]],8,'#f2c23c');g.restore();}
  else if(n=='glass'){rr(x-20,y-50,40,66,6,'rgba(200,235,255,.85)',6);}
  else if(n=='sandal'){ell(x+f*26,y,46,17,'#3a6ad8');line([[x+f*8,y-10],[x+f*30,y],[x+f*8,y+10]],6,'#f4f0ff');}}

function dogBack(col){const c=col[0],dk=col[1];for(const x of[-58,52]){limb([[x,-80],[x,-16]],32,c);ell(x,-11,23,13,'#f4dcb4',6);}ell(0,-105,88,78,c);limb([[0,-130],[10,-190],[40,-215]],22,c);ell(0,-195,74,68,c);for(const s of[-1,1]){g.save();g.translate(s*66,-222);g.rotate(s*.35);ell(s*6,34,26,48,dk);g.restore();}line([[-50,-152],[0,-138],[50,-152]],14,'#e03a4a');}
function dog(st,col){const f=st.f,[br,tilt,lid0,sm,wide]=EMO[st.emo]||EMO.neutral,dark=col[1],c=col[0];
  g.save();const hop=st.hop?Math.abs(Math.sin(st.t*9))*34:0;g.translate(0,-hop+st.bob*.6);const sad=['sad','plead','scared','bored'].includes(st.emo);
  const tail=Math.sin(st.t*(st.emo=='happy'?14:3))*(st.emo=='happy'?.35:.08);limb([[-f*92,-112],[-f*135,-150+(sad?110:0)+tail*60],[-f*150+tail*40,-190+(sad?180:0)]],22,c);
  for(const[x,o]of[[-70,0],[-38,1],[34,2],[68,3]]){const sw=st.walk?Math.sin(st.walk+o*1.6)*22:0;limb([[f*x,-80],[f*x+sw,-16]],30,c);ell(f*x+sw+f*6,-11,23,13,'#f4dcb4',6);}
  ell(0,-100,112,64,c);ell(f*14,-72,60,28,'#f4dcb4',0);
  g.translate(f*82+st.turn*10,-190+(st.emo=='sleep'?30:0));if(st.sniff){g.translate(f*14,92+Math.sin(st.t*13)*9);g.rotate(f*.35);}g.rotate(st.tiltH+(sad?f*.1:0));
  cel(()=>{g.ellipse(0,0,86,80,0,0,TAU)},c,'rgba(60,20,30,.25)',-18,-12);
  const eu=st.emo=='alert'||st.emo=='shock'||st.emo=='surprised';for(const s of[-1,1]){g.save();g.translate(s*74,-38);g.rotate(s*(eu?-.6:.35));ell(s*8,eu?-4:32,28,eu?48:58,dark);g.restore();}
  ell(st.turn*8,34,50,38,'#f4dcb4',6);
  const lid=Math.max(lid0,st.blink);for(const s of[-1,1]){const x=s*31,y=-13;if(lid>.92)line([[x-14,y],[x,y+9],[x+14,y]],7);else{ell(x,y,18,21*wide,'#fffdf8',5);ell(x+st.lx*5,y+st.ly*6+3,12,14,'#1e0c22',0);ell(x-4+st.lx*5,y-3,5,5,'#fff',0);
        if(lid>0){g.save();path(()=>g.ellipse(x,y,18,21*wide,0,0,TAU));g.clip();g.fillStyle=c;g.fillRect(x-22,y-30,44,9+42*lid);line([[x-22,y-21+42*lid],[x+22,y-21+42*lid]],6);g.restore();}}
    line([[x-s*16,-42-br*10+tilt*8],[x+s*17,-42-br*10-tilt*5]],9);}
  ell(st.turn*10,17,19,14,INK,0);ell(st.turn*10-5,13,5,3,'#fff',0);
  const v=st.open;if(v>.08){const h=8+28*v;path(()=>{g.moveTo(-24,44);g.quadraticCurveTo(0,38,24,44);g.quadraticCurveTo(18,44+h,0,44+h);g.quadraticCurveTo(-18,44+h,-24,44);});fs('#4a0f24',5);ell(0,44+h*.72,13,h*.3,'#e2607a',0);}
  else line([[-20,46-sm*4],[0,44+sm*9],[20,46-sm*4]],6);
  line([[-62,66],[0,82],[62,66]],22);line([[-62,66],[0,82],[62,66]],13,'#e03a4a');ell(0,93,12,12,'#f2c23c',4);
  g.restore();}
function cat(st){const c='#8f8aa6';g.save();g.translate(0,st.bob*.5);limb([[55,-30],[120,-40],[112,-110+Math.sin(st.t*2)*14]],22,c);ell(0,-70,68,72,c);for(const s of[-1,1])ell(s*30,-4,24,14,'#c9c4da',6);
  g.translate(0,-175);for(const s of[-1,1]){poly([[s*30,-52],[s*76,-98],[s*74,-24]],c);poly([[s*46,-52],[s*66,-76],[s*66,-42]],'#e9a0b0',0);}ell(0,0,80,68,c);
  const lid=Math.max(.3,st.blink);for(const s of[-1,1]){const x=s*31;if(lid>.92)line([[x-16,-4],[x+16,-4]],6);else{ell(x,-6,19,19,'#e8f040',5);ell(x+st.lx*5,-4,5,15,INK,0);g.save();path(()=>g.ellipse(x,-6,19,19,0,0,TAU));g.clip();g.fillStyle=c;g.fillRect(x-22,-30,44,5+38*lid);line([[x-22,-25+38*lid],[x+22,-25+38*lid]],5);g.restore();}}
  ell(0,17,9,7,'#e9708a',4);const v=st.open;if(v>.08)ell(0,36,11,4+13*v,'#4a0f24',4);else line([[-16,32],[0,27],[16,32]],5);for(const s of[-1,1])for(const k of[-1,0,1])line([[s*30,24+k*7],[s*100,20+k*17]],3,'#fff');g.restore();}
function rooster(st){g.save();g.translate(0,st.bob);const f=st.f;if(st.fly){g.rotate(-f*.25);for(let i=0;i<5;i++)ell(-f*(90+i*34),-40+Math.sin(st.t*9+i*2)*60,9,5,'#e0862d',3);}for(const[dy,col]of[[0,'#1f5a4a'],[24,'#14303a'],[48,'#1f5a4a']])limb([[-f*50,-80],[-f*130,-175+dy],[-f*130,-80+dy]],16,col);for(const x of[-18,22])line([[x,-50],[x,-4],[x+f*18,-2]],9,'#f2a22c');ell(0,-84,70,52,'#c2502d');ell(f*46,-150,38,40,'#e0862d');for(const k of[0,1,2])ell(f*(30+k*16),-192+Math.abs(k-1)*7,11,13,'#d8282f',5);poly([[f*78,-155],[f*112,-142],[f*76,-134]],'#f2c23c',5);ell(f*56,-156,7,7,INK,0);ell(f*68,-122,9,15,'#d8282f',4);if(st.fly){const a=Math.sin(st.t*28)*.9;for(const s of[-1,1]){g.save();g.translate(s*30,-95);g.rotate(s*(-.2-a*.7));ell(s*48,0,56,22,s<0?'#9c3c20':'#c2502d');g.restore();}}g.restore();}
const ANIMAL={dog:s=>dog(s,['#c9803e','#8a4a24']),dog2:s=>dog(s,['#8a86a0','#4f4b66']),cat,rooster};
function figure_(st){if(PEOPLE[st.who]){g.save();g.scale(PEOPLE[st.who].s,PEOPLE[st.who].s);human(st);g.restore();}else ANIMAL[st.who](st);}
