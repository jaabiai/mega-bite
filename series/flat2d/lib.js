const W=1920,H=1080,INK='#2b1038',OL=8,TAU=Math.PI*2,U=235;
const cv=document.getElementById('c'),X=cv.getContext('2d');let g=X;
function path(f){g.beginPath();f();}
function fs(fill,ol=OL){g.fillStyle=fill;g.fill();if(ol){g.lineJoin='round';g.lineWidth=ol;g.strokeStyle=INK;g.stroke();}}
function ell(x,y,rx,ry,fill,ol=OL,rot=0){path(()=>g.ellipse(x,y,Math.abs(rx),Math.abs(ry),rot,0,TAU));fs(fill,ol);}
function rr(x,y,w,h,r,fill,ol=OL){path(()=>g.roundRect(x,y,w,h,r));fs(fill,ol);}
function poly(p,fill,ol=OL){path(()=>{g.moveTo(...p[0]);for(const q of p.slice(1))g.lineTo(...q);g.closePath()});fs(fill,ol);}
function line(p,w,col=INK){path(()=>{g.moveTo(...p[0]);if(p.length==3)g.quadraticCurveTo(...p[1],...p[2]);else for(const q of p.slice(1))g.lineTo(...q)});g.lineCap='round';g.lineJoin='round';g.lineWidth=w;g.strokeStyle=col;g.stroke();}
function limb(p,w,col){line(p,w+OL*1.7,INK);line(p,w,col);}
function grad(x0,y0,x1,y1,...s){const q=g.createLinearGradient(x0,y0,x1,y1);s.forEach((c,i)=>q.addColorStop(i/(s.length-1),c));return q;}
function glow(x,y,r,col){const q=g.createRadialGradient(x,y,0,x,y,r);q.addColorStop(0,col);q.addColorStop(1,'rgba(0,0,0,0)');g.fillStyle=q;g.fillRect(x-r,y-r,r*2,r*2);}
let seed=7;const rnd=()=>(seed=(seed*16807)%2147483647)/2147483647;
function text(s,x,y,size,col){g.fillStyle=col;g.font=size+'px Uroob';g.textAlign='center';g.fillText(s,x,y);}
function cel(shape,base,shade,dx,dy){g.beginPath();shape();g.fillStyle=base;g.fill();g.save();g.clip();g.beginPath();g.rect(-3000,-3000,6000,6000);g.translate(dx,dy);shape();g.fillStyle=shade;g.fill('evenodd');g.restore();g.beginPath();shape();g.lineWidth=OL;g.strokeStyle=INK;g.lineJoin='round';g.stroke();}
