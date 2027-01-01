// Рисованные герои сериала «Эрмек»: плоские цвета, толстый тёмный контур, большие глаза, брови, рот по виземам, слёзы.
// drawPerson(ctx, who, st): st = {x,y,s, emo:'neutral'|'sad'|'shock'|'happy'|'angry'|'cry', mouth:0..1 (открыт), look:[x,y], blink:0..1, t, armL, armR, flip}
(function(){
const OL='#2a1f24', LW=6;
const P={
 ermek:{skin:'#f6d2b8',skinSh:'#e8b598',hair:'#3b2a22',hairHi:'#6a4a3a',hairStyle:'fringe',top:'#5f7a8c',topSh:'#4c6372',inner:'#f1ede4',pants:'#34405a',shoes:'#f4f2ec',h:1,head:1,hood:true,iris:'#5a3b24'},
 ermek12:{skin:'#f8d6bd',skinSh:'#eab99c',hair:'#3b2a22',hairHi:'#6a4a3a',hairStyle:'messy',top:'#b07a55',topSh:'#976444',inner:'#b07a55',pants:'#46506a',shoes:'#7a6654',h:0.78,head:1.08,patch:true,iris:'#5a3b24'},
 aizhan:{skin:'#fbdcc6',skinSh:'#efc2a6',hair:'#6b3a24',hairHi:'#a0603c',hairStyle:'long',top:'#e58e8e',topSh:'#cf7676',inner:'#fff6ee',dress:true,dressCol:'#e58e8e',shoes:'#c96f6f',h:0.95,head:1,female:true,lips:'#d9646c',iris:'#4f7a5a'},
 bride:{skin:'#fbdcc6',skinSh:'#efc2a6',hair:'#6b3a24',hairHi:'#a0603c',hairStyle:'bun',top:'#fffdf8',topSh:'#efe8dc',inner:'#fffdf8',dress:true,dressCol:'#fffdf8',shoes:'#fffdf8',h:0.95,head:1,female:true,lips:'#d9646c',veil:true,iris:'#4f7a5a'},
 mama:{skin:'#f1c8ac',skinSh:'#e0ad8f',hair:'#5b4a44',hairHi:'#8c7a72',hairStyle:'momBun',top:'#9b8aa6',topSh:'#85749a',inner:'#5d5570',dress:true,dressCol:'#5d5570',shoes:'#3a3236',h:0.9,head:1,female:true,lips:'#c06a6e',wrinkles:true,iris:'#5a3b24'},
 father:{skin:'#efc4a6',skinSh:'#dca98a',hair:'#9c9894',hairHi:'#c9c6c2',hairStyle:'grey',top:'#3d4352',topSh:'#2f3442',inner:'#eef0f2',pants:'#3d4352',shoes:'#1e1e22',h:1.03,head:1,mustache:true,stern:true,tie:'#7a2a35',wrinkles:true,iris:'#4a4a52'},
 nurlan:{skin:'#f3cdb2',skinSh:'#e2b294',hair:'#1c1a1e',hairHi:'#4a4650',hairStyle:'slick',top:'#1f2330',topSh:'#151822',inner:'#f6f4ef',pants:'#1f2330',shoes:'#121216',h:1.02,head:1,tie:'#c9a45a',smirk:true,iris:'#3a2a20'},
};
window.PEOPLE=P;
function lighten(h,a){const n=parseInt(h.slice(1),16);const r=Math.min(255,(n>>16)+a),g=Math.min(255,((n>>8)&255)+a),b=Math.min(255,(n&255)+a);return `rgb(${r},${g},${b})`}
function path(c,pts,close=true){c.beginPath();c.moveTo(pts[0][0],pts[0][1]);for(let i=1;i<pts.length;i++){const p=pts[i];if(p.length===4)c.quadraticCurveTo(p[0],p[1],p[2],p[3]);else if(p.length===6)c.bezierCurveTo(...p);else c.lineTo(p[0],p[1]);}if(close)c.closePath()}
function fillStroke(c,fill,lw=LW){if(fill){c.fillStyle=fill;c.fill()}c.lineWidth=lw;c.strokeStyle=OL;c.lineJoin='round';c.lineCap='round';c.stroke()}
function ell(c,x,y,rx,ry,rot=0){c.beginPath();c.ellipse(x,y,rx,ry,rot,0,Math.PI*2)}
const EMO={ // брови: подъём внутр/внеш края, наклон; глаза: открытость; рот
 neutral:{bi:0,bo:0,eye:1,mouth:'flat',pupil:1},
 happy:{bi:-4,bo:-8,eye:0.85,mouth:'smile',pupil:1},
 sad:{bi:16,bo:-10,eye:0.8,mouth:'frown',pupil:1},
 cry:{bi:20,bo:-12,eye:0.55,mouth:'cry',pupil:1,tears:1},
 shock:{bi:18,bo:16,eye:1.35,mouth:'o',pupil:0.6},
 angry:{bi:-18,bo:8,eye:0.8,mouth:'angry',pupil:0.9},
 smirk:{bi:-6,bo:6,eye:0.8,mouth:'smirk',pupil:1},
};
function arm(c,p,sx,sy,st,side,len){ // рука: плечо -> кисть, простая дуга
 const a=st||{ang:side*12,bend:0};const ang=(a.ang||0)*Math.PI/180;
 const ex=sx+Math.sin(ang)*len*0.5+side*a.bend*20,ey=sy+Math.cos(ang)*len*0.5;
 const ang2=ang+(a.bend||0)*side*0.9;
 const hx=ex+Math.sin(ang2)*len*0.5,hy=ey+Math.cos(ang2)*len*0.5;
 c.lineCap='round';c.strokeStyle=OL;c.lineWidth=50+LW*2;c.beginPath();c.moveTo(sx,sy);c.quadraticCurveTo(ex,ey,hx,hy);c.stroke();
 c.strokeStyle=p.top;c.lineWidth=50;c.stroke();c.strokeStyle=p.topSh;c.lineWidth=16;c.beginPath();c.moveTo(sx+side*12,sy+10);c.quadraticCurveTo(ex+side*14,ey,hx+side*10,hy-20);c.stroke();
 ell(c,hx,hy+6,21,23);fillStroke(c,p.skin);
}
window.drawPerson=function(c,who,st){
 const p=P[who];st=Object.assign({x:540,y:1700,s:1,emo:'neutral',mouth:0,look:[0,0],blink:0,t:0},st);
 const E=EMO[st.emo]||EMO.neutral;
 c.save();c.translate(st.x,st.y);c.scale(st.s*(st.flip?-1:1),st.s);
 const H=p.h, breathe=Math.sin(st.t*2.2)*4;
 // --- ноги/низ
 const hip=-430*H, sh=-760*H+breathe;
 // тень
 c.fillStyle='rgba(20,25,35,.18)';ell(c,0,6,150,22);c.fill();
 if(p.dress){
  path(c,[[-120,sh+40],[120,sh+40],[175,-30],[0,-14,-175,-30]]);fillStroke(c,p.dressCol);
  if(p.veil){c.strokeStyle='#e9d8a6';c.lineWidth=6;for(const y of [-120,-90]){c.beginPath();c.moveTo(-160,y);c.quadraticCurveTo(0,y+18,160,y);c.stroke()}}
  
  // обувь
  for(const sx of [-50,50]){ell(c,sx,-8,40,20);fillStroke(c,p.shoes)}
 }else{
  for(const sx of [-52,52]){path(c,[[sx-42,hip],[sx+42,hip],[sx+36,-30],[sx-36,-30]]);fillStroke(c,p.pants);
   path(c,[[sx-44,-36],[sx+50,-36],[sx+58,-2,sx+30,4],[sx-46,4],[sx-52,-18,sx-44,-36]]);fillStroke(c,p.shoes)}
 }
 if(p.veil){const vy=sh-150*p.head;c.save();c.globalAlpha=0.5;path(c,[[-40,vy-140],[-230,vy+200,-200,sh+480],[200,sh+480],[230,vy+200,40,vy-140]]);c.fillStyle='#ffffff';c.fill();c.globalAlpha=0.35;c.lineWidth=4;c.strokeStyle=OL;c.stroke();c.restore()}
 if(p.hairStyle==='long'){const R=118,hy0=sh-150*p.head;c.save();c.translate(0,hy0);c.scale(p.head,p.head);path(c,[[-R-14,-30],[-R-44,180,-R-6,330],[-60,350,0,320],[60,350,R+6,330],[R+44,180,R+14,-30]]);fillStroke(c,p.hair);c.strokeStyle=p.hairHi;c.lineWidth=6;for(const sx of [-1,1]){c.beginPath();c.moveTo(sx*(R-6),60);c.quadraticCurveTo(sx*(R+20),200,sx*(R-4),310);c.stroke()}c.restore()}
 // --- руки сзади (дальняя)
 arm(c,p,-118,sh+70,st.armL||{ang:-9,bend:-0.12},-1,330*H);
 // --- туловище
 const tw=130;
 path(c,[[-tw,sh+40],[-tw+6,sh+10,-tw+40,sh],[tw-40,sh],[tw-6,sh+10,tw,sh+40],[tw+14,hip+30],[0,hip+48,-tw-14,hip+30]]);fillStroke(c,p.top);
 c.save();path(c,[[-tw,sh+40],[tw,sh+40],[tw+14,hip+30],[-tw-14,hip+30]]);c.clip();c.fillStyle=p.topSh;c.fillRect(tw-46,sh,80,hip-sh+60);c.restore();
 // внутр. вставка (футболка/рубашка)
 path(c,[[-34,sh+2],[34,sh+2],[20,hip+20],[-20,hip+20]]);fillStroke(c,p.inner,5);
 if(p.hood){path(c,[[-96,sh+6],[-60,sh-34,0,sh-30],[60,sh-34,96,sh+6],[40,sh+30,0,sh+30],[-40,sh+30,-96,sh+6]]);fillStroke(c,p.topSh,6);
  c.strokeStyle=OL;c.lineWidth=4;for(const x of [-22,22]){c.beginPath();c.moveTo(x,sh+26);c.lineTo(x+(x>0?4:-4),sh+120);c.stroke()}}
 if(p.tie){path(c,[[-12,sh+8],[12,sh+8],[18,sh+150],[0,sh+176],[-18,sh+150]]);fillStroke(c,p.tie,5);
  // лацканы
  path(c,[[-34,sh+2],[-90,sh+40],[-20,sh+190]],false);c.lineWidth=5;c.strokeStyle=OL;c.stroke();path(c,[[34,sh+2],[90,sh+40],[20,sh+190]],false);c.stroke()}
 if(p.patch){ell(c,70,hip-40,26,22,0.3);fillStroke(c,'#6a8a9a',5);c.setLineDash([6,6]);c.lineWidth=3;ell(c,70,hip-40,18,14,0.3);c.stroke();c.setLineDash([])}
 if(p.vest){path(c,[[-tw+4,sh+40],[-38,sh+6],[-30,hip+30],[-tw-10,hip+26]]);fillStroke(c,p.vest,5);path(c,[[tw-4,sh+40],[38,sh+6],[30,hip+30],[tw+10,hip+26]]);fillStroke(c,p.vest,5);
  c.strokeStyle='#d9a441';c.lineWidth=4;for(const sgn of [-1,1]){c.beginPath();c.moveTo(sgn*60,sh+60);c.lineTo(sgn*64,hip+10);c.stroke()}}
 if(p.veil){c.fillStyle='#efe3c6';for(let y=sh+40;y<hip;y+=40){ell(c,0,y,5,5);c.fill()}}
 if(st.apron){path(c,[[-60,sh+20],[60,sh+20],[96,sh+150],[100,hip+70],[0,hip+84,-100,hip+70],[-96,sh+150]]);fillStroke(c,'#fbf4e6',5);
  c.strokeStyle=OL;c.lineWidth=4;c.beginPath();c.moveTo(-60,sh+20);c.lineTo(-30,sh-4);c.moveTo(60,sh+20);c.lineTo(30,sh-4);c.stroke();
  if(window.ZARLOGO){const lw=110,lh=lw*676/787;c.drawImage(window.ZARLOGO,-lw/2,sh+70,lw,lh)}}
 // --- шея
 const hy=sh-150*p.head;
 path(c,[[-30,sh+6],[-28,hy+80],[28,hy+80],[30,sh+6]]);fillStroke(c,p.skinSh,5);
 // --- голова
 c.save();c.translate(0,hy);c.rotate((st.tilt||0)*Math.PI/180);c.scale(p.head,p.head);
 drawHead(c,p,who,st,E);
 c.restore();
 // --- ближняя рука
 arm(c,p,118,sh+70,st.armR||{ang:9,bend:0.12},1,330*H);
 c.restore();
};
function drawHead(c,p,who,st,E){
 const R=118;
 // волосы сзади
 if(p.hairStyle==='bun'||p.hairStyle==='momBun'){ell(c,0,-R-14,52,44);fillStroke(c,p.hair)}
 if(p.hairStyle==='braids'){path(c,[[-R-8,-20],[-R-20,160,-R+10,260],[R-10,260],[R+20,160,R+8,-20]]);fillStroke(c,p.hair)}
 if(p.hairStyle==='braids'){for(const sx of [-1,1]){let y=40;for(let i=0;i<6;i++){ell(c,sx*(R-4),y+i*42,20,26);fillStroke(c,p.hair,5)} ell(c,sx*(R-4),y+6*42,14,10);fillStroke(c,'#8e2b35',4)}}
 if(p.hairStyle==='scarf'){path(c,[[-R-26,-30],[-R-40,150,-R+20,190],[R-20,190],[R+40,150,R+26,-30],[R+10,-R-50,0,-R-46],[-R-10,-R-50,-R-26,-30]]);fillStroke(c,p.scarf)}

 // уши
 for(const sx of [-1,1]){ell(c,sx*(R-6),18,22,30);fillStroke(c,p.skin,6)}
 // лицо
 const face=()=>ell(c,0,4,R*1.04,R);
 face();fillStroke(c,p.skin);
 c.save();face();c.clip();c.fillStyle=p.skinSh;c.globalAlpha=0.35;ell(c,R*1.05,10,R*0.45,R*1.3);c.fill();c.restore();
 // румянец
 c.fillStyle='rgba(245,120,130,.35)';for(const sx of [-1,1]){ell(c,sx*68,46,20,12);c.fill()}
 if(p.wrinkles){c.strokeStyle='rgba(120,70,60,.3)';c.lineWidth=3;for(const sx of [-1,1]){c.beginPath();c.moveTo(sx*90,-6);c.lineTo(sx*100,-2);c.stroke();c.beginPath();c.moveTo(sx*28,64);c.quadraticCurveTo(sx*34,80,sx*30,92);c.stroke()}
  c.beginPath();c.moveTo(-30,-74);c.lineTo(30,-74);c.stroke()}
 // глаза-бусинки
 const ey=14,ex=44,eo=Math.max(0.05,(E.eye||1)*(1-st.blink));
 for(const sx of [-1,1]){
  const x=sx*ex+st.look[0]*6,y=ey+st.look[1]*4;
  c.fillStyle='#2a1f24';c.strokeStyle='#2a1f24';c.lineCap='round';
  if(E.mouth==='smile'&&!E.tears){c.beginPath();c.moveTo(x-14,y+4);c.quadraticCurveTo(x,y-14,x+14,y+4);c.lineWidth=7;c.stroke();continue}
  if(eo<0.2){c.beginPath();c.moveTo(x-13,y);c.quadraticCurveTo(x,y+8,x+13,y);c.lineWidth=6;c.stroke();continue}
  if(E.tears){c.beginPath();c.moveTo(x-14,y-2);c.quadraticCurveTo(x,y+10,x+14,y-2);c.lineWidth=7;c.stroke();continue}
  const k=E.mouth==='o'?1.35:1;
  ell(c,x,y,11*k,14*k*eo);c.fill();
  ell(c,x-4*k,y-5*k*eo,4.5*k,4.5*k);c.fillStyle='#fff';c.fill();ell(c,x+4*k,y+5*k*eo,2,2);c.fill();
  if(p.female){c.lineWidth=4;c.strokeStyle='#2a1f24';c.beginPath();c.moveTo(x+sx*9,y-10*eo);c.lineTo(x+sx*17,y-15*eo);c.stroke()}
 }
 // брови
 if(E.tears){const tt=(st.t*0.9)%1;for(const sx of [-1,1]){const x0=sx*(ex+6),yy=ey+14+tt*60;c.beginPath();c.moveTo(x0,ey+6);c.quadraticCurveTo(x0+sx*4,yy-14,x0+sx*2,yy);c.lineWidth=6;c.strokeStyle='rgba(120,185,255,.9)';c.stroke();
   ell(c,x0+sx*2,yy+5,7,9);c.fillStyle='rgba(150,205,255,.95)';c.fill();c.lineWidth=2.5;c.strokeStyle='#2a1f24';c.stroke()}}
 const by=ey-34;
 for(const sx of [-1,1]){
  const xi=sx*30,xo=sx*58, yi=by-(E.bi||0)*0.7+(p.stern?6:0), yo=by-(E.bo||0)*0.7;
  c.beginPath();c.moveTo(xi,yi);c.lineTo(xo,yo);c.lineWidth=p.female?5:7;c.lineCap='round';c.strokeStyle=p.hairStyle==='grey'?'#7d7873':'#3a2a24';c.stroke();
 }
 // нос
 ell(c,0,40,5,3.5);c.fillStyle='rgba(170,90,80,.45)';c.fill();
 // усы
 if(p.mustache){path(c,[[-30,60],[-14,50,0,56],[14,50,30,60],[14,62,0,60],[-14,62,-30,60]]);fillStroke(c,'#8a8580',3)}
 // рот
 drawMouth(c,p,st,E);
 // волосы спереди / головной убор
 hairFront(c,p,R,st);
}
function drawMouth(c,p,st,E){
 const my=70, m=Math.max(0,Math.min(1,st.mouth||0));
 c.lineWidth=6;c.strokeStyle=OL;
 let shape=E.mouth;
 if(p.smirk&&shape==='flat')shape='smirk';
 if(m>0.08||shape==='o'||shape==='cry'){
  // открытый рот: ширина/высота зависят от эмоции и громкости
  const w=shape==='o'?14+6*m:shape==='smile'?26:shape==='cry'?24:18+5*m, h=(shape==='o'?16:4)+20*m+(shape==='cry'?14:0);
  const curve=shape==='smile'?10:shape==='frown'||shape==='cry'?-10:0;
  const mp=()=>{c.beginPath();c.moveTo(-w,my-curve*0.3);c.quadraticCurveTo(0,my-h*0.35-curve*0.2,w,my-curve*0.3);c.quadraticCurveTo(0,my+h*1.25+curve,-w,my-curve*0.3);c.closePath()};
  mp();c.fillStyle='#5a1f24';c.fill();
  c.save();mp();c.clip();c.fillStyle='#f6f1ea';c.fillRect(-w,my-h,w*2,h*0.55+4);c.fillStyle='#d9646c';ell(c,0,my+h*0.85,w*0.62,h*0.32);c.fill();c.restore();
  mp();c.lineWidth=6;c.strokeStyle=OL;c.stroke();
 }else{
  c.beginPath();
  if(shape==='smile'){c.moveTo(-20,my-4);c.quadraticCurveTo(0,my+16,20,my-4)}
  else if(shape==='frown'){c.moveTo(-16,my+6);c.quadraticCurveTo(0,my-6,16,my+6)}
  else if(shape==='angry'){c.moveTo(-14,my+4);c.quadraticCurveTo(0,my-2,14,my+4)}
  else if(shape==='smirk'){c.moveTo(-14,my+2);c.quadraticCurveTo(6,my+8,18,my-4)}
  else {c.moveTo(-12,my+1);c.quadraticCurveTo(0,my+7,12,my+1)}
  c.stroke();
  
 }
}
function hairFront(c,p,R,st){
 const hs=p.hairStyle;
 const hi=(pts)=>{c.strokeStyle=p.hairHi;c.lineWidth=6;c.lineCap='round';c.beginPath();c.moveTo(...pts[0]);c.quadraticCurveTo(...pts[1],...pts[2]);c.stroke()};
 if(hs==='fringe'){path(c,[[-R-8,10],[-R-16,-R-20,0,-R-30],[R+16,-R-20,R+8,10],[R-6,-36],[R-20,-80,R-56,-66],[70,-110,30,-74],[10,-112,-24,-80],[-60,-116,-84,-70],[-104,-80,-R+2,-24]]);fillStroke(c,p.hair);hi([[-50,-R-10],[10,-R-24],[60,-R-6]])}
 else if(hs==='messy'){path(c,[[-R-10,12],[-R-30,-R-24,-10,-R-42],[R+40,-R-30,R+10,12],[R-10,-44],[R-40,-60,R-50,-40],[R-50,-90,R-80,-64],[40,-96,14,-60],[-10,-100,-40,-62],[-64,-96,-80,-56],[-110,-70,-R+2,-26]]);fillStroke(c,p.hair);hi([[-40,-R-14],[0,-R-34],[50,-R-14]])}
 else if(hs==='long'||hs==='bun'){path(c,[[-R-12,30],[-R-16,-R-26,0,-R-26],[R+16,-R-26,R+12,30],[R-4,-30],[R-10,-80,40,-96],[70,-60,-10,-100],[-70,-100,-R+6,-20]]);fillStroke(c,p.hair);hi([[-60,-R-6],[-10,-R-22],[40,-R-14]])}
 else if(hs==='momBun'){path(c,[[-R-8,0],[-R-12,-R-20,0,-R-22],[R+12,-R-20,R+8,0],[R-8,-50],[40,-96,0,-90],[-40,-96,-R+8,-50]]);fillStroke(c,p.hair);hi([[-50,-R-4],[0,-R-18],[50,-R-4]])}
 else if(hs==='slick'){path(c,[[-R-4,0],[-R-8,-R-20,10,-R-26],[R+10,-R-20,R+4,-6],[R-16,-60],[40,-100,-20,-84],[-80,-86,-R+8,-44]]);fillStroke(c,p.hair);hi([[-40,-R+4],[20,-R-6],[70,-R+20]])}
 else if(hs==='grey'){path(c,[[-R-6,-10],[-R-10,-R-16,0,-R-20],[R+10,-R-16,R+6,-10],[R-10,-56],[30,-92,-20,-86],[-70,-88,-R+10,-50]]);fillStroke(c,p.hair);hi([[-50,-R],[0,-R-14],[50,-R]])}
 if(p.veil){ // диадема
  c.fillStyle='#e9d8a6';path(c,[[-70,-R-4],[-40,-R-30],[-20,-R-12],[0,-R-44],[20,-R-12],[40,-R-30],[70,-R-4],[0,-R-14,-70,-R-4]]);fillStroke(c,'#f2e3b3',4);
  c.fillStyle='#fff';for(const x of [-40,0,40]){ell(c,x,-R-24-(x?0:12),6,6);c.fill()}}
}
})();
