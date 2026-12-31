// relevo.js - desenha linhas de crista (perfis de altitude empilhados). Versão enxuta do desenhista do Atlas atual, com os mesmos pacotes de dados.
const Relevo=(()=>{
const COR={line:'#9fc2ae',top:'#f3cf55',esc:'#e8458f',bg:'#0a2a21'},USO=['#7dc975','#f5b3c8','#7a5900','#edde8e','#db4d4f'],AP=['#c9d3ce','#338ced','#d28e05','#00a888','#e24d8b'],EV=['#c9d3ce','#1757ac','#338ced','#84b9f3','#cce3fd'];
const inflar=async b=>new Uint8Array(await new Response(new Blob([Uint8Array.from(atob(b),c=>c.charCodeAt(0))]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer());
async function abrir(url,aviso){                       // baixa mostrando o que já chegou, depois decodifica
  const r=await fetch(url);if(!r.ok)throw Error(url+': '+r.status);const rd=r.body.getReader(),ps=[];let n=0;
  for(;;){const{done,value}=await rd.read();if(done)break;ps.push(value);n+=value.length;aviso&&aviso(n)}
  const j=JSON.parse(await new Blob(ps).text()),[zb,cod,uid,uso,ap,cev]=await Promise.all([j.z,j.cod,j.uid_??j.uid,j.uso,j.ap,j.cev].map(inflar));
  const zd=new Int16Array(zb.buffer,zb.byteOffset,zb.byteLength/2),z=new Float32Array(j.nx*j.ny);
  for(let r=0;r<j.ny;r++){let a=0;for(let c=0;c<j.nx;c++){const i=r*j.nx+c;a+=zd[i];z[i]=j.zmin+a*j.zesc}}
  return faixa({nx:j.nx,ny:j.ny,dx:j.dx,dy:j.dy,z,cod,uid,uso,ap,cev})}
function faixa(R){const v=[];let m=-1e9;const p=Math.max(1,R.z.length/40000|0);for(let i=0;i<R.z.length;i++)if(R.cod[i]!==255){if(R.z[i]>m)m=R.z[i];if(i%p==0)v.push(R.z[i])}v.sort((a,b)=>a-b);R.zmax=m;R.zref=v[v.length*.02|0]??0;return R}
function recorta(R,u){                                 // janela do mapa nacional em volta de uma chapada
  let a=1e9,b=-1,c=1e9,d=-1;for(let i=0;i<R.uid.length;i++)if(R.uid[i]===u&&R.cod[i]!==255){const x=i%R.nx,y=i/R.nx|0;a=Math.min(a,x);b=Math.max(b,x);c=Math.min(c,y);d=Math.max(d,y)}
  if(b<0)return null;const mg=Math.max(12,(b-a)*.2|0,(d-c)*.2|0);a=Math.max(0,a-mg);c=Math.max(0,c-mg);b=Math.min(R.nx-1,b+mg);d=Math.min(R.ny-1,d+mg);
  const nx=b-a+1,ny=d-c+1,o={nx,ny,dx:R.dx,dy:R.dy};for(const k of['z','cod','uid','uso','ap','cev']){o[k]=new R[k].constructor(nx*ny);for(let y=0;y<ny;y++)o[k].set(R[k].subarray((c+y)*R.nx+a,(c+y)*R.nx+a+nx),y*nx)}return faixa(o)}
function desenha(cv,R,o){                              // o: sp (m entre linhas), ex (exagero), az, modo, sel, foco (apaga as vizinhas)
  const q=Math.min(devicePixelRatio||1,2),W=Math.round(cv.clientWidth*q),H=Math.round(cv.clientHeight*q);if(!W||!H)return;if(cv.width!==W||cv.height!==H){cv.width=W;cv.height=H}
  const g=cv.getContext('2d'),{nx,ny,dx,dy,z,cod,uid}=R,f=(o.az||0)*Math.PI/180,sn=Math.sin(f),cs=Math.cos(f),cx=nx*dx/2,cy=-ny*dy/2;g.fillStyle=COR.bg;g.fillRect(0,0,W,H);
  const um=Math.abs(cx*cs)+Math.abs(cy*sn),dm=Math.abs(cx*sn)+Math.abs(cy*cs),rel=(R.zmax-R.zref)*o.ex*.55,s=Math.min(W*.98/(2*um),H*.97/(2*dm+rel)),ox=(W-2*um*s)/2,oy=(H-(2*dm+rel)*s)/2;
  const ps=Math.max(dx*.7,2*um/(W/1.3)),N=(2*um/ps|0)+1,X=i=>ox+i*ps*s,fa=.55*o.sp*s,lw=Math.max(.6,.5*q),L=[];
  const cor=k=>{const c=cod[k]===255?255:cod[k]%200;if(c!==1&&c!==2||o.modo==='relevo')return'';const m=o.modo;if(m==='uso')return USO[R.uso[k]]||'';if(m==='ap')return AP[R.ap[k]]||'';if(m==='coletas')return R.cev[k]===255?'':EV[R.cev[k]];return COR.top};
  for(let d=dm-o.sp/2;d>-dm;d-=o.sp){const Y=new Float32Array(N),K=new Int32Array(N).fill(-1);
    for(let i=0;i<N;i++){const u=i*ps-um,x=cx+u*cs+d*sn,y=cy-u*sn+d*cs,c=x/dx-.5,r=-y/dy-.5;if(c<0||r<0||c>nx-1||r>ny-1)continue;const c0=c|0,r0=r|0,c1=Math.min(c0+1,nx-1),r1=Math.min(r0+1,ny-1),k=Math.round(r)*nx+Math.round(c);if(cod[k]===255)continue;
      const a=c-c0,b=r-r0,h=(z[r0*nx+c0]*(1-a)+z[r0*nx+c1]*a)*(1-b)+(z[r1*nx+c0]*(1-a)+z[r1*nx+c1]*a)*b;Y[i]=oy+(dm+rel-(d+(h-R.zref)*o.ex))*s;K[i]=k}
    L.push({Y,K});
    for(let i=0;i<N;i++){if(K[i]<0)continue;let j=i;while(j+1<N&&K[j+1]>=0)j++;
      const tr=(a,b)=>{g.beginPath();g.moveTo(X(a),Y[a]);for(let k=a+1;k<=b;k++)g.lineTo(X(k),Y[k])};
      tr(i,j);g.lineTo(X(j),H);g.lineTo(X(i),H);g.fillStyle=COR.bg;g.fill();
      const grupos=(fn,pinta)=>{for(let a=i;a<=j;a++){const c=fn(K[a]);if(!c)continue;let b=a;while(b+1<=j&&fn(K[b+1])===c)b++;pinta(a,Math.min(b+1,j),c);a=b}};
      grupos(cor,(a,b,c)=>{const top=cod[K[a]]%200===1,al=(top?.85:.4)*(o.foco&&uid[K[a]]!==o.sel?.35:1);tr(a,b);for(let k=b;k>=a;k--)g.lineTo(X(k),Y[k]+fa);g.closePath();g.globalAlpha=al;g.fillStyle=c;g.fill();g.globalAlpha=1});
      tr(i,j);g.strokeStyle=COR.line;g.globalAlpha=.8;g.lineWidth=lw;g.stroke();g.globalAlpha=1;
      if(o.modo==='chapadas')grupos(k=>cod[k]>=200&&cod[k]!==255?COR.esc:'',(a,b,c)=>{tr(a,b);g.strokeStyle=c;g.lineWidth=lw*3;g.stroke()});
      if(!o.foco&&o.sel!=null)grupos(k=>uid[k]===o.sel?'#fff':'',(a,b,c)=>{tr(a,b);g.strokeStyle=c;g.lineWidth=lw*2.6;g.stroke()});
      i=j}}
  cv.toque=e=>{const b=cv.getBoundingClientRect(),y=(e.clientY-b.top)*q,i=Math.round(((e.clientX-b.left)*q-ox)/(ps*s));   // chapada sob o toque, com folga de 14 px para o dedo
    const em=(i,y)=>{for(let p=L.length-1;p>=0;p--){const{Y,K}=L[p];if(!(i>=0&&i<N)||K[i]<0||Y[i]>y+2)continue;return uid[K[i]]===255?null:uid[K[i]]}return null};
    const pas=14*q/(ps*s);for(const f of[0,.5,1])for(let t=0;t<8;t++){const u=em(Math.round(i+pas*f*Math.cos(t*Math.PI/4)),y+14*q*f*Math.sin(t*Math.PI/4));if(u!=null)return u;if(!f)break}return null}}
return{abrir,recorta,desenha,USO,AP,EV,COR}})();
