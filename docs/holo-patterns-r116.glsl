// 燙印打樣室 雷射圖紋原始碼（r116）：菱形、愛心、星形、閃星、花火
// 位置：index.html 內 const HOLO_GLSL=String.raw`...` 這一段。改完存檔、重新整理就生效。
//
// 常用可調數字：
//   N            每個週期（HT=300 單位）放幾格 → 越大越密
//   sz / R0      形狀大小（相對格子）
//   .045 / .024  框線粗細
//   hAng*1.3     隨觀看角度流動的速度（係數越大，轉一點角度就流動越多圈）
//   .15+.85*fu   移動框從最小 15% 到 100% 大小循環
//   回傳 vec4(光柵角度, 色帶位置, 高度, 強度)：強度負值＝銀底不壓暗、正值＝有繞射彩光

// ---- 共用 ----
float htri(float x){ return 1.-abs(fract(x)-.5)*2.; } /* 0→1→0 循環 */
float sdHeart(vec2 p){ p.x=abs(p.x); if(p.y+p.x>1.) return sqrt(hd2(p-vec2(.25,.75)))-.35355; return sqrt(min(hd2(p-vec2(0.,1.)),hd2(p-.5*max(p.x+p.y,0.))))*sign(p.x-p.y); }
float sdStar5(vec2 p, float r, float rf){ const vec2 k1=vec2(.809017,-.587785); const vec2 k2=vec2(-.809017,-.587785); p.x=abs(p.x); p-=2.*max(dot(k1,p),0.)*k1; p-=2.*max(dot(k2,p),0.)*k2; p.x=abs(p.x); p.y-=r;

// ---- 愛心（kind=0）／星形（kind=1）----
vec4 hShapesW(vec2 p, float N, float kind){ /* 愛心／星形（r115，依實拍）：銀底上密集散布、大小角度全隨機。
     愛心＝外框＋內小框的空心愛心；星形＝淡淡的壓紋星形鋪滿，其中隨角度輪流亮起彩色實心星。亮起的位置隨觀看角度由大到小、由小到大移動 */
  float cs=HT/N, pw=(abs(dFdx(p.x))+abs(dFdy(p.x))+abs(dFdx(p.y))+abs(dFdy(p.y)))*.5+1e-4; vec2 n=floor(p/cs); float bi=0., ba=0., bz=0., ghost=0.; vec2 bq=vec2(0.);
  for(int L=0;L<2;L++) for(int j=-1;j<=1;j++) for(int i=-1;i<=1;i++){ float fl=float(L); vec2 c=n+vec2(float(i),float(j)), cm=mod(c,N)+fl*17.;
    vec2 ctr=(c+.15+.7*h22(cm))*cs; float sz=kind<.5?cs*(fl<.5?.5+.35*h21(cm+9.):.25+.2*h21(cm+9.)):cs*(fl<.5?.9+.6*h21(cm+9.):.22+.2*h21(cm+9.)), rot=h21(cm+5.)*6.2832, ph=h21(cm+3.);
    if(fl>.5&&h21(cm+21.)>(kind<.5?.3:.55)) continue; /* 第二層只放一部分 */
    vec2 q=hrot(p-ctr,rot)/sz; float aa=pw/sz*1.3, it=0.;
    if(kind<.5){ vec2 hq=vec2(q.x,-q.y); float d=sdHeart(hq+vec2(0.,.55)), o1=1.-smoothstep(.05-aa,.05+aa,abs(d)); float u=hAng*1.3+ph; it=o1*.4; /* 外框（淡）＋兩層隨角度往外／往內移動的同心亮框 */
      for(int k2=0;k2<2;k2++){ float fu=fract(u+float(k2)*.5), sc=.15+.85*fu; float dk=sdHeart(hq/sc+vec2(0.,.55))*sc, ok=(1.-smoothstep(.045-aa,.045+aa,abs(dk)))*sin(3.1416*fu); it=max(it,ok); } }
    else { float d=sdStar5(q,.5,.42), m=1.-smoothstep(-aa,aa,d), lit=fl>.5?smoothstep(.6,.92,htri(hAng*1.4+ph)):0., ed=1.-smoothstep(.06-aa,.06+aa,abs(d)); /* 大星只是淡壓紋，小星隨角度亮起 */
      ghost=max(ghost,m*.5); float mv=0.; for(int k2=0;k2<2;k2++){ float fu=fract(hAng*1.3+ph+float(k2)*.5), sc=.15+.85*fu; mv=max(mv,(1.-smoothstep(.05-aa,.05+aa,abs(sdStar5(q/sc,.5,.42)*sc)))*sin(3.1416*fu)); }
      it=max(max(m*.55,ed),mv)*lit; } /* 亮星內有同心星框往外／往內移動；大星只是淡壓紋 */
    if(it>bi){ bi=it; bq=q; ba=ph*6.2832+(rot+atan(q.y,q.x))*.1; bz=ph; } } /* 每顆一個主色，沿輪廓略有變化 */ /* 光柵沿輪廓切線：朝向光的那段亮，其餘淡 → 一段段的彩色弧線 */
  if(bi<.04) return vec4(hnzT(p,vec2(160.))*.6,.5,ghost*.06,-.05); /* 未亮起：銀底上的淡壓紋 */
  return vec4(ba,.3+.45*bz,(ghost+bi)*.02,kind<.5?.35+.65*bi:.4+.6*bi); }

// ---- 以下在 holoPatP() 內 ----
// 閃星
  if(k==28.){ /* 閃星（r115，依 LB9516 實拍）：銀底上散布小圓圈、小亮點、四角星芒與帶放射細線的小花火；亮度隨觀看角度輪流變化 */
    float N=18., cs=HT/N; vec2 n=floor(p/cs); float bi=0., ba=0., bz=0.;
    for(int j=-1;j<=1;j++) for(int i=-1;i<=1;i++){ vec2 c=n+vec2(float(i),float(j)), cm=mod(c,N); vec2 ctr=(c+.15+.7*h22(cm+3.))*cs, d=(p-ctr)/cs; float ty=h21(cm+8.), ph=h21(cm+4.), r=length(d), a=atan(d.y,d.x), aa=pw/cs*1.3, v=0.;
      if(ty<.55){ float R=.1+.14*h21(cm+9.); v=1.-smoothstep(.018-aa,.018+aa,abs(r-R)); }                                   /* 小圓圈 */
      else if(ty<.88){ float R=.035+.05*h21(cm+9.); v=1.-smoothstep(R-aa,R+aa,r); }                                         /* 小亮點 */
      else if(ty<.96){ vec2 q=hrot(d,h21(cm+5.)*.8)/(.22+.2*h21(cm+9.)); float m=sqrt(abs(q.x))+sqrt(abs(q.y)), am=fwidth(m)+1e-3; v=1.-smoothstep(.55-am,.55+am,m); v=max(v,(1.-smoothstep(0.,.015+aa,min(abs(q.x),abs(q.y))))*step(max(abs(q.x),abs(q.y)),1.)*(1.-max(abs(q.x),abs(q.y)))); } /* 四角星芒 */
      else { float R=.22+.1*h21(cm+9.), tick=step(.55,fract(a/6.2832*36.)); v=max(1.-smoothstep(.02-aa,.02+aa,abs(r-R*.45)),tick*(1.-smoothstep(.0,.02+aa,abs(r-R*.8)-R*.18))); v=max(v,1.-smoothstep(.06-aa,.06+aa,r)); } /* 小花火 */
      v*=.3+.7*pow(htri(hAng*1.4+ph),2.); if(v>bi){ bi=v; ba=ph*6.2832+a*.15; bz=h21(cm+6.); } }
    return bi>.04?vec4(ba,.35+.4*bz,0.,-(.15+.85*bi)):vec4(hnzT(p,vec2(180.))*.6,.5,0.,-.05); } /* 負值：銀底不壓暗，只疊淡彩 */

// 菱形
  if(k==29.){ /* 菱形（LB9518，r115 依實拍）：45° 方格，大格、小格棋盤交錯，邊角微疊；每格是 2～3 層同心細方框、框內暗；
       亮起的框隨觀看角度由外往內、由內往外移動 */
    float N=12.; vec2 q=vec2(p.x+p.y,p.x-p.y)*.7071/(HT*1.4142/N); float aa=pw*.7071/(HT*1.4142/N)*1.2; float lb=hpv(hp1,1.), ls=hpv(hp2,1.), lw=hpv(hp3,1.);
    vec2 c0=floor(q); float bi=0., ba=0., inside=0.;
    for(int j=-1;j<=1;j++) for(int i=-1;i<=1;i++){ vec2 c=c0+vec2(float(i),float(j)), f=q-c-.5; float big=1.-mod(c.x+c.y,2.), hc=h21(mod(c,N*.5)+big*3.);
      float R0=big>.5?.41*lb:.31*ls, u=hAng*1.3+hc*.3+big*.5;
      for(int r=0;r<3;r++){ float fu=fract(u+float(r-1)*.5), rr=r==0?R0:R0*(.12+.88*fu); vec2 dq=abs(f)-vec2(rr-.03); float sd=length(max(dq,0.))+min(max(dq.x,dq.y),0.)-.03; /* r=0：固定外框（較淡）；r=1,2：隨角度往外／往內移動的同心框 */
        if(r==0&&sd<0.) inside=1.; float ln=1.-smoothstep(.024*lw-aa,.024*lw+aa,abs(sd)); float v=ln*(r==0?.45:sin(3.1416*fu));
        if(v>bi){ bi=v; ba=atan(f.y,f.x)*.5+.785+hc*2.+float(r); } } }
    if(bi<.04) return vec4(hnzT(p,vec2(140.))*.5,.5,0.,inside>.5?.1:.16); /* 框內與框間都是暗面（實拍是深色鏡面底） */
    return vec4(ba,.38+.3*fract(ba*.37),bi*.012,.2+.8*bi); }

// 花火
  if(k==31.){ /* 花火（LB9516，r116）：銀底上大小不一的煙火——放射細刺、刻點圓環、亮芯；亮環隨觀看角度往外／往內擴散 */
    float N=7., cs=HT/N; vec2 n=floor(p/cs); float bi=0., ba=0., bz=0.;
    for(int L=0;L<2;L++) for(int j=-1;j<=1;j++) for(int i=-1;i<=1;i++){ float fl=float(L); vec2 c=n+vec2(float(i),float(j)), cm=mod(c,N)+fl*13.; if(fl>.5&&h21(cm+2.)>.6) continue;
      vec2 ctr=(c+.2+.6*h22(cm))*cs; float sz=cs*(fl<.5?.38+.22*h21(cm+9.):.16+.12*h21(cm+9.)); vec2 d=(p-ctr)/sz; float r=length(d); if(r>1.15) continue;
      float a=atan(d.y,d.x), ty=h21(cm+8.), ph=h21(cm+4.), aa=pw/sz*1.3, nt=floor(18.+30.*h21(cm+6.)), sp=fract(a/6.2832*nt+h21(cm+7.)), v=0.;
      for(int k2=0;k2<2;k2++){ float fu=fract(hAng*1.2+ph+float(k2)*.5), R=.15+.85*fu, fade=sin(3.1416*fu), rv;
        if(ty<.55) rv=(1.-smoothstep(.0,.05+aa,abs(r-R)-.07))*step(abs(sp-.5),.2);                                       /* 刻點圓環 */
        else rv=(1.-smoothstep(.0,.03+aa,abs(sp-.5)*r*.35))*smoothstep(R-.35,R,r)*(1.-smoothstep(R,R+.05+aa,r)); /* 放射細刺 */
        v=max(v,rv*fade); }
      v=max(v,(1.-smoothstep(.06-aa,.12+aa,r))*step(.5,h21(cm+10.))*(.5+.5*htri(hAng*1.2+ph)));                          /* 亮芯 */
      if(v>bi){ bi=v; ba=ph*6.2832+a*.2; bz=h21(cm+11.); } }
    return bi>.04?vec4(ba,.32+.45*bz,0.,.25+.75*bi):vec4(hnzT(p,vec2(180.))*.6,.5,0.,-.05); }
