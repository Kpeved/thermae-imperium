(function(){const e=document.createElement("link").relList;if(e&&e.supports&&e.supports("modulepreload"))return;for(const n of document.querySelectorAll('link[rel="modulepreload"]'))i(n);new MutationObserver(n=>{for(const s of n)if(s.type==="childList")for(const a of s.addedNodes)a.tagName==="LINK"&&a.rel==="modulepreload"&&i(a)}).observe(document,{childList:!0,subtree:!0});function t(n){const s={};return n.integrity&&(s.integrity=n.integrity),n.referrerPolicy&&(s.referrerPolicy=n.referrerPolicy),n.crossOrigin==="use-credentials"?s.credentials="include":n.crossOrigin==="anonymous"?s.credentials="omit":s.credentials="same-origin",s}function i(n){if(n.ep)return;n.ep=!0;const s=t(n);fetch(n.href,s)}})();/**
 * @license
 * Copyright 2010-2024 Three.js Authors
 * SPDX-License-Identifier: MIT
 */const Ko="170",Fu=0,Ll=1,Bu=2,vh=1,xh=2,Di=3,ki=0,Ft=1,zt=2,Bi=0,qn=1,Qn=2,Pl=3,Dl=4,Ou=5,pn=100,ku=101,zu=102,Gu=103,Hu=104,Wu=200,Vu=201,Xu=202,Yu=203,Ka=204,ja=205,Zu=206,qu=207,Ku=208,ju=209,Ju=210,Qu=211,$u=212,ed=213,td=214,Ja=0,Qa=1,$a=2,vn=3,eo=4,to=5,io=6,no=7,_h=0,id=1,nd=2,en=0,yh=1,Mh=2,wh=3,jo=4,sd=5,Sh=6,bh=7,Nl="attached",rd="detached",Th=300,$n=301,es=302,so=303,ro=304,Jr=306,tn=1e3,Vt=1001,Vr=1002,Rt=1003,Ah=1004,Rs=1005,Yt=1006,Fr=1007,Ui=1008,zi=1009,Eh=1010,Ch=1011,zs=1012,Jo=1013,xn=1014,pi=1015,ri=1016,Qo=1017,$o=1018,ts=1020,Rh=35902,Ih=1021,Lh=1022,si=1023,Ph=1024,Dh=1025,Kn=1026,is=1027,el=1028,tl=1029,Nh=1030,il=1031,nl=1033,Br=33776,Or=33777,kr=33778,zr=33779,ao=35840,oo=35841,lo=35842,co=35843,ho=36196,uo=37492,fo=37496,po=37808,mo=37809,go=37810,vo=37811,xo=37812,_o=37813,yo=37814,Mo=37815,wo=37816,So=37817,bo=37818,To=37819,Ao=37820,Eo=37821,Gr=36492,Co=36494,Ro=36495,Uh=36283,Io=36284,Lo=36285,Po=36286,Fh=2200,ad=2201,od=2202,Gs=2300,Hs=2301,la=2302,Wn=2400,Vn=2401,Xr=2402,sl=2500,ld=2501,cd=0,Bh=1,Do=2,hd=3200,ud=3201,Oh=0,dd=1,Ji="",yt="srgb",Gt="srgb-linear",Qr="linear",at="srgb",bn=7680,Ul=519,fd=512,pd=513,md=514,kh=515,gd=516,vd=517,xd=518,_d=519,No=35044,Fl="300 es",Fi=2e3,Yr=2001;class yn{addEventListener(e,t){this._listeners===void 0&&(this._listeners={});const i=this._listeners;i[e]===void 0&&(i[e]=[]),i[e].indexOf(t)===-1&&i[e].push(t)}hasEventListener(e,t){if(this._listeners===void 0)return!1;const i=this._listeners;return i[e]!==void 0&&i[e].indexOf(t)!==-1}removeEventListener(e,t){if(this._listeners===void 0)return;const n=this._listeners[e];if(n!==void 0){const s=n.indexOf(t);s!==-1&&n.splice(s,1)}}dispatchEvent(e){if(this._listeners===void 0)return;const i=this._listeners[e.type];if(i!==void 0){e.target=this;const n=i.slice(0);for(let s=0,a=n.length;s<a;s++)n[s].call(this,e);e.target=null}}}const Lt=["00","01","02","03","04","05","06","07","08","09","0a","0b","0c","0d","0e","0f","10","11","12","13","14","15","16","17","18","19","1a","1b","1c","1d","1e","1f","20","21","22","23","24","25","26","27","28","29","2a","2b","2c","2d","2e","2f","30","31","32","33","34","35","36","37","38","39","3a","3b","3c","3d","3e","3f","40","41","42","43","44","45","46","47","48","49","4a","4b","4c","4d","4e","4f","50","51","52","53","54","55","56","57","58","59","5a","5b","5c","5d","5e","5f","60","61","62","63","64","65","66","67","68","69","6a","6b","6c","6d","6e","6f","70","71","72","73","74","75","76","77","78","79","7a","7b","7c","7d","7e","7f","80","81","82","83","84","85","86","87","88","89","8a","8b","8c","8d","8e","8f","90","91","92","93","94","95","96","97","98","99","9a","9b","9c","9d","9e","9f","a0","a1","a2","a3","a4","a5","a6","a7","a8","a9","aa","ab","ac","ad","ae","af","b0","b1","b2","b3","b4","b5","b6","b7","b8","b9","ba","bb","bc","bd","be","bf","c0","c1","c2","c3","c4","c5","c6","c7","c8","c9","ca","cb","cc","cd","ce","cf","d0","d1","d2","d3","d4","d5","d6","d7","d8","d9","da","db","dc","dd","de","df","e0","e1","e2","e3","e4","e5","e6","e7","e8","e9","ea","eb","ec","ed","ee","ef","f0","f1","f2","f3","f4","f5","f6","f7","f8","f9","fa","fb","fc","fd","fe","ff"];let Bl=1234567;const Ds=Math.PI/180,ns=180/Math.PI;function ai(){const r=Math.random()*4294967295|0,e=Math.random()*4294967295|0,t=Math.random()*4294967295|0,i=Math.random()*4294967295|0;return(Lt[r&255]+Lt[r>>8&255]+Lt[r>>16&255]+Lt[r>>24&255]+"-"+Lt[e&255]+Lt[e>>8&255]+"-"+Lt[e>>16&15|64]+Lt[e>>24&255]+"-"+Lt[t&63|128]+Lt[t>>8&255]+"-"+Lt[t>>16&255]+Lt[t>>24&255]+Lt[i&255]+Lt[i>>8&255]+Lt[i>>16&255]+Lt[i>>24&255]).toLowerCase()}function Tt(r,e,t){return Math.max(e,Math.min(t,r))}function rl(r,e){return(r%e+e)%e}function yd(r,e,t,i,n){return i+(r-e)*(n-i)/(t-e)}function Md(r,e,t){return r!==e?(t-r)/(e-r):0}function Ns(r,e,t){return(1-t)*r+t*e}function wd(r,e,t,i){return Ns(r,e,1-Math.exp(-t*i))}function Sd(r,e=1){return e-Math.abs(rl(r,e*2)-e)}function bd(r,e,t){return r<=e?0:r>=t?1:(r=(r-e)/(t-e),r*r*(3-2*r))}function Td(r,e,t){return r<=e?0:r>=t?1:(r=(r-e)/(t-e),r*r*r*(r*(r*6-15)+10))}function Ad(r,e){return r+Math.floor(Math.random()*(e-r+1))}function Ed(r,e){return r+Math.random()*(e-r)}function Cd(r){return r*(.5-Math.random())}function Rd(r){r!==void 0&&(Bl=r);let e=Bl+=1831565813;return e=Math.imul(e^e>>>15,e|1),e^=e+Math.imul(e^e>>>7,e|61),((e^e>>>14)>>>0)/4294967296}function Id(r){return r*Ds}function Ld(r){return r*ns}function Pd(r){return(r&r-1)===0&&r!==0}function Dd(r){return Math.pow(2,Math.ceil(Math.log(r)/Math.LN2))}function Nd(r){return Math.pow(2,Math.floor(Math.log(r)/Math.LN2))}function Ud(r,e,t,i,n){const s=Math.cos,a=Math.sin,o=s(t/2),l=a(t/2),c=s((e+i)/2),h=a((e+i)/2),d=s((e-i)/2),u=a((e-i)/2),f=s((i-e)/2),g=a((i-e)/2);switch(n){case"XYX":r.set(o*h,l*d,l*u,o*c);break;case"YZY":r.set(l*u,o*h,l*d,o*c);break;case"ZXZ":r.set(l*d,l*u,o*h,o*c);break;case"XZX":r.set(o*h,l*g,l*f,o*c);break;case"YXY":r.set(l*f,o*h,l*g,o*c);break;case"ZYZ":r.set(l*g,l*f,o*h,o*c);break;default:console.warn("THREE.MathUtils: .setQuaternionFromProperEuler() encountered an unknown order: "+n)}}function fi(r,e){switch(e.constructor){case Float32Array:return r;case Uint32Array:return r/4294967295;case Uint16Array:return r/65535;case Uint8Array:return r/255;case Int32Array:return Math.max(r/2147483647,-1);case Int16Array:return Math.max(r/32767,-1);case Int8Array:return Math.max(r/127,-1);default:throw new Error("Invalid component type.")}}function ot(r,e){switch(e.constructor){case Float32Array:return r;case Uint32Array:return Math.round(r*4294967295);case Uint16Array:return Math.round(r*65535);case Uint8Array:return Math.round(r*255);case Int32Array:return Math.round(r*2147483647);case Int16Array:return Math.round(r*32767);case Int8Array:return Math.round(r*127);default:throw new Error("Invalid component type.")}}const zh={DEG2RAD:Ds,RAD2DEG:ns,generateUUID:ai,clamp:Tt,euclideanModulo:rl,mapLinear:yd,inverseLerp:Md,lerp:Ns,damp:wd,pingpong:Sd,smoothstep:bd,smootherstep:Td,randInt:Ad,randFloat:Ed,randFloatSpread:Cd,seededRandom:Rd,degToRad:Id,radToDeg:Ld,isPowerOfTwo:Pd,ceilPowerOfTwo:Dd,floorPowerOfTwo:Nd,setQuaternionFromProperEuler:Ud,normalize:ot,denormalize:fi};class Q{constructor(e=0,t=0){Q.prototype.isVector2=!0,this.x=e,this.y=t}get width(){return this.x}set width(e){this.x=e}get height(){return this.y}set height(e){this.y=e}set(e,t){return this.x=e,this.y=t,this}setScalar(e){return this.x=e,this.y=e,this}setX(e){return this.x=e,this}setY(e){return this.y=e,this}setComponent(e,t){switch(e){case 0:this.x=t;break;case 1:this.y=t;break;default:throw new Error("index is out of range: "+e)}return this}getComponent(e){switch(e){case 0:return this.x;case 1:return this.y;default:throw new Error("index is out of range: "+e)}}clone(){return new this.constructor(this.x,this.y)}copy(e){return this.x=e.x,this.y=e.y,this}add(e){return this.x+=e.x,this.y+=e.y,this}addScalar(e){return this.x+=e,this.y+=e,this}addVectors(e,t){return this.x=e.x+t.x,this.y=e.y+t.y,this}addScaledVector(e,t){return this.x+=e.x*t,this.y+=e.y*t,this}sub(e){return this.x-=e.x,this.y-=e.y,this}subScalar(e){return this.x-=e,this.y-=e,this}subVectors(e,t){return this.x=e.x-t.x,this.y=e.y-t.y,this}multiply(e){return this.x*=e.x,this.y*=e.y,this}multiplyScalar(e){return this.x*=e,this.y*=e,this}divide(e){return this.x/=e.x,this.y/=e.y,this}divideScalar(e){return this.multiplyScalar(1/e)}applyMatrix3(e){const t=this.x,i=this.y,n=e.elements;return this.x=n[0]*t+n[3]*i+n[6],this.y=n[1]*t+n[4]*i+n[7],this}min(e){return this.x=Math.min(this.x,e.x),this.y=Math.min(this.y,e.y),this}max(e){return this.x=Math.max(this.x,e.x),this.y=Math.max(this.y,e.y),this}clamp(e,t){return this.x=Math.max(e.x,Math.min(t.x,this.x)),this.y=Math.max(e.y,Math.min(t.y,this.y)),this}clampScalar(e,t){return this.x=Math.max(e,Math.min(t,this.x)),this.y=Math.max(e,Math.min(t,this.y)),this}clampLength(e,t){const i=this.length();return this.divideScalar(i||1).multiplyScalar(Math.max(e,Math.min(t,i)))}floor(){return this.x=Math.floor(this.x),this.y=Math.floor(this.y),this}ceil(){return this.x=Math.ceil(this.x),this.y=Math.ceil(this.y),this}round(){return this.x=Math.round(this.x),this.y=Math.round(this.y),this}roundToZero(){return this.x=Math.trunc(this.x),this.y=Math.trunc(this.y),this}negate(){return this.x=-this.x,this.y=-this.y,this}dot(e){return this.x*e.x+this.y*e.y}cross(e){return this.x*e.y-this.y*e.x}lengthSq(){return this.x*this.x+this.y*this.y}length(){return Math.sqrt(this.x*this.x+this.y*this.y)}manhattanLength(){return Math.abs(this.x)+Math.abs(this.y)}normalize(){return this.divideScalar(this.length()||1)}angle(){return Math.atan2(-this.y,-this.x)+Math.PI}angleTo(e){const t=Math.sqrt(this.lengthSq()*e.lengthSq());if(t===0)return Math.PI/2;const i=this.dot(e)/t;return Math.acos(Tt(i,-1,1))}distanceTo(e){return Math.sqrt(this.distanceToSquared(e))}distanceToSquared(e){const t=this.x-e.x,i=this.y-e.y;return t*t+i*i}manhattanDistanceTo(e){return Math.abs(this.x-e.x)+Math.abs(this.y-e.y)}setLength(e){return this.normalize().multiplyScalar(e)}lerp(e,t){return this.x+=(e.x-this.x)*t,this.y+=(e.y-this.y)*t,this}lerpVectors(e,t,i){return this.x=e.x+(t.x-e.x)*i,this.y=e.y+(t.y-e.y)*i,this}equals(e){return e.x===this.x&&e.y===this.y}fromArray(e,t=0){return this.x=e[t],this.y=e[t+1],this}toArray(e=[],t=0){return e[t]=this.x,e[t+1]=this.y,e}fromBufferAttribute(e,t){return this.x=e.getX(t),this.y=e.getY(t),this}rotateAround(e,t){const i=Math.cos(t),n=Math.sin(t),s=this.x-e.x,a=this.y-e.y;return this.x=s*i-a*n+e.x,this.y=s*n+a*i+e.y,this}random(){return this.x=Math.random(),this.y=Math.random(),this}*[Symbol.iterator](){yield this.x,yield this.y}}class We{constructor(e,t,i,n,s,a,o,l,c){We.prototype.isMatrix3=!0,this.elements=[1,0,0,0,1,0,0,0,1],e!==void 0&&this.set(e,t,i,n,s,a,o,l,c)}set(e,t,i,n,s,a,o,l,c){const h=this.elements;return h[0]=e,h[1]=n,h[2]=o,h[3]=t,h[4]=s,h[5]=l,h[6]=i,h[7]=a,h[8]=c,this}identity(){return this.set(1,0,0,0,1,0,0,0,1),this}copy(e){const t=this.elements,i=e.elements;return t[0]=i[0],t[1]=i[1],t[2]=i[2],t[3]=i[3],t[4]=i[4],t[5]=i[5],t[6]=i[6],t[7]=i[7],t[8]=i[8],this}extractBasis(e,t,i){return e.setFromMatrix3Column(this,0),t.setFromMatrix3Column(this,1),i.setFromMatrix3Column(this,2),this}setFromMatrix4(e){const t=e.elements;return this.set(t[0],t[4],t[8],t[1],t[5],t[9],t[2],t[6],t[10]),this}multiply(e){return this.multiplyMatrices(this,e)}premultiply(e){return this.multiplyMatrices(e,this)}multiplyMatrices(e,t){const i=e.elements,n=t.elements,s=this.elements,a=i[0],o=i[3],l=i[6],c=i[1],h=i[4],d=i[7],u=i[2],f=i[5],g=i[8],v=n[0],m=n[3],p=n[6],w=n[1],M=n[4],x=n[7],R=n[2],E=n[5],C=n[8];return s[0]=a*v+o*w+l*R,s[3]=a*m+o*M+l*E,s[6]=a*p+o*x+l*C,s[1]=c*v+h*w+d*R,s[4]=c*m+h*M+d*E,s[7]=c*p+h*x+d*C,s[2]=u*v+f*w+g*R,s[5]=u*m+f*M+g*E,s[8]=u*p+f*x+g*C,this}multiplyScalar(e){const t=this.elements;return t[0]*=e,t[3]*=e,t[6]*=e,t[1]*=e,t[4]*=e,t[7]*=e,t[2]*=e,t[5]*=e,t[8]*=e,this}determinant(){const e=this.elements,t=e[0],i=e[1],n=e[2],s=e[3],a=e[4],o=e[5],l=e[6],c=e[7],h=e[8];return t*a*h-t*o*c-i*s*h+i*o*l+n*s*c-n*a*l}invert(){const e=this.elements,t=e[0],i=e[1],n=e[2],s=e[3],a=e[4],o=e[5],l=e[6],c=e[7],h=e[8],d=h*a-o*c,u=o*l-h*s,f=c*s-a*l,g=t*d+i*u+n*f;if(g===0)return this.set(0,0,0,0,0,0,0,0,0);const v=1/g;return e[0]=d*v,e[1]=(n*c-h*i)*v,e[2]=(o*i-n*a)*v,e[3]=u*v,e[4]=(h*t-n*l)*v,e[5]=(n*s-o*t)*v,e[6]=f*v,e[7]=(i*l-c*t)*v,e[8]=(a*t-i*s)*v,this}transpose(){let e;const t=this.elements;return e=t[1],t[1]=t[3],t[3]=e,e=t[2],t[2]=t[6],t[6]=e,e=t[5],t[5]=t[7],t[7]=e,this}getNormalMatrix(e){return this.setFromMatrix4(e).invert().transpose()}transposeIntoArray(e){const t=this.elements;return e[0]=t[0],e[1]=t[3],e[2]=t[6],e[3]=t[1],e[4]=t[4],e[5]=t[7],e[6]=t[2],e[7]=t[5],e[8]=t[8],this}setUvTransform(e,t,i,n,s,a,o){const l=Math.cos(s),c=Math.sin(s);return this.set(i*l,i*c,-i*(l*a+c*o)+a+e,-n*c,n*l,-n*(-c*a+l*o)+o+t,0,0,1),this}scale(e,t){return this.premultiply(ca.makeScale(e,t)),this}rotate(e){return this.premultiply(ca.makeRotation(-e)),this}translate(e,t){return this.premultiply(ca.makeTranslation(e,t)),this}makeTranslation(e,t){return e.isVector2?this.set(1,0,e.x,0,1,e.y,0,0,1):this.set(1,0,e,0,1,t,0,0,1),this}makeRotation(e){const t=Math.cos(e),i=Math.sin(e);return this.set(t,-i,0,i,t,0,0,0,1),this}makeScale(e,t){return this.set(e,0,0,0,t,0,0,0,1),this}equals(e){const t=this.elements,i=e.elements;for(let n=0;n<9;n++)if(t[n]!==i[n])return!1;return!0}fromArray(e,t=0){for(let i=0;i<9;i++)this.elements[i]=e[i+t];return this}toArray(e=[],t=0){const i=this.elements;return e[t]=i[0],e[t+1]=i[1],e[t+2]=i[2],e[t+3]=i[3],e[t+4]=i[4],e[t+5]=i[5],e[t+6]=i[6],e[t+7]=i[7],e[t+8]=i[8],e}clone(){return new this.constructor().fromArray(this.elements)}}const ca=new We;function Gh(r){for(let e=r.length-1;e>=0;--e)if(r[e]>=65535)return!0;return!1}function Ws(r){return document.createElementNS("http://www.w3.org/1999/xhtml",r)}function Fd(){const r=Ws("canvas");return r.style.display="block",r}const Ol={};function Is(r){r in Ol||(Ol[r]=!0,console.warn(r))}function Bd(r,e,t){return new Promise(function(i,n){function s(){switch(r.clientWaitSync(e,r.SYNC_FLUSH_COMMANDS_BIT,0)){case r.WAIT_FAILED:n();break;case r.TIMEOUT_EXPIRED:setTimeout(s,t);break;default:i()}}setTimeout(s,t)})}function Od(r){const e=r.elements;e[2]=.5*e[2]+.5*e[3],e[6]=.5*e[6]+.5*e[7],e[10]=.5*e[10]+.5*e[11],e[14]=.5*e[14]+.5*e[15]}function kd(r){const e=r.elements;e[11]===-1?(e[10]=-e[10]-1,e[14]=-e[14]):(e[10]=-e[10],e[14]=-e[14]+1)}const je={enabled:!0,workingColorSpace:Gt,spaces:{},convert:function(r,e,t){return this.enabled===!1||e===t||!e||!t||(this.spaces[e].transfer===at&&(r.r=Oi(r.r),r.g=Oi(r.g),r.b=Oi(r.b)),this.spaces[e].primaries!==this.spaces[t].primaries&&(r.applyMatrix3(this.spaces[e].toXYZ),r.applyMatrix3(this.spaces[t].fromXYZ)),this.spaces[t].transfer===at&&(r.r=jn(r.r),r.g=jn(r.g),r.b=jn(r.b))),r},fromWorkingColorSpace:function(r,e){return this.convert(r,this.workingColorSpace,e)},toWorkingColorSpace:function(r,e){return this.convert(r,e,this.workingColorSpace)},getPrimaries:function(r){return this.spaces[r].primaries},getTransfer:function(r){return r===Ji?Qr:this.spaces[r].transfer},getLuminanceCoefficients:function(r,e=this.workingColorSpace){return r.fromArray(this.spaces[e].luminanceCoefficients)},define:function(r){Object.assign(this.spaces,r)},_getMatrix:function(r,e,t){return r.copy(this.spaces[e].toXYZ).multiply(this.spaces[t].fromXYZ)},_getDrawingBufferColorSpace:function(r){return this.spaces[r].outputColorSpaceConfig.drawingBufferColorSpace},_getUnpackColorSpace:function(r=this.workingColorSpace){return this.spaces[r].workingColorSpaceConfig.unpackColorSpace}};function Oi(r){return r<.04045?r*.0773993808:Math.pow(r*.9478672986+.0521327014,2.4)}function jn(r){return r<.0031308?r*12.92:1.055*Math.pow(r,.41666)-.055}const kl=[.64,.33,.3,.6,.15,.06],zl=[.2126,.7152,.0722],Gl=[.3127,.329],Hl=new We().set(.4123908,.3575843,.1804808,.212639,.7151687,.0721923,.0193308,.1191948,.9505322),Wl=new We().set(3.2409699,-1.5373832,-.4986108,-.9692436,1.8759675,.0415551,.0556301,-.203977,1.0569715);je.define({[Gt]:{primaries:kl,whitePoint:Gl,transfer:Qr,toXYZ:Hl,fromXYZ:Wl,luminanceCoefficients:zl,workingColorSpaceConfig:{unpackColorSpace:yt},outputColorSpaceConfig:{drawingBufferColorSpace:yt}},[yt]:{primaries:kl,whitePoint:Gl,transfer:at,toXYZ:Hl,fromXYZ:Wl,luminanceCoefficients:zl,outputColorSpaceConfig:{drawingBufferColorSpace:yt}}});let Tn;class zd{static getDataURL(e){if(/^data:/i.test(e.src)||typeof HTMLCanvasElement>"u")return e.src;let t;if(e instanceof HTMLCanvasElement)t=e;else{Tn===void 0&&(Tn=Ws("canvas")),Tn.width=e.width,Tn.height=e.height;const i=Tn.getContext("2d");e instanceof ImageData?i.putImageData(e,0,0):i.drawImage(e,0,0,e.width,e.height),t=Tn}return t.width>2048||t.height>2048?(console.warn("THREE.ImageUtils.getDataURL: Image converted to jpg for performance reasons",e),t.toDataURL("image/jpeg",.6)):t.toDataURL("image/png")}static sRGBToLinear(e){if(typeof HTMLImageElement<"u"&&e instanceof HTMLImageElement||typeof HTMLCanvasElement<"u"&&e instanceof HTMLCanvasElement||typeof ImageBitmap<"u"&&e instanceof ImageBitmap){const t=Ws("canvas");t.width=e.width,t.height=e.height;const i=t.getContext("2d");i.drawImage(e,0,0,e.width,e.height);const n=i.getImageData(0,0,e.width,e.height),s=n.data;for(let a=0;a<s.length;a++)s[a]=Oi(s[a]/255)*255;return i.putImageData(n,0,0),t}else if(e.data){const t=e.data.slice(0);for(let i=0;i<t.length;i++)t instanceof Uint8Array||t instanceof Uint8ClampedArray?t[i]=Math.floor(Oi(t[i]/255)*255):t[i]=Oi(t[i]);return{data:t,width:e.width,height:e.height}}else return console.warn("THREE.ImageUtils.sRGBToLinear(): Unsupported image type. No color space conversion applied."),e}}let Gd=0;class Hh{constructor(e=null){this.isSource=!0,Object.defineProperty(this,"id",{value:Gd++}),this.uuid=ai(),this.data=e,this.dataReady=!0,this.version=0}set needsUpdate(e){e===!0&&this.version++}toJSON(e){const t=e===void 0||typeof e=="string";if(!t&&e.images[this.uuid]!==void 0)return e.images[this.uuid];const i={uuid:this.uuid,url:""},n=this.data;if(n!==null){let s;if(Array.isArray(n)){s=[];for(let a=0,o=n.length;a<o;a++)n[a].isDataTexture?s.push(ha(n[a].image)):s.push(ha(n[a]))}else s=ha(n);i.url=s}return t||(e.images[this.uuid]=i),i}}function ha(r){return typeof HTMLImageElement<"u"&&r instanceof HTMLImageElement||typeof HTMLCanvasElement<"u"&&r instanceof HTMLCanvasElement||typeof ImageBitmap<"u"&&r instanceof ImageBitmap?zd.getDataURL(r):r.data?{data:Array.from(r.data),width:r.width,height:r.height,type:r.data.constructor.name}:(console.warn("THREE.Texture: Unable to serialize Texture."),{})}let Hd=0;class wt extends yn{constructor(e=wt.DEFAULT_IMAGE,t=wt.DEFAULT_MAPPING,i=Vt,n=Vt,s=Yt,a=Ui,o=si,l=zi,c=wt.DEFAULT_ANISOTROPY,h=Ji){super(),this.isTexture=!0,Object.defineProperty(this,"id",{value:Hd++}),this.uuid=ai(),this.name="",this.source=new Hh(e),this.mipmaps=[],this.mapping=t,this.channel=0,this.wrapS=i,this.wrapT=n,this.magFilter=s,this.minFilter=a,this.anisotropy=c,this.format=o,this.internalFormat=null,this.type=l,this.offset=new Q(0,0),this.repeat=new Q(1,1),this.center=new Q(0,0),this.rotation=0,this.matrixAutoUpdate=!0,this.matrix=new We,this.generateMipmaps=!0,this.premultiplyAlpha=!1,this.flipY=!0,this.unpackAlignment=4,this.colorSpace=h,this.userData={},this.version=0,this.onUpdate=null,this.isRenderTargetTexture=!1,this.pmremVersion=0}get image(){return this.source.data}set image(e=null){this.source.data=e}updateMatrix(){this.matrix.setUvTransform(this.offset.x,this.offset.y,this.repeat.x,this.repeat.y,this.rotation,this.center.x,this.center.y)}clone(){return new this.constructor().copy(this)}copy(e){return this.name=e.name,this.source=e.source,this.mipmaps=e.mipmaps.slice(0),this.mapping=e.mapping,this.channel=e.channel,this.wrapS=e.wrapS,this.wrapT=e.wrapT,this.magFilter=e.magFilter,this.minFilter=e.minFilter,this.anisotropy=e.anisotropy,this.format=e.format,this.internalFormat=e.internalFormat,this.type=e.type,this.offset.copy(e.offset),this.repeat.copy(e.repeat),this.center.copy(e.center),this.rotation=e.rotation,this.matrixAutoUpdate=e.matrixAutoUpdate,this.matrix.copy(e.matrix),this.generateMipmaps=e.generateMipmaps,this.premultiplyAlpha=e.premultiplyAlpha,this.flipY=e.flipY,this.unpackAlignment=e.unpackAlignment,this.colorSpace=e.colorSpace,this.userData=JSON.parse(JSON.stringify(e.userData)),this.needsUpdate=!0,this}toJSON(e){const t=e===void 0||typeof e=="string";if(!t&&e.textures[this.uuid]!==void 0)return e.textures[this.uuid];const i={metadata:{version:4.6,type:"Texture",generator:"Texture.toJSON"},uuid:this.uuid,name:this.name,image:this.source.toJSON(e).uuid,mapping:this.mapping,channel:this.channel,repeat:[this.repeat.x,this.repeat.y],offset:[this.offset.x,this.offset.y],center:[this.center.x,this.center.y],rotation:this.rotation,wrap:[this.wrapS,this.wrapT],format:this.format,internalFormat:this.internalFormat,type:this.type,colorSpace:this.colorSpace,minFilter:this.minFilter,magFilter:this.magFilter,anisotropy:this.anisotropy,flipY:this.flipY,generateMipmaps:this.generateMipmaps,premultiplyAlpha:this.premultiplyAlpha,unpackAlignment:this.unpackAlignment};return Object.keys(this.userData).length>0&&(i.userData=this.userData),t||(e.textures[this.uuid]=i),i}dispose(){this.dispatchEvent({type:"dispose"})}transformUv(e){if(this.mapping!==Th)return e;if(e.applyMatrix3(this.matrix),e.x<0||e.x>1)switch(this.wrapS){case tn:e.x=e.x-Math.floor(e.x);break;case Vt:e.x=e.x<0?0:1;break;case Vr:Math.abs(Math.floor(e.x)%2)===1?e.x=Math.ceil(e.x)-e.x:e.x=e.x-Math.floor(e.x);break}if(e.y<0||e.y>1)switch(this.wrapT){case tn:e.y=e.y-Math.floor(e.y);break;case Vt:e.y=e.y<0?0:1;break;case Vr:Math.abs(Math.floor(e.y)%2)===1?e.y=Math.ceil(e.y)-e.y:e.y=e.y-Math.floor(e.y);break}return this.flipY&&(e.y=1-e.y),e}set needsUpdate(e){e===!0&&(this.version++,this.source.needsUpdate=!0)}set needsPMREMUpdate(e){e===!0&&this.pmremVersion++}}wt.DEFAULT_IMAGE=null;wt.DEFAULT_MAPPING=Th;wt.DEFAULT_ANISOTROPY=1;class tt{constructor(e=0,t=0,i=0,n=1){tt.prototype.isVector4=!0,this.x=e,this.y=t,this.z=i,this.w=n}get width(){return this.z}set width(e){this.z=e}get height(){return this.w}set height(e){this.w=e}set(e,t,i,n){return this.x=e,this.y=t,this.z=i,this.w=n,this}setScalar(e){return this.x=e,this.y=e,this.z=e,this.w=e,this}setX(e){return this.x=e,this}setY(e){return this.y=e,this}setZ(e){return this.z=e,this}setW(e){return this.w=e,this}setComponent(e,t){switch(e){case 0:this.x=t;break;case 1:this.y=t;break;case 2:this.z=t;break;case 3:this.w=t;break;default:throw new Error("index is out of range: "+e)}return this}getComponent(e){switch(e){case 0:return this.x;case 1:return this.y;case 2:return this.z;case 3:return this.w;default:throw new Error("index is out of range: "+e)}}clone(){return new this.constructor(this.x,this.y,this.z,this.w)}copy(e){return this.x=e.x,this.y=e.y,this.z=e.z,this.w=e.w!==void 0?e.w:1,this}add(e){return this.x+=e.x,this.y+=e.y,this.z+=e.z,this.w+=e.w,this}addScalar(e){return this.x+=e,this.y+=e,this.z+=e,this.w+=e,this}addVectors(e,t){return this.x=e.x+t.x,this.y=e.y+t.y,this.z=e.z+t.z,this.w=e.w+t.w,this}addScaledVector(e,t){return this.x+=e.x*t,this.y+=e.y*t,this.z+=e.z*t,this.w+=e.w*t,this}sub(e){return this.x-=e.x,this.y-=e.y,this.z-=e.z,this.w-=e.w,this}subScalar(e){return this.x-=e,this.y-=e,this.z-=e,this.w-=e,this}subVectors(e,t){return this.x=e.x-t.x,this.y=e.y-t.y,this.z=e.z-t.z,this.w=e.w-t.w,this}multiply(e){return this.x*=e.x,this.y*=e.y,this.z*=e.z,this.w*=e.w,this}multiplyScalar(e){return this.x*=e,this.y*=e,this.z*=e,this.w*=e,this}applyMatrix4(e){const t=this.x,i=this.y,n=this.z,s=this.w,a=e.elements;return this.x=a[0]*t+a[4]*i+a[8]*n+a[12]*s,this.y=a[1]*t+a[5]*i+a[9]*n+a[13]*s,this.z=a[2]*t+a[6]*i+a[10]*n+a[14]*s,this.w=a[3]*t+a[7]*i+a[11]*n+a[15]*s,this}divide(e){return this.x/=e.x,this.y/=e.y,this.z/=e.z,this.w/=e.w,this}divideScalar(e){return this.multiplyScalar(1/e)}setAxisAngleFromQuaternion(e){this.w=2*Math.acos(e.w);const t=Math.sqrt(1-e.w*e.w);return t<1e-4?(this.x=1,this.y=0,this.z=0):(this.x=e.x/t,this.y=e.y/t,this.z=e.z/t),this}setAxisAngleFromRotationMatrix(e){let t,i,n,s;const l=e.elements,c=l[0],h=l[4],d=l[8],u=l[1],f=l[5],g=l[9],v=l[2],m=l[6],p=l[10];if(Math.abs(h-u)<.01&&Math.abs(d-v)<.01&&Math.abs(g-m)<.01){if(Math.abs(h+u)<.1&&Math.abs(d+v)<.1&&Math.abs(g+m)<.1&&Math.abs(c+f+p-3)<.1)return this.set(1,0,0,0),this;t=Math.PI;const M=(c+1)/2,x=(f+1)/2,R=(p+1)/2,E=(h+u)/4,C=(d+v)/4,L=(g+m)/4;return M>x&&M>R?M<.01?(i=0,n=.707106781,s=.707106781):(i=Math.sqrt(M),n=E/i,s=C/i):x>R?x<.01?(i=.707106781,n=0,s=.707106781):(n=Math.sqrt(x),i=E/n,s=L/n):R<.01?(i=.707106781,n=.707106781,s=0):(s=Math.sqrt(R),i=C/s,n=L/s),this.set(i,n,s,t),this}let w=Math.sqrt((m-g)*(m-g)+(d-v)*(d-v)+(u-h)*(u-h));return Math.abs(w)<.001&&(w=1),this.x=(m-g)/w,this.y=(d-v)/w,this.z=(u-h)/w,this.w=Math.acos((c+f+p-1)/2),this}setFromMatrixPosition(e){const t=e.elements;return this.x=t[12],this.y=t[13],this.z=t[14],this.w=t[15],this}min(e){return this.x=Math.min(this.x,e.x),this.y=Math.min(this.y,e.y),this.z=Math.min(this.z,e.z),this.w=Math.min(this.w,e.w),this}max(e){return this.x=Math.max(this.x,e.x),this.y=Math.max(this.y,e.y),this.z=Math.max(this.z,e.z),this.w=Math.max(this.w,e.w),this}clamp(e,t){return this.x=Math.max(e.x,Math.min(t.x,this.x)),this.y=Math.max(e.y,Math.min(t.y,this.y)),this.z=Math.max(e.z,Math.min(t.z,this.z)),this.w=Math.max(e.w,Math.min(t.w,this.w)),this}clampScalar(e,t){return this.x=Math.max(e,Math.min(t,this.x)),this.y=Math.max(e,Math.min(t,this.y)),this.z=Math.max(e,Math.min(t,this.z)),this.w=Math.max(e,Math.min(t,this.w)),this}clampLength(e,t){const i=this.length();return this.divideScalar(i||1).multiplyScalar(Math.max(e,Math.min(t,i)))}floor(){return this.x=Math.floor(this.x),this.y=Math.floor(this.y),this.z=Math.floor(this.z),this.w=Math.floor(this.w),this}ceil(){return this.x=Math.ceil(this.x),this.y=Math.ceil(this.y),this.z=Math.ceil(this.z),this.w=Math.ceil(this.w),this}round(){return this.x=Math.round(this.x),this.y=Math.round(this.y),this.z=Math.round(this.z),this.w=Math.round(this.w),this}roundToZero(){return this.x=Math.trunc(this.x),this.y=Math.trunc(this.y),this.z=Math.trunc(this.z),this.w=Math.trunc(this.w),this}negate(){return this.x=-this.x,this.y=-this.y,this.z=-this.z,this.w=-this.w,this}dot(e){return this.x*e.x+this.y*e.y+this.z*e.z+this.w*e.w}lengthSq(){return this.x*this.x+this.y*this.y+this.z*this.z+this.w*this.w}length(){return Math.sqrt(this.x*this.x+this.y*this.y+this.z*this.z+this.w*this.w)}manhattanLength(){return Math.abs(this.x)+Math.abs(this.y)+Math.abs(this.z)+Math.abs(this.w)}normalize(){return this.divideScalar(this.length()||1)}setLength(e){return this.normalize().multiplyScalar(e)}lerp(e,t){return this.x+=(e.x-this.x)*t,this.y+=(e.y-this.y)*t,this.z+=(e.z-this.z)*t,this.w+=(e.w-this.w)*t,this}lerpVectors(e,t,i){return this.x=e.x+(t.x-e.x)*i,this.y=e.y+(t.y-e.y)*i,this.z=e.z+(t.z-e.z)*i,this.w=e.w+(t.w-e.w)*i,this}equals(e){return e.x===this.x&&e.y===this.y&&e.z===this.z&&e.w===this.w}fromArray(e,t=0){return this.x=e[t],this.y=e[t+1],this.z=e[t+2],this.w=e[t+3],this}toArray(e=[],t=0){return e[t]=this.x,e[t+1]=this.y,e[t+2]=this.z,e[t+3]=this.w,e}fromBufferAttribute(e,t){return this.x=e.getX(t),this.y=e.getY(t),this.z=e.getZ(t),this.w=e.getW(t),this}random(){return this.x=Math.random(),this.y=Math.random(),this.z=Math.random(),this.w=Math.random(),this}*[Symbol.iterator](){yield this.x,yield this.y,yield this.z,yield this.w}}class Wd extends yn{constructor(e=1,t=1,i={}){super(),this.isRenderTarget=!0,this.width=e,this.height=t,this.depth=1,this.scissor=new tt(0,0,e,t),this.scissorTest=!1,this.viewport=new tt(0,0,e,t);const n={width:e,height:t,depth:1};i=Object.assign({generateMipmaps:!1,internalFormat:null,minFilter:Yt,depthBuffer:!0,stencilBuffer:!1,resolveDepthBuffer:!0,resolveStencilBuffer:!0,depthTexture:null,samples:0,count:1},i);const s=new wt(n,i.mapping,i.wrapS,i.wrapT,i.magFilter,i.minFilter,i.format,i.type,i.anisotropy,i.colorSpace);s.flipY=!1,s.generateMipmaps=i.generateMipmaps,s.internalFormat=i.internalFormat,this.textures=[];const a=i.count;for(let o=0;o<a;o++)this.textures[o]=s.clone(),this.textures[o].isRenderTargetTexture=!0;this.depthBuffer=i.depthBuffer,this.stencilBuffer=i.stencilBuffer,this.resolveDepthBuffer=i.resolveDepthBuffer,this.resolveStencilBuffer=i.resolveStencilBuffer,this.depthTexture=i.depthTexture,this.samples=i.samples}get texture(){return this.textures[0]}set texture(e){this.textures[0]=e}setSize(e,t,i=1){if(this.width!==e||this.height!==t||this.depth!==i){this.width=e,this.height=t,this.depth=i;for(let n=0,s=this.textures.length;n<s;n++)this.textures[n].image.width=e,this.textures[n].image.height=t,this.textures[n].image.depth=i;this.dispose()}this.viewport.set(0,0,e,t),this.scissor.set(0,0,e,t)}clone(){return new this.constructor().copy(this)}copy(e){this.width=e.width,this.height=e.height,this.depth=e.depth,this.scissor.copy(e.scissor),this.scissorTest=e.scissorTest,this.viewport.copy(e.viewport),this.textures.length=0;for(let i=0,n=e.textures.length;i<n;i++)this.textures[i]=e.textures[i].clone(),this.textures[i].isRenderTargetTexture=!0;const t=Object.assign({},e.texture.image);return this.texture.source=new Hh(t),this.depthBuffer=e.depthBuffer,this.stencilBuffer=e.stencilBuffer,this.resolveDepthBuffer=e.resolveDepthBuffer,this.resolveStencilBuffer=e.resolveStencilBuffer,e.depthTexture!==null&&(this.depthTexture=e.depthTexture.clone()),this.samples=e.samples,this}dispose(){this.dispatchEvent({type:"dispose"})}}class Zt extends Wd{constructor(e=1,t=1,i={}){super(e,t,i),this.isWebGLRenderTarget=!0}}class Wh extends wt{constructor(e=null,t=1,i=1,n=1){super(null),this.isDataArrayTexture=!0,this.image={data:e,width:t,height:i,depth:n},this.magFilter=Rt,this.minFilter=Rt,this.wrapR=Vt,this.generateMipmaps=!1,this.flipY=!1,this.unpackAlignment=1,this.layerUpdates=new Set}addLayerUpdate(e){this.layerUpdates.add(e)}clearLayerUpdates(){this.layerUpdates.clear()}}class Vd extends wt{constructor(e=null,t=1,i=1,n=1){super(null),this.isData3DTexture=!0,this.image={data:e,width:t,height:i,depth:n},this.magFilter=Rt,this.minFilter=Rt,this.wrapR=Vt,this.generateMipmaps=!1,this.flipY=!1,this.unpackAlignment=1}}class Qt{constructor(e=0,t=0,i=0,n=1){this.isQuaternion=!0,this._x=e,this._y=t,this._z=i,this._w=n}static slerpFlat(e,t,i,n,s,a,o){let l=i[n+0],c=i[n+1],h=i[n+2],d=i[n+3];const u=s[a+0],f=s[a+1],g=s[a+2],v=s[a+3];if(o===0){e[t+0]=l,e[t+1]=c,e[t+2]=h,e[t+3]=d;return}if(o===1){e[t+0]=u,e[t+1]=f,e[t+2]=g,e[t+3]=v;return}if(d!==v||l!==u||c!==f||h!==g){let m=1-o;const p=l*u+c*f+h*g+d*v,w=p>=0?1:-1,M=1-p*p;if(M>Number.EPSILON){const R=Math.sqrt(M),E=Math.atan2(R,p*w);m=Math.sin(m*E)/R,o=Math.sin(o*E)/R}const x=o*w;if(l=l*m+u*x,c=c*m+f*x,h=h*m+g*x,d=d*m+v*x,m===1-o){const R=1/Math.sqrt(l*l+c*c+h*h+d*d);l*=R,c*=R,h*=R,d*=R}}e[t]=l,e[t+1]=c,e[t+2]=h,e[t+3]=d}static multiplyQuaternionsFlat(e,t,i,n,s,a){const o=i[n],l=i[n+1],c=i[n+2],h=i[n+3],d=s[a],u=s[a+1],f=s[a+2],g=s[a+3];return e[t]=o*g+h*d+l*f-c*u,e[t+1]=l*g+h*u+c*d-o*f,e[t+2]=c*g+h*f+o*u-l*d,e[t+3]=h*g-o*d-l*u-c*f,e}get x(){return this._x}set x(e){this._x=e,this._onChangeCallback()}get y(){return this._y}set y(e){this._y=e,this._onChangeCallback()}get z(){return this._z}set z(e){this._z=e,this._onChangeCallback()}get w(){return this._w}set w(e){this._w=e,this._onChangeCallback()}set(e,t,i,n){return this._x=e,this._y=t,this._z=i,this._w=n,this._onChangeCallback(),this}clone(){return new this.constructor(this._x,this._y,this._z,this._w)}copy(e){return this._x=e.x,this._y=e.y,this._z=e.z,this._w=e.w,this._onChangeCallback(),this}setFromEuler(e,t=!0){const i=e._x,n=e._y,s=e._z,a=e._order,o=Math.cos,l=Math.sin,c=o(i/2),h=o(n/2),d=o(s/2),u=l(i/2),f=l(n/2),g=l(s/2);switch(a){case"XYZ":this._x=u*h*d+c*f*g,this._y=c*f*d-u*h*g,this._z=c*h*g+u*f*d,this._w=c*h*d-u*f*g;break;case"YXZ":this._x=u*h*d+c*f*g,this._y=c*f*d-u*h*g,this._z=c*h*g-u*f*d,this._w=c*h*d+u*f*g;break;case"ZXY":this._x=u*h*d-c*f*g,this._y=c*f*d+u*h*g,this._z=c*h*g+u*f*d,this._w=c*h*d-u*f*g;break;case"ZYX":this._x=u*h*d-c*f*g,this._y=c*f*d+u*h*g,this._z=c*h*g-u*f*d,this._w=c*h*d+u*f*g;break;case"YZX":this._x=u*h*d+c*f*g,this._y=c*f*d+u*h*g,this._z=c*h*g-u*f*d,this._w=c*h*d-u*f*g;break;case"XZY":this._x=u*h*d-c*f*g,this._y=c*f*d-u*h*g,this._z=c*h*g+u*f*d,this._w=c*h*d+u*f*g;break;default:console.warn("THREE.Quaternion: .setFromEuler() encountered an unknown order: "+a)}return t===!0&&this._onChangeCallback(),this}setFromAxisAngle(e,t){const i=t/2,n=Math.sin(i);return this._x=e.x*n,this._y=e.y*n,this._z=e.z*n,this._w=Math.cos(i),this._onChangeCallback(),this}setFromRotationMatrix(e){const t=e.elements,i=t[0],n=t[4],s=t[8],a=t[1],o=t[5],l=t[9],c=t[2],h=t[6],d=t[10],u=i+o+d;if(u>0){const f=.5/Math.sqrt(u+1);this._w=.25/f,this._x=(h-l)*f,this._y=(s-c)*f,this._z=(a-n)*f}else if(i>o&&i>d){const f=2*Math.sqrt(1+i-o-d);this._w=(h-l)/f,this._x=.25*f,this._y=(n+a)/f,this._z=(s+c)/f}else if(o>d){const f=2*Math.sqrt(1+o-i-d);this._w=(s-c)/f,this._x=(n+a)/f,this._y=.25*f,this._z=(l+h)/f}else{const f=2*Math.sqrt(1+d-i-o);this._w=(a-n)/f,this._x=(s+c)/f,this._y=(l+h)/f,this._z=.25*f}return this._onChangeCallback(),this}setFromUnitVectors(e,t){let i=e.dot(t)+1;return i<Number.EPSILON?(i=0,Math.abs(e.x)>Math.abs(e.z)?(this._x=-e.y,this._y=e.x,this._z=0,this._w=i):(this._x=0,this._y=-e.z,this._z=e.y,this._w=i)):(this._x=e.y*t.z-e.z*t.y,this._y=e.z*t.x-e.x*t.z,this._z=e.x*t.y-e.y*t.x,this._w=i),this.normalize()}angleTo(e){return 2*Math.acos(Math.abs(Tt(this.dot(e),-1,1)))}rotateTowards(e,t){const i=this.angleTo(e);if(i===0)return this;const n=Math.min(1,t/i);return this.slerp(e,n),this}identity(){return this.set(0,0,0,1)}invert(){return this.conjugate()}conjugate(){return this._x*=-1,this._y*=-1,this._z*=-1,this._onChangeCallback(),this}dot(e){return this._x*e._x+this._y*e._y+this._z*e._z+this._w*e._w}lengthSq(){return this._x*this._x+this._y*this._y+this._z*this._z+this._w*this._w}length(){return Math.sqrt(this._x*this._x+this._y*this._y+this._z*this._z+this._w*this._w)}normalize(){let e=this.length();return e===0?(this._x=0,this._y=0,this._z=0,this._w=1):(e=1/e,this._x=this._x*e,this._y=this._y*e,this._z=this._z*e,this._w=this._w*e),this._onChangeCallback(),this}multiply(e){return this.multiplyQuaternions(this,e)}premultiply(e){return this.multiplyQuaternions(e,this)}multiplyQuaternions(e,t){const i=e._x,n=e._y,s=e._z,a=e._w,o=t._x,l=t._y,c=t._z,h=t._w;return this._x=i*h+a*o+n*c-s*l,this._y=n*h+a*l+s*o-i*c,this._z=s*h+a*c+i*l-n*o,this._w=a*h-i*o-n*l-s*c,this._onChangeCallback(),this}slerp(e,t){if(t===0)return this;if(t===1)return this.copy(e);const i=this._x,n=this._y,s=this._z,a=this._w;let o=a*e._w+i*e._x+n*e._y+s*e._z;if(o<0?(this._w=-e._w,this._x=-e._x,this._y=-e._y,this._z=-e._z,o=-o):this.copy(e),o>=1)return this._w=a,this._x=i,this._y=n,this._z=s,this;const l=1-o*o;if(l<=Number.EPSILON){const f=1-t;return this._w=f*a+t*this._w,this._x=f*i+t*this._x,this._y=f*n+t*this._y,this._z=f*s+t*this._z,this.normalize(),this}const c=Math.sqrt(l),h=Math.atan2(c,o),d=Math.sin((1-t)*h)/c,u=Math.sin(t*h)/c;return this._w=a*d+this._w*u,this._x=i*d+this._x*u,this._y=n*d+this._y*u,this._z=s*d+this._z*u,this._onChangeCallback(),this}slerpQuaternions(e,t,i){return this.copy(e).slerp(t,i)}random(){const e=2*Math.PI*Math.random(),t=2*Math.PI*Math.random(),i=Math.random(),n=Math.sqrt(1-i),s=Math.sqrt(i);return this.set(n*Math.sin(e),n*Math.cos(e),s*Math.sin(t),s*Math.cos(t))}equals(e){return e._x===this._x&&e._y===this._y&&e._z===this._z&&e._w===this._w}fromArray(e,t=0){return this._x=e[t],this._y=e[t+1],this._z=e[t+2],this._w=e[t+3],this._onChangeCallback(),this}toArray(e=[],t=0){return e[t]=this._x,e[t+1]=this._y,e[t+2]=this._z,e[t+3]=this._w,e}fromBufferAttribute(e,t){return this._x=e.getX(t),this._y=e.getY(t),this._z=e.getZ(t),this._w=e.getW(t),this._onChangeCallback(),this}toJSON(){return this.toArray()}_onChange(e){return this._onChangeCallback=e,this}_onChangeCallback(){}*[Symbol.iterator](){yield this._x,yield this._y,yield this._z,yield this._w}}class y{constructor(e=0,t=0,i=0){y.prototype.isVector3=!0,this.x=e,this.y=t,this.z=i}set(e,t,i){return i===void 0&&(i=this.z),this.x=e,this.y=t,this.z=i,this}setScalar(e){return this.x=e,this.y=e,this.z=e,this}setX(e){return this.x=e,this}setY(e){return this.y=e,this}setZ(e){return this.z=e,this}setComponent(e,t){switch(e){case 0:this.x=t;break;case 1:this.y=t;break;case 2:this.z=t;break;default:throw new Error("index is out of range: "+e)}return this}getComponent(e){switch(e){case 0:return this.x;case 1:return this.y;case 2:return this.z;default:throw new Error("index is out of range: "+e)}}clone(){return new this.constructor(this.x,this.y,this.z)}copy(e){return this.x=e.x,this.y=e.y,this.z=e.z,this}add(e){return this.x+=e.x,this.y+=e.y,this.z+=e.z,this}addScalar(e){return this.x+=e,this.y+=e,this.z+=e,this}addVectors(e,t){return this.x=e.x+t.x,this.y=e.y+t.y,this.z=e.z+t.z,this}addScaledVector(e,t){return this.x+=e.x*t,this.y+=e.y*t,this.z+=e.z*t,this}sub(e){return this.x-=e.x,this.y-=e.y,this.z-=e.z,this}subScalar(e){return this.x-=e,this.y-=e,this.z-=e,this}subVectors(e,t){return this.x=e.x-t.x,this.y=e.y-t.y,this.z=e.z-t.z,this}multiply(e){return this.x*=e.x,this.y*=e.y,this.z*=e.z,this}multiplyScalar(e){return this.x*=e,this.y*=e,this.z*=e,this}multiplyVectors(e,t){return this.x=e.x*t.x,this.y=e.y*t.y,this.z=e.z*t.z,this}applyEuler(e){return this.applyQuaternion(Vl.setFromEuler(e))}applyAxisAngle(e,t){return this.applyQuaternion(Vl.setFromAxisAngle(e,t))}applyMatrix3(e){const t=this.x,i=this.y,n=this.z,s=e.elements;return this.x=s[0]*t+s[3]*i+s[6]*n,this.y=s[1]*t+s[4]*i+s[7]*n,this.z=s[2]*t+s[5]*i+s[8]*n,this}applyNormalMatrix(e){return this.applyMatrix3(e).normalize()}applyMatrix4(e){const t=this.x,i=this.y,n=this.z,s=e.elements,a=1/(s[3]*t+s[7]*i+s[11]*n+s[15]);return this.x=(s[0]*t+s[4]*i+s[8]*n+s[12])*a,this.y=(s[1]*t+s[5]*i+s[9]*n+s[13])*a,this.z=(s[2]*t+s[6]*i+s[10]*n+s[14])*a,this}applyQuaternion(e){const t=this.x,i=this.y,n=this.z,s=e.x,a=e.y,o=e.z,l=e.w,c=2*(a*n-o*i),h=2*(o*t-s*n),d=2*(s*i-a*t);return this.x=t+l*c+a*d-o*h,this.y=i+l*h+o*c-s*d,this.z=n+l*d+s*h-a*c,this}project(e){return this.applyMatrix4(e.matrixWorldInverse).applyMatrix4(e.projectionMatrix)}unproject(e){return this.applyMatrix4(e.projectionMatrixInverse).applyMatrix4(e.matrixWorld)}transformDirection(e){const t=this.x,i=this.y,n=this.z,s=e.elements;return this.x=s[0]*t+s[4]*i+s[8]*n,this.y=s[1]*t+s[5]*i+s[9]*n,this.z=s[2]*t+s[6]*i+s[10]*n,this.normalize()}divide(e){return this.x/=e.x,this.y/=e.y,this.z/=e.z,this}divideScalar(e){return this.multiplyScalar(1/e)}min(e){return this.x=Math.min(this.x,e.x),this.y=Math.min(this.y,e.y),this.z=Math.min(this.z,e.z),this}max(e){return this.x=Math.max(this.x,e.x),this.y=Math.max(this.y,e.y),this.z=Math.max(this.z,e.z),this}clamp(e,t){return this.x=Math.max(e.x,Math.min(t.x,this.x)),this.y=Math.max(e.y,Math.min(t.y,this.y)),this.z=Math.max(e.z,Math.min(t.z,this.z)),this}clampScalar(e,t){return this.x=Math.max(e,Math.min(t,this.x)),this.y=Math.max(e,Math.min(t,this.y)),this.z=Math.max(e,Math.min(t,this.z)),this}clampLength(e,t){const i=this.length();return this.divideScalar(i||1).multiplyScalar(Math.max(e,Math.min(t,i)))}floor(){return this.x=Math.floor(this.x),this.y=Math.floor(this.y),this.z=Math.floor(this.z),this}ceil(){return this.x=Math.ceil(this.x),this.y=Math.ceil(this.y),this.z=Math.ceil(this.z),this}round(){return this.x=Math.round(this.x),this.y=Math.round(this.y),this.z=Math.round(this.z),this}roundToZero(){return this.x=Math.trunc(this.x),this.y=Math.trunc(this.y),this.z=Math.trunc(this.z),this}negate(){return this.x=-this.x,this.y=-this.y,this.z=-this.z,this}dot(e){return this.x*e.x+this.y*e.y+this.z*e.z}lengthSq(){return this.x*this.x+this.y*this.y+this.z*this.z}length(){return Math.sqrt(this.x*this.x+this.y*this.y+this.z*this.z)}manhattanLength(){return Math.abs(this.x)+Math.abs(this.y)+Math.abs(this.z)}normalize(){return this.divideScalar(this.length()||1)}setLength(e){return this.normalize().multiplyScalar(e)}lerp(e,t){return this.x+=(e.x-this.x)*t,this.y+=(e.y-this.y)*t,this.z+=(e.z-this.z)*t,this}lerpVectors(e,t,i){return this.x=e.x+(t.x-e.x)*i,this.y=e.y+(t.y-e.y)*i,this.z=e.z+(t.z-e.z)*i,this}cross(e){return this.crossVectors(this,e)}crossVectors(e,t){const i=e.x,n=e.y,s=e.z,a=t.x,o=t.y,l=t.z;return this.x=n*l-s*o,this.y=s*a-i*l,this.z=i*o-n*a,this}projectOnVector(e){const t=e.lengthSq();if(t===0)return this.set(0,0,0);const i=e.dot(this)/t;return this.copy(e).multiplyScalar(i)}projectOnPlane(e){return ua.copy(this).projectOnVector(e),this.sub(ua)}reflect(e){return this.sub(ua.copy(e).multiplyScalar(2*this.dot(e)))}angleTo(e){const t=Math.sqrt(this.lengthSq()*e.lengthSq());if(t===0)return Math.PI/2;const i=this.dot(e)/t;return Math.acos(Tt(i,-1,1))}distanceTo(e){return Math.sqrt(this.distanceToSquared(e))}distanceToSquared(e){const t=this.x-e.x,i=this.y-e.y,n=this.z-e.z;return t*t+i*i+n*n}manhattanDistanceTo(e){return Math.abs(this.x-e.x)+Math.abs(this.y-e.y)+Math.abs(this.z-e.z)}setFromSpherical(e){return this.setFromSphericalCoords(e.radius,e.phi,e.theta)}setFromSphericalCoords(e,t,i){const n=Math.sin(t)*e;return this.x=n*Math.sin(i),this.y=Math.cos(t)*e,this.z=n*Math.cos(i),this}setFromCylindrical(e){return this.setFromCylindricalCoords(e.radius,e.theta,e.y)}setFromCylindricalCoords(e,t,i){return this.x=e*Math.sin(t),this.y=i,this.z=e*Math.cos(t),this}setFromMatrixPosition(e){const t=e.elements;return this.x=t[12],this.y=t[13],this.z=t[14],this}setFromMatrixScale(e){const t=this.setFromMatrixColumn(e,0).length(),i=this.setFromMatrixColumn(e,1).length(),n=this.setFromMatrixColumn(e,2).length();return this.x=t,this.y=i,this.z=n,this}setFromMatrixColumn(e,t){return this.fromArray(e.elements,t*4)}setFromMatrix3Column(e,t){return this.fromArray(e.elements,t*3)}setFromEuler(e){return this.x=e._x,this.y=e._y,this.z=e._z,this}setFromColor(e){return this.x=e.r,this.y=e.g,this.z=e.b,this}equals(e){return e.x===this.x&&e.y===this.y&&e.z===this.z}fromArray(e,t=0){return this.x=e[t],this.y=e[t+1],this.z=e[t+2],this}toArray(e=[],t=0){return e[t]=this.x,e[t+1]=this.y,e[t+2]=this.z,e}fromBufferAttribute(e,t){return this.x=e.getX(t),this.y=e.getY(t),this.z=e.getZ(t),this}random(){return this.x=Math.random(),this.y=Math.random(),this.z=Math.random(),this}randomDirection(){const e=Math.random()*Math.PI*2,t=Math.random()*2-1,i=Math.sqrt(1-t*t);return this.x=i*Math.cos(e),this.y=t,this.z=i*Math.sin(e),this}*[Symbol.iterator](){yield this.x,yield this.y,yield this.z}}const ua=new y,Vl=new Qt;class Gi{constructor(e=new y(1/0,1/0,1/0),t=new y(-1/0,-1/0,-1/0)){this.isBox3=!0,this.min=e,this.max=t}set(e,t){return this.min.copy(e),this.max.copy(t),this}setFromArray(e){this.makeEmpty();for(let t=0,i=e.length;t<i;t+=3)this.expandByPoint(hi.fromArray(e,t));return this}setFromBufferAttribute(e){this.makeEmpty();for(let t=0,i=e.count;t<i;t++)this.expandByPoint(hi.fromBufferAttribute(e,t));return this}setFromPoints(e){this.makeEmpty();for(let t=0,i=e.length;t<i;t++)this.expandByPoint(e[t]);return this}setFromCenterAndSize(e,t){const i=hi.copy(t).multiplyScalar(.5);return this.min.copy(e).sub(i),this.max.copy(e).add(i),this}setFromObject(e,t=!1){return this.makeEmpty(),this.expandByObject(e,t)}clone(){return new this.constructor().copy(this)}copy(e){return this.min.copy(e.min),this.max.copy(e.max),this}makeEmpty(){return this.min.x=this.min.y=this.min.z=1/0,this.max.x=this.max.y=this.max.z=-1/0,this}isEmpty(){return this.max.x<this.min.x||this.max.y<this.min.y||this.max.z<this.min.z}getCenter(e){return this.isEmpty()?e.set(0,0,0):e.addVectors(this.min,this.max).multiplyScalar(.5)}getSize(e){return this.isEmpty()?e.set(0,0,0):e.subVectors(this.max,this.min)}expandByPoint(e){return this.min.min(e),this.max.max(e),this}expandByVector(e){return this.min.sub(e),this.max.add(e),this}expandByScalar(e){return this.min.addScalar(-e),this.max.addScalar(e),this}expandByObject(e,t=!1){e.updateWorldMatrix(!1,!1);const i=e.geometry;if(i!==void 0){const s=i.getAttribute("position");if(t===!0&&s!==void 0&&e.isInstancedMesh!==!0)for(let a=0,o=s.count;a<o;a++)e.isMesh===!0?e.getVertexPosition(a,hi):hi.fromBufferAttribute(s,a),hi.applyMatrix4(e.matrixWorld),this.expandByPoint(hi);else e.boundingBox!==void 0?(e.boundingBox===null&&e.computeBoundingBox(),Qs.copy(e.boundingBox)):(i.boundingBox===null&&i.computeBoundingBox(),Qs.copy(i.boundingBox)),Qs.applyMatrix4(e.matrixWorld),this.union(Qs)}const n=e.children;for(let s=0,a=n.length;s<a;s++)this.expandByObject(n[s],t);return this}containsPoint(e){return e.x>=this.min.x&&e.x<=this.max.x&&e.y>=this.min.y&&e.y<=this.max.y&&e.z>=this.min.z&&e.z<=this.max.z}containsBox(e){return this.min.x<=e.min.x&&e.max.x<=this.max.x&&this.min.y<=e.min.y&&e.max.y<=this.max.y&&this.min.z<=e.min.z&&e.max.z<=this.max.z}getParameter(e,t){return t.set((e.x-this.min.x)/(this.max.x-this.min.x),(e.y-this.min.y)/(this.max.y-this.min.y),(e.z-this.min.z)/(this.max.z-this.min.z))}intersectsBox(e){return e.max.x>=this.min.x&&e.min.x<=this.max.x&&e.max.y>=this.min.y&&e.min.y<=this.max.y&&e.max.z>=this.min.z&&e.min.z<=this.max.z}intersectsSphere(e){return this.clampPoint(e.center,hi),hi.distanceToSquared(e.center)<=e.radius*e.radius}intersectsPlane(e){let t,i;return e.normal.x>0?(t=e.normal.x*this.min.x,i=e.normal.x*this.max.x):(t=e.normal.x*this.max.x,i=e.normal.x*this.min.x),e.normal.y>0?(t+=e.normal.y*this.min.y,i+=e.normal.y*this.max.y):(t+=e.normal.y*this.max.y,i+=e.normal.y*this.min.y),e.normal.z>0?(t+=e.normal.z*this.min.z,i+=e.normal.z*this.max.z):(t+=e.normal.z*this.max.z,i+=e.normal.z*this.min.z),t<=-e.constant&&i>=-e.constant}intersectsTriangle(e){if(this.isEmpty())return!1;this.getCenter(vs),$s.subVectors(this.max,vs),An.subVectors(e.a,vs),En.subVectors(e.b,vs),Cn.subVectors(e.c,vs),Vi.subVectors(En,An),Xi.subVectors(Cn,En),rn.subVectors(An,Cn);let t=[0,-Vi.z,Vi.y,0,-Xi.z,Xi.y,0,-rn.z,rn.y,Vi.z,0,-Vi.x,Xi.z,0,-Xi.x,rn.z,0,-rn.x,-Vi.y,Vi.x,0,-Xi.y,Xi.x,0,-rn.y,rn.x,0];return!da(t,An,En,Cn,$s)||(t=[1,0,0,0,1,0,0,0,1],!da(t,An,En,Cn,$s))?!1:(er.crossVectors(Vi,Xi),t=[er.x,er.y,er.z],da(t,An,En,Cn,$s))}clampPoint(e,t){return t.copy(e).clamp(this.min,this.max)}distanceToPoint(e){return this.clampPoint(e,hi).distanceTo(e)}getBoundingSphere(e){return this.isEmpty()?e.makeEmpty():(this.getCenter(e.center),e.radius=this.getSize(hi).length()*.5),e}intersect(e){return this.min.max(e.min),this.max.min(e.max),this.isEmpty()&&this.makeEmpty(),this}union(e){return this.min.min(e.min),this.max.max(e.max),this}applyMatrix4(e){return this.isEmpty()?this:(Ei[0].set(this.min.x,this.min.y,this.min.z).applyMatrix4(e),Ei[1].set(this.min.x,this.min.y,this.max.z).applyMatrix4(e),Ei[2].set(this.min.x,this.max.y,this.min.z).applyMatrix4(e),Ei[3].set(this.min.x,this.max.y,this.max.z).applyMatrix4(e),Ei[4].set(this.max.x,this.min.y,this.min.z).applyMatrix4(e),Ei[5].set(this.max.x,this.min.y,this.max.z).applyMatrix4(e),Ei[6].set(this.max.x,this.max.y,this.min.z).applyMatrix4(e),Ei[7].set(this.max.x,this.max.y,this.max.z).applyMatrix4(e),this.setFromPoints(Ei),this)}translate(e){return this.min.add(e),this.max.add(e),this}equals(e){return e.min.equals(this.min)&&e.max.equals(this.max)}}const Ei=[new y,new y,new y,new y,new y,new y,new y,new y],hi=new y,Qs=new Gi,An=new y,En=new y,Cn=new y,Vi=new y,Xi=new y,rn=new y,vs=new y,$s=new y,er=new y,an=new y;function da(r,e,t,i,n){for(let s=0,a=r.length-3;s<=a;s+=3){an.fromArray(r,s);const o=n.x*Math.abs(an.x)+n.y*Math.abs(an.y)+n.z*Math.abs(an.z),l=e.dot(an),c=t.dot(an),h=i.dot(an);if(Math.max(-Math.max(l,c,h),Math.min(l,c,h))>o)return!1}return!0}const Xd=new Gi,xs=new y,fa=new y;class Mi{constructor(e=new y,t=-1){this.isSphere=!0,this.center=e,this.radius=t}set(e,t){return this.center.copy(e),this.radius=t,this}setFromPoints(e,t){const i=this.center;t!==void 0?i.copy(t):Xd.setFromPoints(e).getCenter(i);let n=0;for(let s=0,a=e.length;s<a;s++)n=Math.max(n,i.distanceToSquared(e[s]));return this.radius=Math.sqrt(n),this}copy(e){return this.center.copy(e.center),this.radius=e.radius,this}isEmpty(){return this.radius<0}makeEmpty(){return this.center.set(0,0,0),this.radius=-1,this}containsPoint(e){return e.distanceToSquared(this.center)<=this.radius*this.radius}distanceToPoint(e){return e.distanceTo(this.center)-this.radius}intersectsSphere(e){const t=this.radius+e.radius;return e.center.distanceToSquared(this.center)<=t*t}intersectsBox(e){return e.intersectsSphere(this)}intersectsPlane(e){return Math.abs(e.distanceToPoint(this.center))<=this.radius}clampPoint(e,t){const i=this.center.distanceToSquared(e);return t.copy(e),i>this.radius*this.radius&&(t.sub(this.center).normalize(),t.multiplyScalar(this.radius).add(this.center)),t}getBoundingBox(e){return this.isEmpty()?(e.makeEmpty(),e):(e.set(this.center,this.center),e.expandByScalar(this.radius),e)}applyMatrix4(e){return this.center.applyMatrix4(e),this.radius=this.radius*e.getMaxScaleOnAxis(),this}translate(e){return this.center.add(e),this}expandByPoint(e){if(this.isEmpty())return this.center.copy(e),this.radius=0,this;xs.subVectors(e,this.center);const t=xs.lengthSq();if(t>this.radius*this.radius){const i=Math.sqrt(t),n=(i-this.radius)*.5;this.center.addScaledVector(xs,n/i),this.radius+=n}return this}union(e){return e.isEmpty()?this:this.isEmpty()?(this.copy(e),this):(this.center.equals(e.center)===!0?this.radius=Math.max(this.radius,e.radius):(fa.subVectors(e.center,this.center).setLength(e.radius),this.expandByPoint(xs.copy(e.center).add(fa)),this.expandByPoint(xs.copy(e.center).sub(fa))),this)}equals(e){return e.center.equals(this.center)&&e.radius===this.radius}clone(){return new this.constructor().copy(this)}}const Ci=new y,pa=new y,tr=new y,Yi=new y,ma=new y,ir=new y,ga=new y;class qs{constructor(e=new y,t=new y(0,0,-1)){this.origin=e,this.direction=t}set(e,t){return this.origin.copy(e),this.direction.copy(t),this}copy(e){return this.origin.copy(e.origin),this.direction.copy(e.direction),this}at(e,t){return t.copy(this.origin).addScaledVector(this.direction,e)}lookAt(e){return this.direction.copy(e).sub(this.origin).normalize(),this}recast(e){return this.origin.copy(this.at(e,Ci)),this}closestPointToPoint(e,t){t.subVectors(e,this.origin);const i=t.dot(this.direction);return i<0?t.copy(this.origin):t.copy(this.origin).addScaledVector(this.direction,i)}distanceToPoint(e){return Math.sqrt(this.distanceSqToPoint(e))}distanceSqToPoint(e){const t=Ci.subVectors(e,this.origin).dot(this.direction);return t<0?this.origin.distanceToSquared(e):(Ci.copy(this.origin).addScaledVector(this.direction,t),Ci.distanceToSquared(e))}distanceSqToSegment(e,t,i,n){pa.copy(e).add(t).multiplyScalar(.5),tr.copy(t).sub(e).normalize(),Yi.copy(this.origin).sub(pa);const s=e.distanceTo(t)*.5,a=-this.direction.dot(tr),o=Yi.dot(this.direction),l=-Yi.dot(tr),c=Yi.lengthSq(),h=Math.abs(1-a*a);let d,u,f,g;if(h>0)if(d=a*l-o,u=a*o-l,g=s*h,d>=0)if(u>=-g)if(u<=g){const v=1/h;d*=v,u*=v,f=d*(d+a*u+2*o)+u*(a*d+u+2*l)+c}else u=s,d=Math.max(0,-(a*u+o)),f=-d*d+u*(u+2*l)+c;else u=-s,d=Math.max(0,-(a*u+o)),f=-d*d+u*(u+2*l)+c;else u<=-g?(d=Math.max(0,-(-a*s+o)),u=d>0?-s:Math.min(Math.max(-s,-l),s),f=-d*d+u*(u+2*l)+c):u<=g?(d=0,u=Math.min(Math.max(-s,-l),s),f=u*(u+2*l)+c):(d=Math.max(0,-(a*s+o)),u=d>0?s:Math.min(Math.max(-s,-l),s),f=-d*d+u*(u+2*l)+c);else u=a>0?-s:s,d=Math.max(0,-(a*u+o)),f=-d*d+u*(u+2*l)+c;return i&&i.copy(this.origin).addScaledVector(this.direction,d),n&&n.copy(pa).addScaledVector(tr,u),f}intersectSphere(e,t){Ci.subVectors(e.center,this.origin);const i=Ci.dot(this.direction),n=Ci.dot(Ci)-i*i,s=e.radius*e.radius;if(n>s)return null;const a=Math.sqrt(s-n),o=i-a,l=i+a;return l<0?null:o<0?this.at(l,t):this.at(o,t)}intersectsSphere(e){return this.distanceSqToPoint(e.center)<=e.radius*e.radius}distanceToPlane(e){const t=e.normal.dot(this.direction);if(t===0)return e.distanceToPoint(this.origin)===0?0:null;const i=-(this.origin.dot(e.normal)+e.constant)/t;return i>=0?i:null}intersectPlane(e,t){const i=this.distanceToPlane(e);return i===null?null:this.at(i,t)}intersectsPlane(e){const t=e.distanceToPoint(this.origin);return t===0||e.normal.dot(this.direction)*t<0}intersectBox(e,t){let i,n,s,a,o,l;const c=1/this.direction.x,h=1/this.direction.y,d=1/this.direction.z,u=this.origin;return c>=0?(i=(e.min.x-u.x)*c,n=(e.max.x-u.x)*c):(i=(e.max.x-u.x)*c,n=(e.min.x-u.x)*c),h>=0?(s=(e.min.y-u.y)*h,a=(e.max.y-u.y)*h):(s=(e.max.y-u.y)*h,a=(e.min.y-u.y)*h),i>a||s>n||((s>i||isNaN(i))&&(i=s),(a<n||isNaN(n))&&(n=a),d>=0?(o=(e.min.z-u.z)*d,l=(e.max.z-u.z)*d):(o=(e.max.z-u.z)*d,l=(e.min.z-u.z)*d),i>l||o>n)||((o>i||i!==i)&&(i=o),(l<n||n!==n)&&(n=l),n<0)?null:this.at(i>=0?i:n,t)}intersectsBox(e){return this.intersectBox(e,Ci)!==null}intersectTriangle(e,t,i,n,s){ma.subVectors(t,e),ir.subVectors(i,e),ga.crossVectors(ma,ir);let a=this.direction.dot(ga),o;if(a>0){if(n)return null;o=1}else if(a<0)o=-1,a=-a;else return null;Yi.subVectors(this.origin,e);const l=o*this.direction.dot(ir.crossVectors(Yi,ir));if(l<0)return null;const c=o*this.direction.dot(ma.cross(Yi));if(c<0||l+c>a)return null;const h=-o*Yi.dot(ga);return h<0?null:this.at(h/a,s)}applyMatrix4(e){return this.origin.applyMatrix4(e),this.direction.transformDirection(e),this}equals(e){return e.origin.equals(this.origin)&&e.direction.equals(this.direction)}clone(){return new this.constructor().copy(this)}}class Oe{constructor(e,t,i,n,s,a,o,l,c,h,d,u,f,g,v,m){Oe.prototype.isMatrix4=!0,this.elements=[1,0,0,0,0,1,0,0,0,0,1,0,0,0,0,1],e!==void 0&&this.set(e,t,i,n,s,a,o,l,c,h,d,u,f,g,v,m)}set(e,t,i,n,s,a,o,l,c,h,d,u,f,g,v,m){const p=this.elements;return p[0]=e,p[4]=t,p[8]=i,p[12]=n,p[1]=s,p[5]=a,p[9]=o,p[13]=l,p[2]=c,p[6]=h,p[10]=d,p[14]=u,p[3]=f,p[7]=g,p[11]=v,p[15]=m,this}identity(){return this.set(1,0,0,0,0,1,0,0,0,0,1,0,0,0,0,1),this}clone(){return new Oe().fromArray(this.elements)}copy(e){const t=this.elements,i=e.elements;return t[0]=i[0],t[1]=i[1],t[2]=i[2],t[3]=i[3],t[4]=i[4],t[5]=i[5],t[6]=i[6],t[7]=i[7],t[8]=i[8],t[9]=i[9],t[10]=i[10],t[11]=i[11],t[12]=i[12],t[13]=i[13],t[14]=i[14],t[15]=i[15],this}copyPosition(e){const t=this.elements,i=e.elements;return t[12]=i[12],t[13]=i[13],t[14]=i[14],this}setFromMatrix3(e){const t=e.elements;return this.set(t[0],t[3],t[6],0,t[1],t[4],t[7],0,t[2],t[5],t[8],0,0,0,0,1),this}extractBasis(e,t,i){return e.setFromMatrixColumn(this,0),t.setFromMatrixColumn(this,1),i.setFromMatrixColumn(this,2),this}makeBasis(e,t,i){return this.set(e.x,t.x,i.x,0,e.y,t.y,i.y,0,e.z,t.z,i.z,0,0,0,0,1),this}extractRotation(e){const t=this.elements,i=e.elements,n=1/Rn.setFromMatrixColumn(e,0).length(),s=1/Rn.setFromMatrixColumn(e,1).length(),a=1/Rn.setFromMatrixColumn(e,2).length();return t[0]=i[0]*n,t[1]=i[1]*n,t[2]=i[2]*n,t[3]=0,t[4]=i[4]*s,t[5]=i[5]*s,t[6]=i[6]*s,t[7]=0,t[8]=i[8]*a,t[9]=i[9]*a,t[10]=i[10]*a,t[11]=0,t[12]=0,t[13]=0,t[14]=0,t[15]=1,this}makeRotationFromEuler(e){const t=this.elements,i=e.x,n=e.y,s=e.z,a=Math.cos(i),o=Math.sin(i),l=Math.cos(n),c=Math.sin(n),h=Math.cos(s),d=Math.sin(s);if(e.order==="XYZ"){const u=a*h,f=a*d,g=o*h,v=o*d;t[0]=l*h,t[4]=-l*d,t[8]=c,t[1]=f+g*c,t[5]=u-v*c,t[9]=-o*l,t[2]=v-u*c,t[6]=g+f*c,t[10]=a*l}else if(e.order==="YXZ"){const u=l*h,f=l*d,g=c*h,v=c*d;t[0]=u+v*o,t[4]=g*o-f,t[8]=a*c,t[1]=a*d,t[5]=a*h,t[9]=-o,t[2]=f*o-g,t[6]=v+u*o,t[10]=a*l}else if(e.order==="ZXY"){const u=l*h,f=l*d,g=c*h,v=c*d;t[0]=u-v*o,t[4]=-a*d,t[8]=g+f*o,t[1]=f+g*o,t[5]=a*h,t[9]=v-u*o,t[2]=-a*c,t[6]=o,t[10]=a*l}else if(e.order==="ZYX"){const u=a*h,f=a*d,g=o*h,v=o*d;t[0]=l*h,t[4]=g*c-f,t[8]=u*c+v,t[1]=l*d,t[5]=v*c+u,t[9]=f*c-g,t[2]=-c,t[6]=o*l,t[10]=a*l}else if(e.order==="YZX"){const u=a*l,f=a*c,g=o*l,v=o*c;t[0]=l*h,t[4]=v-u*d,t[8]=g*d+f,t[1]=d,t[5]=a*h,t[9]=-o*h,t[2]=-c*h,t[6]=f*d+g,t[10]=u-v*d}else if(e.order==="XZY"){const u=a*l,f=a*c,g=o*l,v=o*c;t[0]=l*h,t[4]=-d,t[8]=c*h,t[1]=u*d+v,t[5]=a*h,t[9]=f*d-g,t[2]=g*d-f,t[6]=o*h,t[10]=v*d+u}return t[3]=0,t[7]=0,t[11]=0,t[12]=0,t[13]=0,t[14]=0,t[15]=1,this}makeRotationFromQuaternion(e){return this.compose(Yd,e,Zd)}lookAt(e,t,i){const n=this.elements;return Kt.subVectors(e,t),Kt.lengthSq()===0&&(Kt.z=1),Kt.normalize(),Zi.crossVectors(i,Kt),Zi.lengthSq()===0&&(Math.abs(i.z)===1?Kt.x+=1e-4:Kt.z+=1e-4,Kt.normalize(),Zi.crossVectors(i,Kt)),Zi.normalize(),nr.crossVectors(Kt,Zi),n[0]=Zi.x,n[4]=nr.x,n[8]=Kt.x,n[1]=Zi.y,n[5]=nr.y,n[9]=Kt.y,n[2]=Zi.z,n[6]=nr.z,n[10]=Kt.z,this}multiply(e){return this.multiplyMatrices(this,e)}premultiply(e){return this.multiplyMatrices(e,this)}multiplyMatrices(e,t){const i=e.elements,n=t.elements,s=this.elements,a=i[0],o=i[4],l=i[8],c=i[12],h=i[1],d=i[5],u=i[9],f=i[13],g=i[2],v=i[6],m=i[10],p=i[14],w=i[3],M=i[7],x=i[11],R=i[15],E=n[0],C=n[4],L=n[8],_=n[12],b=n[1],P=n[5],D=n[9],k=n[13],Y=n[2],j=n[6],X=n[10],ie=n[14],V=n[3],he=n[7],xe=n[11],be=n[15];return s[0]=a*E+o*b+l*Y+c*V,s[4]=a*C+o*P+l*j+c*he,s[8]=a*L+o*D+l*X+c*xe,s[12]=a*_+o*k+l*ie+c*be,s[1]=h*E+d*b+u*Y+f*V,s[5]=h*C+d*P+u*j+f*he,s[9]=h*L+d*D+u*X+f*xe,s[13]=h*_+d*k+u*ie+f*be,s[2]=g*E+v*b+m*Y+p*V,s[6]=g*C+v*P+m*j+p*he,s[10]=g*L+v*D+m*X+p*xe,s[14]=g*_+v*k+m*ie+p*be,s[3]=w*E+M*b+x*Y+R*V,s[7]=w*C+M*P+x*j+R*he,s[11]=w*L+M*D+x*X+R*xe,s[15]=w*_+M*k+x*ie+R*be,this}multiplyScalar(e){const t=this.elements;return t[0]*=e,t[4]*=e,t[8]*=e,t[12]*=e,t[1]*=e,t[5]*=e,t[9]*=e,t[13]*=e,t[2]*=e,t[6]*=e,t[10]*=e,t[14]*=e,t[3]*=e,t[7]*=e,t[11]*=e,t[15]*=e,this}determinant(){const e=this.elements,t=e[0],i=e[4],n=e[8],s=e[12],a=e[1],o=e[5],l=e[9],c=e[13],h=e[2],d=e[6],u=e[10],f=e[14],g=e[3],v=e[7],m=e[11],p=e[15];return g*(+s*l*d-n*c*d-s*o*u+i*c*u+n*o*f-i*l*f)+v*(+t*l*f-t*c*u+s*a*u-n*a*f+n*c*h-s*l*h)+m*(+t*c*d-t*o*f-s*a*d+i*a*f+s*o*h-i*c*h)+p*(-n*o*h-t*l*d+t*o*u+n*a*d-i*a*u+i*l*h)}transpose(){const e=this.elements;let t;return t=e[1],e[1]=e[4],e[4]=t,t=e[2],e[2]=e[8],e[8]=t,t=e[6],e[6]=e[9],e[9]=t,t=e[3],e[3]=e[12],e[12]=t,t=e[7],e[7]=e[13],e[13]=t,t=e[11],e[11]=e[14],e[14]=t,this}setPosition(e,t,i){const n=this.elements;return e.isVector3?(n[12]=e.x,n[13]=e.y,n[14]=e.z):(n[12]=e,n[13]=t,n[14]=i),this}invert(){const e=this.elements,t=e[0],i=e[1],n=e[2],s=e[3],a=e[4],o=e[5],l=e[6],c=e[7],h=e[8],d=e[9],u=e[10],f=e[11],g=e[12],v=e[13],m=e[14],p=e[15],w=d*m*c-v*u*c+v*l*f-o*m*f-d*l*p+o*u*p,M=g*u*c-h*m*c-g*l*f+a*m*f+h*l*p-a*u*p,x=h*v*c-g*d*c+g*o*f-a*v*f-h*o*p+a*d*p,R=g*d*l-h*v*l-g*o*u+a*v*u+h*o*m-a*d*m,E=t*w+i*M+n*x+s*R;if(E===0)return this.set(0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0);const C=1/E;return e[0]=w*C,e[1]=(v*u*s-d*m*s-v*n*f+i*m*f+d*n*p-i*u*p)*C,e[2]=(o*m*s-v*l*s+v*n*c-i*m*c-o*n*p+i*l*p)*C,e[3]=(d*l*s-o*u*s-d*n*c+i*u*c+o*n*f-i*l*f)*C,e[4]=M*C,e[5]=(h*m*s-g*u*s+g*n*f-t*m*f-h*n*p+t*u*p)*C,e[6]=(g*l*s-a*m*s-g*n*c+t*m*c+a*n*p-t*l*p)*C,e[7]=(a*u*s-h*l*s+h*n*c-t*u*c-a*n*f+t*l*f)*C,e[8]=x*C,e[9]=(g*d*s-h*v*s-g*i*f+t*v*f+h*i*p-t*d*p)*C,e[10]=(a*v*s-g*o*s+g*i*c-t*v*c-a*i*p+t*o*p)*C,e[11]=(h*o*s-a*d*s-h*i*c+t*d*c+a*i*f-t*o*f)*C,e[12]=R*C,e[13]=(h*v*n-g*d*n+g*i*u-t*v*u-h*i*m+t*d*m)*C,e[14]=(g*o*n-a*v*n-g*i*l+t*v*l+a*i*m-t*o*m)*C,e[15]=(a*d*n-h*o*n+h*i*l-t*d*l-a*i*u+t*o*u)*C,this}scale(e){const t=this.elements,i=e.x,n=e.y,s=e.z;return t[0]*=i,t[4]*=n,t[8]*=s,t[1]*=i,t[5]*=n,t[9]*=s,t[2]*=i,t[6]*=n,t[10]*=s,t[3]*=i,t[7]*=n,t[11]*=s,this}getMaxScaleOnAxis(){const e=this.elements,t=e[0]*e[0]+e[1]*e[1]+e[2]*e[2],i=e[4]*e[4]+e[5]*e[5]+e[6]*e[6],n=e[8]*e[8]+e[9]*e[9]+e[10]*e[10];return Math.sqrt(Math.max(t,i,n))}makeTranslation(e,t,i){return e.isVector3?this.set(1,0,0,e.x,0,1,0,e.y,0,0,1,e.z,0,0,0,1):this.set(1,0,0,e,0,1,0,t,0,0,1,i,0,0,0,1),this}makeRotationX(e){const t=Math.cos(e),i=Math.sin(e);return this.set(1,0,0,0,0,t,-i,0,0,i,t,0,0,0,0,1),this}makeRotationY(e){const t=Math.cos(e),i=Math.sin(e);return this.set(t,0,i,0,0,1,0,0,-i,0,t,0,0,0,0,1),this}makeRotationZ(e){const t=Math.cos(e),i=Math.sin(e);return this.set(t,-i,0,0,i,t,0,0,0,0,1,0,0,0,0,1),this}makeRotationAxis(e,t){const i=Math.cos(t),n=Math.sin(t),s=1-i,a=e.x,o=e.y,l=e.z,c=s*a,h=s*o;return this.set(c*a+i,c*o-n*l,c*l+n*o,0,c*o+n*l,h*o+i,h*l-n*a,0,c*l-n*o,h*l+n*a,s*l*l+i,0,0,0,0,1),this}makeScale(e,t,i){return this.set(e,0,0,0,0,t,0,0,0,0,i,0,0,0,0,1),this}makeShear(e,t,i,n,s,a){return this.set(1,i,s,0,e,1,a,0,t,n,1,0,0,0,0,1),this}compose(e,t,i){const n=this.elements,s=t._x,a=t._y,o=t._z,l=t._w,c=s+s,h=a+a,d=o+o,u=s*c,f=s*h,g=s*d,v=a*h,m=a*d,p=o*d,w=l*c,M=l*h,x=l*d,R=i.x,E=i.y,C=i.z;return n[0]=(1-(v+p))*R,n[1]=(f+x)*R,n[2]=(g-M)*R,n[3]=0,n[4]=(f-x)*E,n[5]=(1-(u+p))*E,n[6]=(m+w)*E,n[7]=0,n[8]=(g+M)*C,n[9]=(m-w)*C,n[10]=(1-(u+v))*C,n[11]=0,n[12]=e.x,n[13]=e.y,n[14]=e.z,n[15]=1,this}decompose(e,t,i){const n=this.elements;let s=Rn.set(n[0],n[1],n[2]).length();const a=Rn.set(n[4],n[5],n[6]).length(),o=Rn.set(n[8],n[9],n[10]).length();this.determinant()<0&&(s=-s),e.x=n[12],e.y=n[13],e.z=n[14],ui.copy(this);const c=1/s,h=1/a,d=1/o;return ui.elements[0]*=c,ui.elements[1]*=c,ui.elements[2]*=c,ui.elements[4]*=h,ui.elements[5]*=h,ui.elements[6]*=h,ui.elements[8]*=d,ui.elements[9]*=d,ui.elements[10]*=d,t.setFromRotationMatrix(ui),i.x=s,i.y=a,i.z=o,this}makePerspective(e,t,i,n,s,a,o=Fi){const l=this.elements,c=2*s/(t-e),h=2*s/(i-n),d=(t+e)/(t-e),u=(i+n)/(i-n);let f,g;if(o===Fi)f=-(a+s)/(a-s),g=-2*a*s/(a-s);else if(o===Yr)f=-a/(a-s),g=-a*s/(a-s);else throw new Error("THREE.Matrix4.makePerspective(): Invalid coordinate system: "+o);return l[0]=c,l[4]=0,l[8]=d,l[12]=0,l[1]=0,l[5]=h,l[9]=u,l[13]=0,l[2]=0,l[6]=0,l[10]=f,l[14]=g,l[3]=0,l[7]=0,l[11]=-1,l[15]=0,this}makeOrthographic(e,t,i,n,s,a,o=Fi){const l=this.elements,c=1/(t-e),h=1/(i-n),d=1/(a-s),u=(t+e)*c,f=(i+n)*h;let g,v;if(o===Fi)g=(a+s)*d,v=-2*d;else if(o===Yr)g=s*d,v=-1*d;else throw new Error("THREE.Matrix4.makeOrthographic(): Invalid coordinate system: "+o);return l[0]=2*c,l[4]=0,l[8]=0,l[12]=-u,l[1]=0,l[5]=2*h,l[9]=0,l[13]=-f,l[2]=0,l[6]=0,l[10]=v,l[14]=-g,l[3]=0,l[7]=0,l[11]=0,l[15]=1,this}equals(e){const t=this.elements,i=e.elements;for(let n=0;n<16;n++)if(t[n]!==i[n])return!1;return!0}fromArray(e,t=0){for(let i=0;i<16;i++)this.elements[i]=e[i+t];return this}toArray(e=[],t=0){const i=this.elements;return e[t]=i[0],e[t+1]=i[1],e[t+2]=i[2],e[t+3]=i[3],e[t+4]=i[4],e[t+5]=i[5],e[t+6]=i[6],e[t+7]=i[7],e[t+8]=i[8],e[t+9]=i[9],e[t+10]=i[10],e[t+11]=i[11],e[t+12]=i[12],e[t+13]=i[13],e[t+14]=i[14],e[t+15]=i[15],e}}const Rn=new y,ui=new Oe,Yd=new y(0,0,0),Zd=new y(1,1,1),Zi=new y,nr=new y,Kt=new y,Xl=new Oe,Yl=new Qt;class oi{constructor(e=0,t=0,i=0,n=oi.DEFAULT_ORDER){this.isEuler=!0,this._x=e,this._y=t,this._z=i,this._order=n}get x(){return this._x}set x(e){this._x=e,this._onChangeCallback()}get y(){return this._y}set y(e){this._y=e,this._onChangeCallback()}get z(){return this._z}set z(e){this._z=e,this._onChangeCallback()}get order(){return this._order}set order(e){this._order=e,this._onChangeCallback()}set(e,t,i,n=this._order){return this._x=e,this._y=t,this._z=i,this._order=n,this._onChangeCallback(),this}clone(){return new this.constructor(this._x,this._y,this._z,this._order)}copy(e){return this._x=e._x,this._y=e._y,this._z=e._z,this._order=e._order,this._onChangeCallback(),this}setFromRotationMatrix(e,t=this._order,i=!0){const n=e.elements,s=n[0],a=n[4],o=n[8],l=n[1],c=n[5],h=n[9],d=n[2],u=n[6],f=n[10];switch(t){case"XYZ":this._y=Math.asin(Tt(o,-1,1)),Math.abs(o)<.9999999?(this._x=Math.atan2(-h,f),this._z=Math.atan2(-a,s)):(this._x=Math.atan2(u,c),this._z=0);break;case"YXZ":this._x=Math.asin(-Tt(h,-1,1)),Math.abs(h)<.9999999?(this._y=Math.atan2(o,f),this._z=Math.atan2(l,c)):(this._y=Math.atan2(-d,s),this._z=0);break;case"ZXY":this._x=Math.asin(Tt(u,-1,1)),Math.abs(u)<.9999999?(this._y=Math.atan2(-d,f),this._z=Math.atan2(-a,c)):(this._y=0,this._z=Math.atan2(l,s));break;case"ZYX":this._y=Math.asin(-Tt(d,-1,1)),Math.abs(d)<.9999999?(this._x=Math.atan2(u,f),this._z=Math.atan2(l,s)):(this._x=0,this._z=Math.atan2(-a,c));break;case"YZX":this._z=Math.asin(Tt(l,-1,1)),Math.abs(l)<.9999999?(this._x=Math.atan2(-h,c),this._y=Math.atan2(-d,s)):(this._x=0,this._y=Math.atan2(o,f));break;case"XZY":this._z=Math.asin(-Tt(a,-1,1)),Math.abs(a)<.9999999?(this._x=Math.atan2(u,c),this._y=Math.atan2(o,s)):(this._x=Math.atan2(-h,f),this._y=0);break;default:console.warn("THREE.Euler: .setFromRotationMatrix() encountered an unknown order: "+t)}return this._order=t,i===!0&&this._onChangeCallback(),this}setFromQuaternion(e,t,i){return Xl.makeRotationFromQuaternion(e),this.setFromRotationMatrix(Xl,t,i)}setFromVector3(e,t=this._order){return this.set(e.x,e.y,e.z,t)}reorder(e){return Yl.setFromEuler(this),this.setFromQuaternion(Yl,e)}equals(e){return e._x===this._x&&e._y===this._y&&e._z===this._z&&e._order===this._order}fromArray(e){return this._x=e[0],this._y=e[1],this._z=e[2],e[3]!==void 0&&(this._order=e[3]),this._onChangeCallback(),this}toArray(e=[],t=0){return e[t]=this._x,e[t+1]=this._y,e[t+2]=this._z,e[t+3]=this._order,e}_onChange(e){return this._onChangeCallback=e,this}_onChangeCallback(){}*[Symbol.iterator](){yield this._x,yield this._y,yield this._z,yield this._order}}oi.DEFAULT_ORDER="XYZ";class al{constructor(){this.mask=1}set(e){this.mask=(1<<e|0)>>>0}enable(e){this.mask|=1<<e|0}enableAll(){this.mask=-1}toggle(e){this.mask^=1<<e|0}disable(e){this.mask&=~(1<<e|0)}disableAll(){this.mask=0}test(e){return(this.mask&e.mask)!==0}isEnabled(e){return(this.mask&(1<<e|0))!==0}}let qd=0;const Zl=new y,In=new Qt,Ri=new Oe,sr=new y,_s=new y,Kd=new y,jd=new Qt,ql=new y(1,0,0),Kl=new y(0,1,0),jl=new y(0,0,1),Jl={type:"added"},Jd={type:"removed"},Ln={type:"childadded",child:null},va={type:"childremoved",child:null};class ft extends yn{constructor(){super(),this.isObject3D=!0,Object.defineProperty(this,"id",{value:qd++}),this.uuid=ai(),this.name="",this.type="Object3D",this.parent=null,this.children=[],this.up=ft.DEFAULT_UP.clone();const e=new y,t=new oi,i=new Qt,n=new y(1,1,1);function s(){i.setFromEuler(t,!1)}function a(){t.setFromQuaternion(i,void 0,!1)}t._onChange(s),i._onChange(a),Object.defineProperties(this,{position:{configurable:!0,enumerable:!0,value:e},rotation:{configurable:!0,enumerable:!0,value:t},quaternion:{configurable:!0,enumerable:!0,value:i},scale:{configurable:!0,enumerable:!0,value:n},modelViewMatrix:{value:new Oe},normalMatrix:{value:new We}}),this.matrix=new Oe,this.matrixWorld=new Oe,this.matrixAutoUpdate=ft.DEFAULT_MATRIX_AUTO_UPDATE,this.matrixWorldAutoUpdate=ft.DEFAULT_MATRIX_WORLD_AUTO_UPDATE,this.matrixWorldNeedsUpdate=!1,this.layers=new al,this.visible=!0,this.castShadow=!1,this.receiveShadow=!1,this.frustumCulled=!0,this.renderOrder=0,this.animations=[],this.userData={}}onBeforeShadow(){}onAfterShadow(){}onBeforeRender(){}onAfterRender(){}applyMatrix4(e){this.matrixAutoUpdate&&this.updateMatrix(),this.matrix.premultiply(e),this.matrix.decompose(this.position,this.quaternion,this.scale)}applyQuaternion(e){return this.quaternion.premultiply(e),this}setRotationFromAxisAngle(e,t){this.quaternion.setFromAxisAngle(e,t)}setRotationFromEuler(e){this.quaternion.setFromEuler(e,!0)}setRotationFromMatrix(e){this.quaternion.setFromRotationMatrix(e)}setRotationFromQuaternion(e){this.quaternion.copy(e)}rotateOnAxis(e,t){return In.setFromAxisAngle(e,t),this.quaternion.multiply(In),this}rotateOnWorldAxis(e,t){return In.setFromAxisAngle(e,t),this.quaternion.premultiply(In),this}rotateX(e){return this.rotateOnAxis(ql,e)}rotateY(e){return this.rotateOnAxis(Kl,e)}rotateZ(e){return this.rotateOnAxis(jl,e)}translateOnAxis(e,t){return Zl.copy(e).applyQuaternion(this.quaternion),this.position.add(Zl.multiplyScalar(t)),this}translateX(e){return this.translateOnAxis(ql,e)}translateY(e){return this.translateOnAxis(Kl,e)}translateZ(e){return this.translateOnAxis(jl,e)}localToWorld(e){return this.updateWorldMatrix(!0,!1),e.applyMatrix4(this.matrixWorld)}worldToLocal(e){return this.updateWorldMatrix(!0,!1),e.applyMatrix4(Ri.copy(this.matrixWorld).invert())}lookAt(e,t,i){e.isVector3?sr.copy(e):sr.set(e,t,i);const n=this.parent;this.updateWorldMatrix(!0,!1),_s.setFromMatrixPosition(this.matrixWorld),this.isCamera||this.isLight?Ri.lookAt(_s,sr,this.up):Ri.lookAt(sr,_s,this.up),this.quaternion.setFromRotationMatrix(Ri),n&&(Ri.extractRotation(n.matrixWorld),In.setFromRotationMatrix(Ri),this.quaternion.premultiply(In.invert()))}add(e){if(arguments.length>1){for(let t=0;t<arguments.length;t++)this.add(arguments[t]);return this}return e===this?(console.error("THREE.Object3D.add: object can't be added as a child of itself.",e),this):(e&&e.isObject3D?(e.removeFromParent(),e.parent=this,this.children.push(e),e.dispatchEvent(Jl),Ln.child=e,this.dispatchEvent(Ln),Ln.child=null):console.error("THREE.Object3D.add: object not an instance of THREE.Object3D.",e),this)}remove(e){if(arguments.length>1){for(let i=0;i<arguments.length;i++)this.remove(arguments[i]);return this}const t=this.children.indexOf(e);return t!==-1&&(e.parent=null,this.children.splice(t,1),e.dispatchEvent(Jd),va.child=e,this.dispatchEvent(va),va.child=null),this}removeFromParent(){const e=this.parent;return e!==null&&e.remove(this),this}clear(){return this.remove(...this.children)}attach(e){return this.updateWorldMatrix(!0,!1),Ri.copy(this.matrixWorld).invert(),e.parent!==null&&(e.parent.updateWorldMatrix(!0,!1),Ri.multiply(e.parent.matrixWorld)),e.applyMatrix4(Ri),e.removeFromParent(),e.parent=this,this.children.push(e),e.updateWorldMatrix(!1,!0),e.dispatchEvent(Jl),Ln.child=e,this.dispatchEvent(Ln),Ln.child=null,this}getObjectById(e){return this.getObjectByProperty("id",e)}getObjectByName(e){return this.getObjectByProperty("name",e)}getObjectByProperty(e,t){if(this[e]===t)return this;for(let i=0,n=this.children.length;i<n;i++){const a=this.children[i].getObjectByProperty(e,t);if(a!==void 0)return a}}getObjectsByProperty(e,t,i=[]){this[e]===t&&i.push(this);const n=this.children;for(let s=0,a=n.length;s<a;s++)n[s].getObjectsByProperty(e,t,i);return i}getWorldPosition(e){return this.updateWorldMatrix(!0,!1),e.setFromMatrixPosition(this.matrixWorld)}getWorldQuaternion(e){return this.updateWorldMatrix(!0,!1),this.matrixWorld.decompose(_s,e,Kd),e}getWorldScale(e){return this.updateWorldMatrix(!0,!1),this.matrixWorld.decompose(_s,jd,e),e}getWorldDirection(e){this.updateWorldMatrix(!0,!1);const t=this.matrixWorld.elements;return e.set(t[8],t[9],t[10]).normalize()}raycast(){}traverse(e){e(this);const t=this.children;for(let i=0,n=t.length;i<n;i++)t[i].traverse(e)}traverseVisible(e){if(this.visible===!1)return;e(this);const t=this.children;for(let i=0,n=t.length;i<n;i++)t[i].traverseVisible(e)}traverseAncestors(e){const t=this.parent;t!==null&&(e(t),t.traverseAncestors(e))}updateMatrix(){this.matrix.compose(this.position,this.quaternion,this.scale),this.matrixWorldNeedsUpdate=!0}updateMatrixWorld(e){this.matrixAutoUpdate&&this.updateMatrix(),(this.matrixWorldNeedsUpdate||e)&&(this.matrixWorldAutoUpdate===!0&&(this.parent===null?this.matrixWorld.copy(this.matrix):this.matrixWorld.multiplyMatrices(this.parent.matrixWorld,this.matrix)),this.matrixWorldNeedsUpdate=!1,e=!0);const t=this.children;for(let i=0,n=t.length;i<n;i++)t[i].updateMatrixWorld(e)}updateWorldMatrix(e,t){const i=this.parent;if(e===!0&&i!==null&&i.updateWorldMatrix(!0,!1),this.matrixAutoUpdate&&this.updateMatrix(),this.matrixWorldAutoUpdate===!0&&(this.parent===null?this.matrixWorld.copy(this.matrix):this.matrixWorld.multiplyMatrices(this.parent.matrixWorld,this.matrix)),t===!0){const n=this.children;for(let s=0,a=n.length;s<a;s++)n[s].updateWorldMatrix(!1,!0)}}toJSON(e){const t=e===void 0||typeof e=="string",i={};t&&(e={geometries:{},materials:{},textures:{},images:{},shapes:{},skeletons:{},animations:{},nodes:{}},i.metadata={version:4.6,type:"Object",generator:"Object3D.toJSON"});const n={};n.uuid=this.uuid,n.type=this.type,this.name!==""&&(n.name=this.name),this.castShadow===!0&&(n.castShadow=!0),this.receiveShadow===!0&&(n.receiveShadow=!0),this.visible===!1&&(n.visible=!1),this.frustumCulled===!1&&(n.frustumCulled=!1),this.renderOrder!==0&&(n.renderOrder=this.renderOrder),Object.keys(this.userData).length>0&&(n.userData=this.userData),n.layers=this.layers.mask,n.matrix=this.matrix.toArray(),n.up=this.up.toArray(),this.matrixAutoUpdate===!1&&(n.matrixAutoUpdate=!1),this.isInstancedMesh&&(n.type="InstancedMesh",n.count=this.count,n.instanceMatrix=this.instanceMatrix.toJSON(),this.instanceColor!==null&&(n.instanceColor=this.instanceColor.toJSON())),this.isBatchedMesh&&(n.type="BatchedMesh",n.perObjectFrustumCulled=this.perObjectFrustumCulled,n.sortObjects=this.sortObjects,n.drawRanges=this._drawRanges,n.reservedRanges=this._reservedRanges,n.visibility=this._visibility,n.active=this._active,n.bounds=this._bounds.map(o=>({boxInitialized:o.boxInitialized,boxMin:o.box.min.toArray(),boxMax:o.box.max.toArray(),sphereInitialized:o.sphereInitialized,sphereRadius:o.sphere.radius,sphereCenter:o.sphere.center.toArray()})),n.maxInstanceCount=this._maxInstanceCount,n.maxVertexCount=this._maxVertexCount,n.maxIndexCount=this._maxIndexCount,n.geometryInitialized=this._geometryInitialized,n.geometryCount=this._geometryCount,n.matricesTexture=this._matricesTexture.toJSON(e),this._colorsTexture!==null&&(n.colorsTexture=this._colorsTexture.toJSON(e)),this.boundingSphere!==null&&(n.boundingSphere={center:n.boundingSphere.center.toArray(),radius:n.boundingSphere.radius}),this.boundingBox!==null&&(n.boundingBox={min:n.boundingBox.min.toArray(),max:n.boundingBox.max.toArray()}));function s(o,l){return o[l.uuid]===void 0&&(o[l.uuid]=l.toJSON(e)),l.uuid}if(this.isScene)this.background&&(this.background.isColor?n.background=this.background.toJSON():this.background.isTexture&&(n.background=this.background.toJSON(e).uuid)),this.environment&&this.environment.isTexture&&this.environment.isRenderTargetTexture!==!0&&(n.environment=this.environment.toJSON(e).uuid);else if(this.isMesh||this.isLine||this.isPoints){n.geometry=s(e.geometries,this.geometry);const o=this.geometry.parameters;if(o!==void 0&&o.shapes!==void 0){const l=o.shapes;if(Array.isArray(l))for(let c=0,h=l.length;c<h;c++){const d=l[c];s(e.shapes,d)}else s(e.shapes,l)}}if(this.isSkinnedMesh&&(n.bindMode=this.bindMode,n.bindMatrix=this.bindMatrix.toArray(),this.skeleton!==void 0&&(s(e.skeletons,this.skeleton),n.skeleton=this.skeleton.uuid)),this.material!==void 0)if(Array.isArray(this.material)){const o=[];for(let l=0,c=this.material.length;l<c;l++)o.push(s(e.materials,this.material[l]));n.material=o}else n.material=s(e.materials,this.material);if(this.children.length>0){n.children=[];for(let o=0;o<this.children.length;o++)n.children.push(this.children[o].toJSON(e).object)}if(this.animations.length>0){n.animations=[];for(let o=0;o<this.animations.length;o++){const l=this.animations[o];n.animations.push(s(e.animations,l))}}if(t){const o=a(e.geometries),l=a(e.materials),c=a(e.textures),h=a(e.images),d=a(e.shapes),u=a(e.skeletons),f=a(e.animations),g=a(e.nodes);o.length>0&&(i.geometries=o),l.length>0&&(i.materials=l),c.length>0&&(i.textures=c),h.length>0&&(i.images=h),d.length>0&&(i.shapes=d),u.length>0&&(i.skeletons=u),f.length>0&&(i.animations=f),g.length>0&&(i.nodes=g)}return i.object=n,i;function a(o){const l=[];for(const c in o){const h=o[c];delete h.metadata,l.push(h)}return l}}clone(e){return new this.constructor().copy(this,e)}copy(e,t=!0){if(this.name=e.name,this.up.copy(e.up),this.position.copy(e.position),this.rotation.order=e.rotation.order,this.quaternion.copy(e.quaternion),this.scale.copy(e.scale),this.matrix.copy(e.matrix),this.matrixWorld.copy(e.matrixWorld),this.matrixAutoUpdate=e.matrixAutoUpdate,this.matrixWorldAutoUpdate=e.matrixWorldAutoUpdate,this.matrixWorldNeedsUpdate=e.matrixWorldNeedsUpdate,this.layers.mask=e.layers.mask,this.visible=e.visible,this.castShadow=e.castShadow,this.receiveShadow=e.receiveShadow,this.frustumCulled=e.frustumCulled,this.renderOrder=e.renderOrder,this.animations=e.animations.slice(),this.userData=JSON.parse(JSON.stringify(e.userData)),t===!0)for(let i=0;i<e.children.length;i++){const n=e.children[i];this.add(n.clone())}return this}}ft.DEFAULT_UP=new y(0,1,0);ft.DEFAULT_MATRIX_AUTO_UPDATE=!0;ft.DEFAULT_MATRIX_WORLD_AUTO_UPDATE=!0;const di=new y,Ii=new y,xa=new y,Li=new y,Pn=new y,Dn=new y,Ql=new y,_a=new y,ya=new y,Ma=new y,wa=new tt,Sa=new tt,ba=new tt;class ni{constructor(e=new y,t=new y,i=new y){this.a=e,this.b=t,this.c=i}static getNormal(e,t,i,n){n.subVectors(i,t),di.subVectors(e,t),n.cross(di);const s=n.lengthSq();return s>0?n.multiplyScalar(1/Math.sqrt(s)):n.set(0,0,0)}static getBarycoord(e,t,i,n,s){di.subVectors(n,t),Ii.subVectors(i,t),xa.subVectors(e,t);const a=di.dot(di),o=di.dot(Ii),l=di.dot(xa),c=Ii.dot(Ii),h=Ii.dot(xa),d=a*c-o*o;if(d===0)return s.set(0,0,0),null;const u=1/d,f=(c*l-o*h)*u,g=(a*h-o*l)*u;return s.set(1-f-g,g,f)}static containsPoint(e,t,i,n){return this.getBarycoord(e,t,i,n,Li)===null?!1:Li.x>=0&&Li.y>=0&&Li.x+Li.y<=1}static getInterpolation(e,t,i,n,s,a,o,l){return this.getBarycoord(e,t,i,n,Li)===null?(l.x=0,l.y=0,"z"in l&&(l.z=0),"w"in l&&(l.w=0),null):(l.setScalar(0),l.addScaledVector(s,Li.x),l.addScaledVector(a,Li.y),l.addScaledVector(o,Li.z),l)}static getInterpolatedAttribute(e,t,i,n,s,a){return wa.setScalar(0),Sa.setScalar(0),ba.setScalar(0),wa.fromBufferAttribute(e,t),Sa.fromBufferAttribute(e,i),ba.fromBufferAttribute(e,n),a.setScalar(0),a.addScaledVector(wa,s.x),a.addScaledVector(Sa,s.y),a.addScaledVector(ba,s.z),a}static isFrontFacing(e,t,i,n){return di.subVectors(i,t),Ii.subVectors(e,t),di.cross(Ii).dot(n)<0}set(e,t,i){return this.a.copy(e),this.b.copy(t),this.c.copy(i),this}setFromPointsAndIndices(e,t,i,n){return this.a.copy(e[t]),this.b.copy(e[i]),this.c.copy(e[n]),this}setFromAttributeAndIndices(e,t,i,n){return this.a.fromBufferAttribute(e,t),this.b.fromBufferAttribute(e,i),this.c.fromBufferAttribute(e,n),this}clone(){return new this.constructor().copy(this)}copy(e){return this.a.copy(e.a),this.b.copy(e.b),this.c.copy(e.c),this}getArea(){return di.subVectors(this.c,this.b),Ii.subVectors(this.a,this.b),di.cross(Ii).length()*.5}getMidpoint(e){return e.addVectors(this.a,this.b).add(this.c).multiplyScalar(1/3)}getNormal(e){return ni.getNormal(this.a,this.b,this.c,e)}getPlane(e){return e.setFromCoplanarPoints(this.a,this.b,this.c)}getBarycoord(e,t){return ni.getBarycoord(e,this.a,this.b,this.c,t)}getInterpolation(e,t,i,n,s){return ni.getInterpolation(e,this.a,this.b,this.c,t,i,n,s)}containsPoint(e){return ni.containsPoint(e,this.a,this.b,this.c)}isFrontFacing(e){return ni.isFrontFacing(this.a,this.b,this.c,e)}intersectsBox(e){return e.intersectsTriangle(this)}closestPointToPoint(e,t){const i=this.a,n=this.b,s=this.c;let a,o;Pn.subVectors(n,i),Dn.subVectors(s,i),_a.subVectors(e,i);const l=Pn.dot(_a),c=Dn.dot(_a);if(l<=0&&c<=0)return t.copy(i);ya.subVectors(e,n);const h=Pn.dot(ya),d=Dn.dot(ya);if(h>=0&&d<=h)return t.copy(n);const u=l*d-h*c;if(u<=0&&l>=0&&h<=0)return a=l/(l-h),t.copy(i).addScaledVector(Pn,a);Ma.subVectors(e,s);const f=Pn.dot(Ma),g=Dn.dot(Ma);if(g>=0&&f<=g)return t.copy(s);const v=f*c-l*g;if(v<=0&&c>=0&&g<=0)return o=c/(c-g),t.copy(i).addScaledVector(Dn,o);const m=h*g-f*d;if(m<=0&&d-h>=0&&f-g>=0)return Ql.subVectors(s,n),o=(d-h)/(d-h+(f-g)),t.copy(n).addScaledVector(Ql,o);const p=1/(m+v+u);return a=v*p,o=u*p,t.copy(i).addScaledVector(Pn,a).addScaledVector(Dn,o)}equals(e){return e.a.equals(this.a)&&e.b.equals(this.b)&&e.c.equals(this.c)}}const Vh={aliceblue:15792383,antiquewhite:16444375,aqua:65535,aquamarine:8388564,azure:15794175,beige:16119260,bisque:16770244,black:0,blanchedalmond:16772045,blue:255,blueviolet:9055202,brown:10824234,burlywood:14596231,cadetblue:6266528,chartreuse:8388352,chocolate:13789470,coral:16744272,cornflowerblue:6591981,cornsilk:16775388,crimson:14423100,cyan:65535,darkblue:139,darkcyan:35723,darkgoldenrod:12092939,darkgray:11119017,darkgreen:25600,darkgrey:11119017,darkkhaki:12433259,darkmagenta:9109643,darkolivegreen:5597999,darkorange:16747520,darkorchid:10040012,darkred:9109504,darksalmon:15308410,darkseagreen:9419919,darkslateblue:4734347,darkslategray:3100495,darkslategrey:3100495,darkturquoise:52945,darkviolet:9699539,deeppink:16716947,deepskyblue:49151,dimgray:6908265,dimgrey:6908265,dodgerblue:2003199,firebrick:11674146,floralwhite:16775920,forestgreen:2263842,fuchsia:16711935,gainsboro:14474460,ghostwhite:16316671,gold:16766720,goldenrod:14329120,gray:8421504,green:32768,greenyellow:11403055,grey:8421504,honeydew:15794160,hotpink:16738740,indianred:13458524,indigo:4915330,ivory:16777200,khaki:15787660,lavender:15132410,lavenderblush:16773365,lawngreen:8190976,lemonchiffon:16775885,lightblue:11393254,lightcoral:15761536,lightcyan:14745599,lightgoldenrodyellow:16448210,lightgray:13882323,lightgreen:9498256,lightgrey:13882323,lightpink:16758465,lightsalmon:16752762,lightseagreen:2142890,lightskyblue:8900346,lightslategray:7833753,lightslategrey:7833753,lightsteelblue:11584734,lightyellow:16777184,lime:65280,limegreen:3329330,linen:16445670,magenta:16711935,maroon:8388608,mediumaquamarine:6737322,mediumblue:205,mediumorchid:12211667,mediumpurple:9662683,mediumseagreen:3978097,mediumslateblue:8087790,mediumspringgreen:64154,mediumturquoise:4772300,mediumvioletred:13047173,midnightblue:1644912,mintcream:16121850,mistyrose:16770273,moccasin:16770229,navajowhite:16768685,navy:128,oldlace:16643558,olive:8421376,olivedrab:7048739,orange:16753920,orangered:16729344,orchid:14315734,palegoldenrod:15657130,palegreen:10025880,paleturquoise:11529966,palevioletred:14381203,papayawhip:16773077,peachpuff:16767673,peru:13468991,pink:16761035,plum:14524637,powderblue:11591910,purple:8388736,rebeccapurple:6697881,red:16711680,rosybrown:12357519,royalblue:4286945,saddlebrown:9127187,salmon:16416882,sandybrown:16032864,seagreen:3050327,seashell:16774638,sienna:10506797,silver:12632256,skyblue:8900331,slateblue:6970061,slategray:7372944,slategrey:7372944,snow:16775930,springgreen:65407,steelblue:4620980,tan:13808780,teal:32896,thistle:14204888,tomato:16737095,turquoise:4251856,violet:15631086,wheat:16113331,white:16777215,whitesmoke:16119285,yellow:16776960,yellowgreen:10145074},qi={h:0,s:0,l:0},rr={h:0,s:0,l:0};function Ta(r,e,t){return t<0&&(t+=1),t>1&&(t-=1),t<1/6?r+(e-r)*6*t:t<1/2?e:t<2/3?r+(e-r)*6*(2/3-t):r}class ge{constructor(e,t,i){return this.isColor=!0,this.r=1,this.g=1,this.b=1,this.set(e,t,i)}set(e,t,i){if(t===void 0&&i===void 0){const n=e;n&&n.isColor?this.copy(n):typeof n=="number"?this.setHex(n):typeof n=="string"&&this.setStyle(n)}else this.setRGB(e,t,i);return this}setScalar(e){return this.r=e,this.g=e,this.b=e,this}setHex(e,t=yt){return e=Math.floor(e),this.r=(e>>16&255)/255,this.g=(e>>8&255)/255,this.b=(e&255)/255,je.toWorkingColorSpace(this,t),this}setRGB(e,t,i,n=je.workingColorSpace){return this.r=e,this.g=t,this.b=i,je.toWorkingColorSpace(this,n),this}setHSL(e,t,i,n=je.workingColorSpace){if(e=rl(e,1),t=Tt(t,0,1),i=Tt(i,0,1),t===0)this.r=this.g=this.b=i;else{const s=i<=.5?i*(1+t):i+t-i*t,a=2*i-s;this.r=Ta(a,s,e+1/3),this.g=Ta(a,s,e),this.b=Ta(a,s,e-1/3)}return je.toWorkingColorSpace(this,n),this}setStyle(e,t=yt){function i(s){s!==void 0&&parseFloat(s)<1&&console.warn("THREE.Color: Alpha component of "+e+" will be ignored.")}let n;if(n=/^(\w+)\(([^\)]*)\)/.exec(e)){let s;const a=n[1],o=n[2];switch(a){case"rgb":case"rgba":if(s=/^\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)\s*(?:,\s*(\d*\.?\d+)\s*)?$/.exec(o))return i(s[4]),this.setRGB(Math.min(255,parseInt(s[1],10))/255,Math.min(255,parseInt(s[2],10))/255,Math.min(255,parseInt(s[3],10))/255,t);if(s=/^\s*(\d+)\%\s*,\s*(\d+)\%\s*,\s*(\d+)\%\s*(?:,\s*(\d*\.?\d+)\s*)?$/.exec(o))return i(s[4]),this.setRGB(Math.min(100,parseInt(s[1],10))/100,Math.min(100,parseInt(s[2],10))/100,Math.min(100,parseInt(s[3],10))/100,t);break;case"hsl":case"hsla":if(s=/^\s*(\d*\.?\d+)\s*,\s*(\d*\.?\d+)\%\s*,\s*(\d*\.?\d+)\%\s*(?:,\s*(\d*\.?\d+)\s*)?$/.exec(o))return i(s[4]),this.setHSL(parseFloat(s[1])/360,parseFloat(s[2])/100,parseFloat(s[3])/100,t);break;default:console.warn("THREE.Color: Unknown color model "+e)}}else if(n=/^\#([A-Fa-f\d]+)$/.exec(e)){const s=n[1],a=s.length;if(a===3)return this.setRGB(parseInt(s.charAt(0),16)/15,parseInt(s.charAt(1),16)/15,parseInt(s.charAt(2),16)/15,t);if(a===6)return this.setHex(parseInt(s,16),t);console.warn("THREE.Color: Invalid hex color "+e)}else if(e&&e.length>0)return this.setColorName(e,t);return this}setColorName(e,t=yt){const i=Vh[e.toLowerCase()];return i!==void 0?this.setHex(i,t):console.warn("THREE.Color: Unknown color "+e),this}clone(){return new this.constructor(this.r,this.g,this.b)}copy(e){return this.r=e.r,this.g=e.g,this.b=e.b,this}copySRGBToLinear(e){return this.r=Oi(e.r),this.g=Oi(e.g),this.b=Oi(e.b),this}copyLinearToSRGB(e){return this.r=jn(e.r),this.g=jn(e.g),this.b=jn(e.b),this}convertSRGBToLinear(){return this.copySRGBToLinear(this),this}convertLinearToSRGB(){return this.copyLinearToSRGB(this),this}getHex(e=yt){return je.fromWorkingColorSpace(Pt.copy(this),e),Math.round(Tt(Pt.r*255,0,255))*65536+Math.round(Tt(Pt.g*255,0,255))*256+Math.round(Tt(Pt.b*255,0,255))}getHexString(e=yt){return("000000"+this.getHex(e).toString(16)).slice(-6)}getHSL(e,t=je.workingColorSpace){je.fromWorkingColorSpace(Pt.copy(this),t);const i=Pt.r,n=Pt.g,s=Pt.b,a=Math.max(i,n,s),o=Math.min(i,n,s);let l,c;const h=(o+a)/2;if(o===a)l=0,c=0;else{const d=a-o;switch(c=h<=.5?d/(a+o):d/(2-a-o),a){case i:l=(n-s)/d+(n<s?6:0);break;case n:l=(s-i)/d+2;break;case s:l=(i-n)/d+4;break}l/=6}return e.h=l,e.s=c,e.l=h,e}getRGB(e,t=je.workingColorSpace){return je.fromWorkingColorSpace(Pt.copy(this),t),e.r=Pt.r,e.g=Pt.g,e.b=Pt.b,e}getStyle(e=yt){je.fromWorkingColorSpace(Pt.copy(this),e);const t=Pt.r,i=Pt.g,n=Pt.b;return e!==yt?`color(${e} ${t.toFixed(3)} ${i.toFixed(3)} ${n.toFixed(3)})`:`rgb(${Math.round(t*255)},${Math.round(i*255)},${Math.round(n*255)})`}offsetHSL(e,t,i){return this.getHSL(qi),this.setHSL(qi.h+e,qi.s+t,qi.l+i)}add(e){return this.r+=e.r,this.g+=e.g,this.b+=e.b,this}addColors(e,t){return this.r=e.r+t.r,this.g=e.g+t.g,this.b=e.b+t.b,this}addScalar(e){return this.r+=e,this.g+=e,this.b+=e,this}sub(e){return this.r=Math.max(0,this.r-e.r),this.g=Math.max(0,this.g-e.g),this.b=Math.max(0,this.b-e.b),this}multiply(e){return this.r*=e.r,this.g*=e.g,this.b*=e.b,this}multiplyScalar(e){return this.r*=e,this.g*=e,this.b*=e,this}lerp(e,t){return this.r+=(e.r-this.r)*t,this.g+=(e.g-this.g)*t,this.b+=(e.b-this.b)*t,this}lerpColors(e,t,i){return this.r=e.r+(t.r-e.r)*i,this.g=e.g+(t.g-e.g)*i,this.b=e.b+(t.b-e.b)*i,this}lerpHSL(e,t){this.getHSL(qi),e.getHSL(rr);const i=Ns(qi.h,rr.h,t),n=Ns(qi.s,rr.s,t),s=Ns(qi.l,rr.l,t);return this.setHSL(i,n,s),this}setFromVector3(e){return this.r=e.x,this.g=e.y,this.b=e.z,this}applyMatrix3(e){const t=this.r,i=this.g,n=this.b,s=e.elements;return this.r=s[0]*t+s[3]*i+s[6]*n,this.g=s[1]*t+s[4]*i+s[7]*n,this.b=s[2]*t+s[5]*i+s[8]*n,this}equals(e){return e.r===this.r&&e.g===this.g&&e.b===this.b}fromArray(e,t=0){return this.r=e[t],this.g=e[t+1],this.b=e[t+2],this}toArray(e=[],t=0){return e[t]=this.r,e[t+1]=this.g,e[t+2]=this.b,e}fromBufferAttribute(e,t){return this.r=e.getX(t),this.g=e.getY(t),this.b=e.getZ(t),this}toJSON(){return this.getHex()}*[Symbol.iterator](){yield this.r,yield this.g,yield this.b}}const Pt=new ge;ge.NAMES=Vh;let Qd=0;class mi extends yn{static get type(){return"Material"}get type(){return this.constructor.type}set type(e){}constructor(){super(),this.isMaterial=!0,Object.defineProperty(this,"id",{value:Qd++}),this.uuid=ai(),this.name="",this.blending=qn,this.side=ki,this.vertexColors=!1,this.opacity=1,this.transparent=!1,this.alphaHash=!1,this.blendSrc=Ka,this.blendDst=ja,this.blendEquation=pn,this.blendSrcAlpha=null,this.blendDstAlpha=null,this.blendEquationAlpha=null,this.blendColor=new ge(0,0,0),this.blendAlpha=0,this.depthFunc=vn,this.depthTest=!0,this.depthWrite=!0,this.stencilWriteMask=255,this.stencilFunc=Ul,this.stencilRef=0,this.stencilFuncMask=255,this.stencilFail=bn,this.stencilZFail=bn,this.stencilZPass=bn,this.stencilWrite=!1,this.clippingPlanes=null,this.clipIntersection=!1,this.clipShadows=!1,this.shadowSide=null,this.colorWrite=!0,this.precision=null,this.polygonOffset=!1,this.polygonOffsetFactor=0,this.polygonOffsetUnits=0,this.dithering=!1,this.alphaToCoverage=!1,this.premultipliedAlpha=!1,this.forceSinglePass=!1,this.visible=!0,this.toneMapped=!0,this.userData={},this.version=0,this._alphaTest=0}get alphaTest(){return this._alphaTest}set alphaTest(e){this._alphaTest>0!=e>0&&this.version++,this._alphaTest=e}onBeforeRender(){}onBeforeCompile(){}customProgramCacheKey(){return this.onBeforeCompile.toString()}setValues(e){if(e!==void 0)for(const t in e){const i=e[t];if(i===void 0){console.warn(`THREE.Material: parameter '${t}' has value of undefined.`);continue}const n=this[t];if(n===void 0){console.warn(`THREE.Material: '${t}' is not a property of THREE.${this.type}.`);continue}n&&n.isColor?n.set(i):n&&n.isVector3&&i&&i.isVector3?n.copy(i):this[t]=i}}toJSON(e){const t=e===void 0||typeof e=="string";t&&(e={textures:{},images:{}});const i={metadata:{version:4.6,type:"Material",generator:"Material.toJSON"}};i.uuid=this.uuid,i.type=this.type,this.name!==""&&(i.name=this.name),this.color&&this.color.isColor&&(i.color=this.color.getHex()),this.roughness!==void 0&&(i.roughness=this.roughness),this.metalness!==void 0&&(i.metalness=this.metalness),this.sheen!==void 0&&(i.sheen=this.sheen),this.sheenColor&&this.sheenColor.isColor&&(i.sheenColor=this.sheenColor.getHex()),this.sheenRoughness!==void 0&&(i.sheenRoughness=this.sheenRoughness),this.emissive&&this.emissive.isColor&&(i.emissive=this.emissive.getHex()),this.emissiveIntensity!==void 0&&this.emissiveIntensity!==1&&(i.emissiveIntensity=this.emissiveIntensity),this.specular&&this.specular.isColor&&(i.specular=this.specular.getHex()),this.specularIntensity!==void 0&&(i.specularIntensity=this.specularIntensity),this.specularColor&&this.specularColor.isColor&&(i.specularColor=this.specularColor.getHex()),this.shininess!==void 0&&(i.shininess=this.shininess),this.clearcoat!==void 0&&(i.clearcoat=this.clearcoat),this.clearcoatRoughness!==void 0&&(i.clearcoatRoughness=this.clearcoatRoughness),this.clearcoatMap&&this.clearcoatMap.isTexture&&(i.clearcoatMap=this.clearcoatMap.toJSON(e).uuid),this.clearcoatRoughnessMap&&this.clearcoatRoughnessMap.isTexture&&(i.clearcoatRoughnessMap=this.clearcoatRoughnessMap.toJSON(e).uuid),this.clearcoatNormalMap&&this.clearcoatNormalMap.isTexture&&(i.clearcoatNormalMap=this.clearcoatNormalMap.toJSON(e).uuid,i.clearcoatNormalScale=this.clearcoatNormalScale.toArray()),this.dispersion!==void 0&&(i.dispersion=this.dispersion),this.iridescence!==void 0&&(i.iridescence=this.iridescence),this.iridescenceIOR!==void 0&&(i.iridescenceIOR=this.iridescenceIOR),this.iridescenceThicknessRange!==void 0&&(i.iridescenceThicknessRange=this.iridescenceThicknessRange),this.iridescenceMap&&this.iridescenceMap.isTexture&&(i.iridescenceMap=this.iridescenceMap.toJSON(e).uuid),this.iridescenceThicknessMap&&this.iridescenceThicknessMap.isTexture&&(i.iridescenceThicknessMap=this.iridescenceThicknessMap.toJSON(e).uuid),this.anisotropy!==void 0&&(i.anisotropy=this.anisotropy),this.anisotropyRotation!==void 0&&(i.anisotropyRotation=this.anisotropyRotation),this.anisotropyMap&&this.anisotropyMap.isTexture&&(i.anisotropyMap=this.anisotropyMap.toJSON(e).uuid),this.map&&this.map.isTexture&&(i.map=this.map.toJSON(e).uuid),this.matcap&&this.matcap.isTexture&&(i.matcap=this.matcap.toJSON(e).uuid),this.alphaMap&&this.alphaMap.isTexture&&(i.alphaMap=this.alphaMap.toJSON(e).uuid),this.lightMap&&this.lightMap.isTexture&&(i.lightMap=this.lightMap.toJSON(e).uuid,i.lightMapIntensity=this.lightMapIntensity),this.aoMap&&this.aoMap.isTexture&&(i.aoMap=this.aoMap.toJSON(e).uuid,i.aoMapIntensity=this.aoMapIntensity),this.bumpMap&&this.bumpMap.isTexture&&(i.bumpMap=this.bumpMap.toJSON(e).uuid,i.bumpScale=this.bumpScale),this.normalMap&&this.normalMap.isTexture&&(i.normalMap=this.normalMap.toJSON(e).uuid,i.normalMapType=this.normalMapType,i.normalScale=this.normalScale.toArray()),this.displacementMap&&this.displacementMap.isTexture&&(i.displacementMap=this.displacementMap.toJSON(e).uuid,i.displacementScale=this.displacementScale,i.displacementBias=this.displacementBias),this.roughnessMap&&this.roughnessMap.isTexture&&(i.roughnessMap=this.roughnessMap.toJSON(e).uuid),this.metalnessMap&&this.metalnessMap.isTexture&&(i.metalnessMap=this.metalnessMap.toJSON(e).uuid),this.emissiveMap&&this.emissiveMap.isTexture&&(i.emissiveMap=this.emissiveMap.toJSON(e).uuid),this.specularMap&&this.specularMap.isTexture&&(i.specularMap=this.specularMap.toJSON(e).uuid),this.specularIntensityMap&&this.specularIntensityMap.isTexture&&(i.specularIntensityMap=this.specularIntensityMap.toJSON(e).uuid),this.specularColorMap&&this.specularColorMap.isTexture&&(i.specularColorMap=this.specularColorMap.toJSON(e).uuid),this.envMap&&this.envMap.isTexture&&(i.envMap=this.envMap.toJSON(e).uuid,this.combine!==void 0&&(i.combine=this.combine)),this.envMapRotation!==void 0&&(i.envMapRotation=this.envMapRotation.toArray()),this.envMapIntensity!==void 0&&(i.envMapIntensity=this.envMapIntensity),this.reflectivity!==void 0&&(i.reflectivity=this.reflectivity),this.refractionRatio!==void 0&&(i.refractionRatio=this.refractionRatio),this.gradientMap&&this.gradientMap.isTexture&&(i.gradientMap=this.gradientMap.toJSON(e).uuid),this.transmission!==void 0&&(i.transmission=this.transmission),this.transmissionMap&&this.transmissionMap.isTexture&&(i.transmissionMap=this.transmissionMap.toJSON(e).uuid),this.thickness!==void 0&&(i.thickness=this.thickness),this.thicknessMap&&this.thicknessMap.isTexture&&(i.thicknessMap=this.thicknessMap.toJSON(e).uuid),this.attenuationDistance!==void 0&&this.attenuationDistance!==1/0&&(i.attenuationDistance=this.attenuationDistance),this.attenuationColor!==void 0&&(i.attenuationColor=this.attenuationColor.getHex()),this.size!==void 0&&(i.size=this.size),this.shadowSide!==null&&(i.shadowSide=this.shadowSide),this.sizeAttenuation!==void 0&&(i.sizeAttenuation=this.sizeAttenuation),this.blending!==qn&&(i.blending=this.blending),this.side!==ki&&(i.side=this.side),this.vertexColors===!0&&(i.vertexColors=!0),this.opacity<1&&(i.opacity=this.opacity),this.transparent===!0&&(i.transparent=!0),this.blendSrc!==Ka&&(i.blendSrc=this.blendSrc),this.blendDst!==ja&&(i.blendDst=this.blendDst),this.blendEquation!==pn&&(i.blendEquation=this.blendEquation),this.blendSrcAlpha!==null&&(i.blendSrcAlpha=this.blendSrcAlpha),this.blendDstAlpha!==null&&(i.blendDstAlpha=this.blendDstAlpha),this.blendEquationAlpha!==null&&(i.blendEquationAlpha=this.blendEquationAlpha),this.blendColor&&this.blendColor.isColor&&(i.blendColor=this.blendColor.getHex()),this.blendAlpha!==0&&(i.blendAlpha=this.blendAlpha),this.depthFunc!==vn&&(i.depthFunc=this.depthFunc),this.depthTest===!1&&(i.depthTest=this.depthTest),this.depthWrite===!1&&(i.depthWrite=this.depthWrite),this.colorWrite===!1&&(i.colorWrite=this.colorWrite),this.stencilWriteMask!==255&&(i.stencilWriteMask=this.stencilWriteMask),this.stencilFunc!==Ul&&(i.stencilFunc=this.stencilFunc),this.stencilRef!==0&&(i.stencilRef=this.stencilRef),this.stencilFuncMask!==255&&(i.stencilFuncMask=this.stencilFuncMask),this.stencilFail!==bn&&(i.stencilFail=this.stencilFail),this.stencilZFail!==bn&&(i.stencilZFail=this.stencilZFail),this.stencilZPass!==bn&&(i.stencilZPass=this.stencilZPass),this.stencilWrite===!0&&(i.stencilWrite=this.stencilWrite),this.rotation!==void 0&&this.rotation!==0&&(i.rotation=this.rotation),this.polygonOffset===!0&&(i.polygonOffset=!0),this.polygonOffsetFactor!==0&&(i.polygonOffsetFactor=this.polygonOffsetFactor),this.polygonOffsetUnits!==0&&(i.polygonOffsetUnits=this.polygonOffsetUnits),this.linewidth!==void 0&&this.linewidth!==1&&(i.linewidth=this.linewidth),this.dashSize!==void 0&&(i.dashSize=this.dashSize),this.gapSize!==void 0&&(i.gapSize=this.gapSize),this.scale!==void 0&&(i.scale=this.scale),this.dithering===!0&&(i.dithering=!0),this.alphaTest>0&&(i.alphaTest=this.alphaTest),this.alphaHash===!0&&(i.alphaHash=!0),this.alphaToCoverage===!0&&(i.alphaToCoverage=!0),this.premultipliedAlpha===!0&&(i.premultipliedAlpha=!0),this.forceSinglePass===!0&&(i.forceSinglePass=!0),this.wireframe===!0&&(i.wireframe=!0),this.wireframeLinewidth>1&&(i.wireframeLinewidth=this.wireframeLinewidth),this.wireframeLinecap!=="round"&&(i.wireframeLinecap=this.wireframeLinecap),this.wireframeLinejoin!=="round"&&(i.wireframeLinejoin=this.wireframeLinejoin),this.flatShading===!0&&(i.flatShading=!0),this.visible===!1&&(i.visible=!1),this.toneMapped===!1&&(i.toneMapped=!1),this.fog===!1&&(i.fog=!1),Object.keys(this.userData).length>0&&(i.userData=this.userData);function n(s){const a=[];for(const o in s){const l=s[o];delete l.metadata,a.push(l)}return a}if(t){const s=n(e.textures),a=n(e.images);s.length>0&&(i.textures=s),a.length>0&&(i.images=a)}return i}clone(){return new this.constructor().copy(this)}copy(e){this.name=e.name,this.blending=e.blending,this.side=e.side,this.vertexColors=e.vertexColors,this.opacity=e.opacity,this.transparent=e.transparent,this.blendSrc=e.blendSrc,this.blendDst=e.blendDst,this.blendEquation=e.blendEquation,this.blendSrcAlpha=e.blendSrcAlpha,this.blendDstAlpha=e.blendDstAlpha,this.blendEquationAlpha=e.blendEquationAlpha,this.blendColor.copy(e.blendColor),this.blendAlpha=e.blendAlpha,this.depthFunc=e.depthFunc,this.depthTest=e.depthTest,this.depthWrite=e.depthWrite,this.stencilWriteMask=e.stencilWriteMask,this.stencilFunc=e.stencilFunc,this.stencilRef=e.stencilRef,this.stencilFuncMask=e.stencilFuncMask,this.stencilFail=e.stencilFail,this.stencilZFail=e.stencilZFail,this.stencilZPass=e.stencilZPass,this.stencilWrite=e.stencilWrite;const t=e.clippingPlanes;let i=null;if(t!==null){const n=t.length;i=new Array(n);for(let s=0;s!==n;++s)i[s]=t[s].clone()}return this.clippingPlanes=i,this.clipIntersection=e.clipIntersection,this.clipShadows=e.clipShadows,this.shadowSide=e.shadowSide,this.colorWrite=e.colorWrite,this.precision=e.precision,this.polygonOffset=e.polygonOffset,this.polygonOffsetFactor=e.polygonOffsetFactor,this.polygonOffsetUnits=e.polygonOffsetUnits,this.dithering=e.dithering,this.alphaTest=e.alphaTest,this.alphaHash=e.alphaHash,this.alphaToCoverage=e.alphaToCoverage,this.premultipliedAlpha=e.premultipliedAlpha,this.forceSinglePass=e.forceSinglePass,this.visible=e.visible,this.toneMapped=e.toneMapped,this.userData=JSON.parse(JSON.stringify(e.userData)),this}dispose(){this.dispatchEvent({type:"dispose"})}set needsUpdate(e){e===!0&&this.version++}onBuild(){console.warn("Material: onBuild() has been removed.")}}class Ut extends mi{static get type(){return"MeshBasicMaterial"}constructor(e){super(),this.isMeshBasicMaterial=!0,this.color=new ge(16777215),this.map=null,this.lightMap=null,this.lightMapIntensity=1,this.aoMap=null,this.aoMapIntensity=1,this.specularMap=null,this.alphaMap=null,this.envMap=null,this.envMapRotation=new oi,this.combine=_h,this.reflectivity=1,this.refractionRatio=.98,this.wireframe=!1,this.wireframeLinewidth=1,this.wireframeLinecap="round",this.wireframeLinejoin="round",this.fog=!0,this.setValues(e)}copy(e){return super.copy(e),this.color.copy(e.color),this.map=e.map,this.lightMap=e.lightMap,this.lightMapIntensity=e.lightMapIntensity,this.aoMap=e.aoMap,this.aoMapIntensity=e.aoMapIntensity,this.specularMap=e.specularMap,this.alphaMap=e.alphaMap,this.envMap=e.envMap,this.envMapRotation.copy(e.envMapRotation),this.combine=e.combine,this.reflectivity=e.reflectivity,this.refractionRatio=e.refractionRatio,this.wireframe=e.wireframe,this.wireframeLinewidth=e.wireframeLinewidth,this.wireframeLinecap=e.wireframeLinecap,this.wireframeLinejoin=e.wireframeLinejoin,this.fog=e.fog,this}}const St=new y,ar=new Q;class Mt{constructor(e,t,i=!1){if(Array.isArray(e))throw new TypeError("THREE.BufferAttribute: array should be a Typed Array.");this.isBufferAttribute=!0,this.name="",this.array=e,this.itemSize=t,this.count=e!==void 0?e.length/t:0,this.normalized=i,this.usage=No,this.updateRanges=[],this.gpuType=pi,this.version=0}onUploadCallback(){}set needsUpdate(e){e===!0&&this.version++}setUsage(e){return this.usage=e,this}addUpdateRange(e,t){this.updateRanges.push({start:e,count:t})}clearUpdateRanges(){this.updateRanges.length=0}copy(e){return this.name=e.name,this.array=new e.array.constructor(e.array),this.itemSize=e.itemSize,this.count=e.count,this.normalized=e.normalized,this.usage=e.usage,this.gpuType=e.gpuType,this}copyAt(e,t,i){e*=this.itemSize,i*=t.itemSize;for(let n=0,s=this.itemSize;n<s;n++)this.array[e+n]=t.array[i+n];return this}copyArray(e){return this.array.set(e),this}applyMatrix3(e){if(this.itemSize===2)for(let t=0,i=this.count;t<i;t++)ar.fromBufferAttribute(this,t),ar.applyMatrix3(e),this.setXY(t,ar.x,ar.y);else if(this.itemSize===3)for(let t=0,i=this.count;t<i;t++)St.fromBufferAttribute(this,t),St.applyMatrix3(e),this.setXYZ(t,St.x,St.y,St.z);return this}applyMatrix4(e){for(let t=0,i=this.count;t<i;t++)St.fromBufferAttribute(this,t),St.applyMatrix4(e),this.setXYZ(t,St.x,St.y,St.z);return this}applyNormalMatrix(e){for(let t=0,i=this.count;t<i;t++)St.fromBufferAttribute(this,t),St.applyNormalMatrix(e),this.setXYZ(t,St.x,St.y,St.z);return this}transformDirection(e){for(let t=0,i=this.count;t<i;t++)St.fromBufferAttribute(this,t),St.transformDirection(e),this.setXYZ(t,St.x,St.y,St.z);return this}set(e,t=0){return this.array.set(e,t),this}getComponent(e,t){let i=this.array[e*this.itemSize+t];return this.normalized&&(i=fi(i,this.array)),i}setComponent(e,t,i){return this.normalized&&(i=ot(i,this.array)),this.array[e*this.itemSize+t]=i,this}getX(e){let t=this.array[e*this.itemSize];return this.normalized&&(t=fi(t,this.array)),t}setX(e,t){return this.normalized&&(t=ot(t,this.array)),this.array[e*this.itemSize]=t,this}getY(e){let t=this.array[e*this.itemSize+1];return this.normalized&&(t=fi(t,this.array)),t}setY(e,t){return this.normalized&&(t=ot(t,this.array)),this.array[e*this.itemSize+1]=t,this}getZ(e){let t=this.array[e*this.itemSize+2];return this.normalized&&(t=fi(t,this.array)),t}setZ(e,t){return this.normalized&&(t=ot(t,this.array)),this.array[e*this.itemSize+2]=t,this}getW(e){let t=this.array[e*this.itemSize+3];return this.normalized&&(t=fi(t,this.array)),t}setW(e,t){return this.normalized&&(t=ot(t,this.array)),this.array[e*this.itemSize+3]=t,this}setXY(e,t,i){return e*=this.itemSize,this.normalized&&(t=ot(t,this.array),i=ot(i,this.array)),this.array[e+0]=t,this.array[e+1]=i,this}setXYZ(e,t,i,n){return e*=this.itemSize,this.normalized&&(t=ot(t,this.array),i=ot(i,this.array),n=ot(n,this.array)),this.array[e+0]=t,this.array[e+1]=i,this.array[e+2]=n,this}setXYZW(e,t,i,n,s){return e*=this.itemSize,this.normalized&&(t=ot(t,this.array),i=ot(i,this.array),n=ot(n,this.array),s=ot(s,this.array)),this.array[e+0]=t,this.array[e+1]=i,this.array[e+2]=n,this.array[e+3]=s,this}onUpload(e){return this.onUploadCallback=e,this}clone(){return new this.constructor(this.array,this.itemSize).copy(this)}toJSON(){const e={itemSize:this.itemSize,type:this.array.constructor.name,array:Array.from(this.array),normalized:this.normalized};return this.name!==""&&(e.name=this.name),this.usage!==No&&(e.usage=this.usage),e}}class Xh extends Mt{constructor(e,t,i){super(new Uint16Array(e),t,i)}}class Yh extends Mt{constructor(e,t,i){super(new Uint32Array(e),t,i)}}class et extends Mt{constructor(e,t,i){super(new Float32Array(e),t,i)}}let $d=0;const ei=new Oe,Aa=new ft,Nn=new y,jt=new Gi,ys=new Gi,Ct=new y;class vt extends yn{constructor(){super(),this.isBufferGeometry=!0,Object.defineProperty(this,"id",{value:$d++}),this.uuid=ai(),this.name="",this.type="BufferGeometry",this.index=null,this.indirect=null,this.attributes={},this.morphAttributes={},this.morphTargetsRelative=!1,this.groups=[],this.boundingBox=null,this.boundingSphere=null,this.drawRange={start:0,count:1/0},this.userData={}}getIndex(){return this.index}setIndex(e){return Array.isArray(e)?this.index=new(Gh(e)?Yh:Xh)(e,1):this.index=e,this}setIndirect(e){return this.indirect=e,this}getIndirect(){return this.indirect}getAttribute(e){return this.attributes[e]}setAttribute(e,t){return this.attributes[e]=t,this}deleteAttribute(e){return delete this.attributes[e],this}hasAttribute(e){return this.attributes[e]!==void 0}addGroup(e,t,i=0){this.groups.push({start:e,count:t,materialIndex:i})}clearGroups(){this.groups=[]}setDrawRange(e,t){this.drawRange.start=e,this.drawRange.count=t}applyMatrix4(e){const t=this.attributes.position;t!==void 0&&(t.applyMatrix4(e),t.needsUpdate=!0);const i=this.attributes.normal;if(i!==void 0){const s=new We().getNormalMatrix(e);i.applyNormalMatrix(s),i.needsUpdate=!0}const n=this.attributes.tangent;return n!==void 0&&(n.transformDirection(e),n.needsUpdate=!0),this.boundingBox!==null&&this.computeBoundingBox(),this.boundingSphere!==null&&this.computeBoundingSphere(),this}applyQuaternion(e){return ei.makeRotationFromQuaternion(e),this.applyMatrix4(ei),this}rotateX(e){return ei.makeRotationX(e),this.applyMatrix4(ei),this}rotateY(e){return ei.makeRotationY(e),this.applyMatrix4(ei),this}rotateZ(e){return ei.makeRotationZ(e),this.applyMatrix4(ei),this}translate(e,t,i){return ei.makeTranslation(e,t,i),this.applyMatrix4(ei),this}scale(e,t,i){return ei.makeScale(e,t,i),this.applyMatrix4(ei),this}lookAt(e){return Aa.lookAt(e),Aa.updateMatrix(),this.applyMatrix4(Aa.matrix),this}center(){return this.computeBoundingBox(),this.boundingBox.getCenter(Nn).negate(),this.translate(Nn.x,Nn.y,Nn.z),this}setFromPoints(e){const t=this.getAttribute("position");if(t===void 0){const i=[];for(let n=0,s=e.length;n<s;n++){const a=e[n];i.push(a.x,a.y,a.z||0)}this.setAttribute("position",new et(i,3))}else{for(let i=0,n=t.count;i<n;i++){const s=e[i];t.setXYZ(i,s.x,s.y,s.z||0)}e.length>t.count&&console.warn("THREE.BufferGeometry: Buffer size too small for points data. Use .dispose() and create a new geometry."),t.needsUpdate=!0}return this}computeBoundingBox(){this.boundingBox===null&&(this.boundingBox=new Gi);const e=this.attributes.position,t=this.morphAttributes.position;if(e&&e.isGLBufferAttribute){console.error("THREE.BufferGeometry.computeBoundingBox(): GLBufferAttribute requires a manual bounding box.",this),this.boundingBox.set(new y(-1/0,-1/0,-1/0),new y(1/0,1/0,1/0));return}if(e!==void 0){if(this.boundingBox.setFromBufferAttribute(e),t)for(let i=0,n=t.length;i<n;i++){const s=t[i];jt.setFromBufferAttribute(s),this.morphTargetsRelative?(Ct.addVectors(this.boundingBox.min,jt.min),this.boundingBox.expandByPoint(Ct),Ct.addVectors(this.boundingBox.max,jt.max),this.boundingBox.expandByPoint(Ct)):(this.boundingBox.expandByPoint(jt.min),this.boundingBox.expandByPoint(jt.max))}}else this.boundingBox.makeEmpty();(isNaN(this.boundingBox.min.x)||isNaN(this.boundingBox.min.y)||isNaN(this.boundingBox.min.z))&&console.error('THREE.BufferGeometry.computeBoundingBox(): Computed min/max have NaN values. The "position" attribute is likely to have NaN values.',this)}computeBoundingSphere(){this.boundingSphere===null&&(this.boundingSphere=new Mi);const e=this.attributes.position,t=this.morphAttributes.position;if(e&&e.isGLBufferAttribute){console.error("THREE.BufferGeometry.computeBoundingSphere(): GLBufferAttribute requires a manual bounding sphere.",this),this.boundingSphere.set(new y,1/0);return}if(e){const i=this.boundingSphere.center;if(jt.setFromBufferAttribute(e),t)for(let s=0,a=t.length;s<a;s++){const o=t[s];ys.setFromBufferAttribute(o),this.morphTargetsRelative?(Ct.addVectors(jt.min,ys.min),jt.expandByPoint(Ct),Ct.addVectors(jt.max,ys.max),jt.expandByPoint(Ct)):(jt.expandByPoint(ys.min),jt.expandByPoint(ys.max))}jt.getCenter(i);let n=0;for(let s=0,a=e.count;s<a;s++)Ct.fromBufferAttribute(e,s),n=Math.max(n,i.distanceToSquared(Ct));if(t)for(let s=0,a=t.length;s<a;s++){const o=t[s],l=this.morphTargetsRelative;for(let c=0,h=o.count;c<h;c++)Ct.fromBufferAttribute(o,c),l&&(Nn.fromBufferAttribute(e,c),Ct.add(Nn)),n=Math.max(n,i.distanceToSquared(Ct))}this.boundingSphere.radius=Math.sqrt(n),isNaN(this.boundingSphere.radius)&&console.error('THREE.BufferGeometry.computeBoundingSphere(): Computed radius is NaN. The "position" attribute is likely to have NaN values.',this)}}computeTangents(){const e=this.index,t=this.attributes;if(e===null||t.position===void 0||t.normal===void 0||t.uv===void 0){console.error("THREE.BufferGeometry: .computeTangents() failed. Missing required attributes (index, position, normal or uv)");return}const i=t.position,n=t.normal,s=t.uv;this.hasAttribute("tangent")===!1&&this.setAttribute("tangent",new Mt(new Float32Array(4*i.count),4));const a=this.getAttribute("tangent"),o=[],l=[];for(let L=0;L<i.count;L++)o[L]=new y,l[L]=new y;const c=new y,h=new y,d=new y,u=new Q,f=new Q,g=new Q,v=new y,m=new y;function p(L,_,b){c.fromBufferAttribute(i,L),h.fromBufferAttribute(i,_),d.fromBufferAttribute(i,b),u.fromBufferAttribute(s,L),f.fromBufferAttribute(s,_),g.fromBufferAttribute(s,b),h.sub(c),d.sub(c),f.sub(u),g.sub(u);const P=1/(f.x*g.y-g.x*f.y);isFinite(P)&&(v.copy(h).multiplyScalar(g.y).addScaledVector(d,-f.y).multiplyScalar(P),m.copy(d).multiplyScalar(f.x).addScaledVector(h,-g.x).multiplyScalar(P),o[L].add(v),o[_].add(v),o[b].add(v),l[L].add(m),l[_].add(m),l[b].add(m))}let w=this.groups;w.length===0&&(w=[{start:0,count:e.count}]);for(let L=0,_=w.length;L<_;++L){const b=w[L],P=b.start,D=b.count;for(let k=P,Y=P+D;k<Y;k+=3)p(e.getX(k+0),e.getX(k+1),e.getX(k+2))}const M=new y,x=new y,R=new y,E=new y;function C(L){R.fromBufferAttribute(n,L),E.copy(R);const _=o[L];M.copy(_),M.sub(R.multiplyScalar(R.dot(_))).normalize(),x.crossVectors(E,_);const P=x.dot(l[L])<0?-1:1;a.setXYZW(L,M.x,M.y,M.z,P)}for(let L=0,_=w.length;L<_;++L){const b=w[L],P=b.start,D=b.count;for(let k=P,Y=P+D;k<Y;k+=3)C(e.getX(k+0)),C(e.getX(k+1)),C(e.getX(k+2))}}computeVertexNormals(){const e=this.index,t=this.getAttribute("position");if(t!==void 0){let i=this.getAttribute("normal");if(i===void 0)i=new Mt(new Float32Array(t.count*3),3),this.setAttribute("normal",i);else for(let u=0,f=i.count;u<f;u++)i.setXYZ(u,0,0,0);const n=new y,s=new y,a=new y,o=new y,l=new y,c=new y,h=new y,d=new y;if(e)for(let u=0,f=e.count;u<f;u+=3){const g=e.getX(u+0),v=e.getX(u+1),m=e.getX(u+2);n.fromBufferAttribute(t,g),s.fromBufferAttribute(t,v),a.fromBufferAttribute(t,m),h.subVectors(a,s),d.subVectors(n,s),h.cross(d),o.fromBufferAttribute(i,g),l.fromBufferAttribute(i,v),c.fromBufferAttribute(i,m),o.add(h),l.add(h),c.add(h),i.setXYZ(g,o.x,o.y,o.z),i.setXYZ(v,l.x,l.y,l.z),i.setXYZ(m,c.x,c.y,c.z)}else for(let u=0,f=t.count;u<f;u+=3)n.fromBufferAttribute(t,u+0),s.fromBufferAttribute(t,u+1),a.fromBufferAttribute(t,u+2),h.subVectors(a,s),d.subVectors(n,s),h.cross(d),i.setXYZ(u+0,h.x,h.y,h.z),i.setXYZ(u+1,h.x,h.y,h.z),i.setXYZ(u+2,h.x,h.y,h.z);this.normalizeNormals(),i.needsUpdate=!0}}normalizeNormals(){const e=this.attributes.normal;for(let t=0,i=e.count;t<i;t++)Ct.fromBufferAttribute(e,t),Ct.normalize(),e.setXYZ(t,Ct.x,Ct.y,Ct.z)}toNonIndexed(){function e(o,l){const c=o.array,h=o.itemSize,d=o.normalized,u=new c.constructor(l.length*h);let f=0,g=0;for(let v=0,m=l.length;v<m;v++){o.isInterleavedBufferAttribute?f=l[v]*o.data.stride+o.offset:f=l[v]*h;for(let p=0;p<h;p++)u[g++]=c[f++]}return new Mt(u,h,d)}if(this.index===null)return console.warn("THREE.BufferGeometry.toNonIndexed(): BufferGeometry is already non-indexed."),this;const t=new vt,i=this.index.array,n=this.attributes;for(const o in n){const l=n[o],c=e(l,i);t.setAttribute(o,c)}const s=this.morphAttributes;for(const o in s){const l=[],c=s[o];for(let h=0,d=c.length;h<d;h++){const u=c[h],f=e(u,i);l.push(f)}t.morphAttributes[o]=l}t.morphTargetsRelative=this.morphTargetsRelative;const a=this.groups;for(let o=0,l=a.length;o<l;o++){const c=a[o];t.addGroup(c.start,c.count,c.materialIndex)}return t}toJSON(){const e={metadata:{version:4.6,type:"BufferGeometry",generator:"BufferGeometry.toJSON"}};if(e.uuid=this.uuid,e.type=this.type,this.name!==""&&(e.name=this.name),Object.keys(this.userData).length>0&&(e.userData=this.userData),this.parameters!==void 0){const l=this.parameters;for(const c in l)l[c]!==void 0&&(e[c]=l[c]);return e}e.data={attributes:{}};const t=this.index;t!==null&&(e.data.index={type:t.array.constructor.name,array:Array.prototype.slice.call(t.array)});const i=this.attributes;for(const l in i){const c=i[l];e.data.attributes[l]=c.toJSON(e.data)}const n={};let s=!1;for(const l in this.morphAttributes){const c=this.morphAttributes[l],h=[];for(let d=0,u=c.length;d<u;d++){const f=c[d];h.push(f.toJSON(e.data))}h.length>0&&(n[l]=h,s=!0)}s&&(e.data.morphAttributes=n,e.data.morphTargetsRelative=this.morphTargetsRelative);const a=this.groups;a.length>0&&(e.data.groups=JSON.parse(JSON.stringify(a)));const o=this.boundingSphere;return o!==null&&(e.data.boundingSphere={center:o.center.toArray(),radius:o.radius}),e}clone(){return new this.constructor().copy(this)}copy(e){this.index=null,this.attributes={},this.morphAttributes={},this.groups=[],this.boundingBox=null,this.boundingSphere=null;const t={};this.name=e.name;const i=e.index;i!==null&&this.setIndex(i.clone(t));const n=e.attributes;for(const c in n){const h=n[c];this.setAttribute(c,h.clone(t))}const s=e.morphAttributes;for(const c in s){const h=[],d=s[c];for(let u=0,f=d.length;u<f;u++)h.push(d[u].clone(t));this.morphAttributes[c]=h}this.morphTargetsRelative=e.morphTargetsRelative;const a=e.groups;for(let c=0,h=a.length;c<h;c++){const d=a[c];this.addGroup(d.start,d.count,d.materialIndex)}const o=e.boundingBox;o!==null&&(this.boundingBox=o.clone());const l=e.boundingSphere;return l!==null&&(this.boundingSphere=l.clone()),this.drawRange.start=e.drawRange.start,this.drawRange.count=e.drawRange.count,this.userData=e.userData,this}dispose(){this.dispatchEvent({type:"dispose"})}}const $l=new Oe,on=new qs,or=new Mi,ec=new y,lr=new y,cr=new y,hr=new y,Ea=new y,ur=new y,tc=new y,dr=new y;class Fe extends ft{constructor(e=new vt,t=new Ut){super(),this.isMesh=!0,this.type="Mesh",this.geometry=e,this.material=t,this.updateMorphTargets()}copy(e,t){return super.copy(e,t),e.morphTargetInfluences!==void 0&&(this.morphTargetInfluences=e.morphTargetInfluences.slice()),e.morphTargetDictionary!==void 0&&(this.morphTargetDictionary=Object.assign({},e.morphTargetDictionary)),this.material=Array.isArray(e.material)?e.material.slice():e.material,this.geometry=e.geometry,this}updateMorphTargets(){const t=this.geometry.morphAttributes,i=Object.keys(t);if(i.length>0){const n=t[i[0]];if(n!==void 0){this.morphTargetInfluences=[],this.morphTargetDictionary={};for(let s=0,a=n.length;s<a;s++){const o=n[s].name||String(s);this.morphTargetInfluences.push(0),this.morphTargetDictionary[o]=s}}}}getVertexPosition(e,t){const i=this.geometry,n=i.attributes.position,s=i.morphAttributes.position,a=i.morphTargetsRelative;t.fromBufferAttribute(n,e);const o=this.morphTargetInfluences;if(s&&o){ur.set(0,0,0);for(let l=0,c=s.length;l<c;l++){const h=o[l],d=s[l];h!==0&&(Ea.fromBufferAttribute(d,e),a?ur.addScaledVector(Ea,h):ur.addScaledVector(Ea.sub(t),h))}t.add(ur)}return t}raycast(e,t){const i=this.geometry,n=this.material,s=this.matrixWorld;n!==void 0&&(i.boundingSphere===null&&i.computeBoundingSphere(),or.copy(i.boundingSphere),or.applyMatrix4(s),on.copy(e.ray).recast(e.near),!(or.containsPoint(on.origin)===!1&&(on.intersectSphere(or,ec)===null||on.origin.distanceToSquared(ec)>(e.far-e.near)**2))&&($l.copy(s).invert(),on.copy(e.ray).applyMatrix4($l),!(i.boundingBox!==null&&on.intersectsBox(i.boundingBox)===!1)&&this._computeIntersections(e,t,on)))}_computeIntersections(e,t,i){let n;const s=this.geometry,a=this.material,o=s.index,l=s.attributes.position,c=s.attributes.uv,h=s.attributes.uv1,d=s.attributes.normal,u=s.groups,f=s.drawRange;if(o!==null)if(Array.isArray(a))for(let g=0,v=u.length;g<v;g++){const m=u[g],p=a[m.materialIndex],w=Math.max(m.start,f.start),M=Math.min(o.count,Math.min(m.start+m.count,f.start+f.count));for(let x=w,R=M;x<R;x+=3){const E=o.getX(x),C=o.getX(x+1),L=o.getX(x+2);n=fr(this,p,e,i,c,h,d,E,C,L),n&&(n.faceIndex=Math.floor(x/3),n.face.materialIndex=m.materialIndex,t.push(n))}}else{const g=Math.max(0,f.start),v=Math.min(o.count,f.start+f.count);for(let m=g,p=v;m<p;m+=3){const w=o.getX(m),M=o.getX(m+1),x=o.getX(m+2);n=fr(this,a,e,i,c,h,d,w,M,x),n&&(n.faceIndex=Math.floor(m/3),t.push(n))}}else if(l!==void 0)if(Array.isArray(a))for(let g=0,v=u.length;g<v;g++){const m=u[g],p=a[m.materialIndex],w=Math.max(m.start,f.start),M=Math.min(l.count,Math.min(m.start+m.count,f.start+f.count));for(let x=w,R=M;x<R;x+=3){const E=x,C=x+1,L=x+2;n=fr(this,p,e,i,c,h,d,E,C,L),n&&(n.faceIndex=Math.floor(x/3),n.face.materialIndex=m.materialIndex,t.push(n))}}else{const g=Math.max(0,f.start),v=Math.min(l.count,f.start+f.count);for(let m=g,p=v;m<p;m+=3){const w=m,M=m+1,x=m+2;n=fr(this,a,e,i,c,h,d,w,M,x),n&&(n.faceIndex=Math.floor(m/3),t.push(n))}}}}function ef(r,e,t,i,n,s,a,o){let l;if(e.side===Ft?l=i.intersectTriangle(a,s,n,!0,o):l=i.intersectTriangle(n,s,a,e.side===ki,o),l===null)return null;dr.copy(o),dr.applyMatrix4(r.matrixWorld);const c=t.ray.origin.distanceTo(dr);return c<t.near||c>t.far?null:{distance:c,point:dr.clone(),object:r}}function fr(r,e,t,i,n,s,a,o,l,c){r.getVertexPosition(o,lr),r.getVertexPosition(l,cr),r.getVertexPosition(c,hr);const h=ef(r,e,t,i,lr,cr,hr,tc);if(h){const d=new y;ni.getBarycoord(tc,lr,cr,hr,d),n&&(h.uv=ni.getInterpolatedAttribute(n,o,l,c,d,new Q)),s&&(h.uv1=ni.getInterpolatedAttribute(s,o,l,c,d,new Q)),a&&(h.normal=ni.getInterpolatedAttribute(a,o,l,c,d,new y),h.normal.dot(i.direction)>0&&h.normal.multiplyScalar(-1));const u={a:o,b:l,c,normal:new y,materialIndex:0};ni.getNormal(lr,cr,hr,u.normal),h.face=u,h.barycoord=d}return h}class Mn extends vt{constructor(e=1,t=1,i=1,n=1,s=1,a=1){super(),this.type="BoxGeometry",this.parameters={width:e,height:t,depth:i,widthSegments:n,heightSegments:s,depthSegments:a};const o=this;n=Math.floor(n),s=Math.floor(s),a=Math.floor(a);const l=[],c=[],h=[],d=[];let u=0,f=0;g("z","y","x",-1,-1,i,t,e,a,s,0),g("z","y","x",1,-1,i,t,-e,a,s,1),g("x","z","y",1,1,e,i,t,n,a,2),g("x","z","y",1,-1,e,i,-t,n,a,3),g("x","y","z",1,-1,e,t,i,n,s,4),g("x","y","z",-1,-1,e,t,-i,n,s,5),this.setIndex(l),this.setAttribute("position",new et(c,3)),this.setAttribute("normal",new et(h,3)),this.setAttribute("uv",new et(d,2));function g(v,m,p,w,M,x,R,E,C,L,_){const b=x/C,P=R/L,D=x/2,k=R/2,Y=E/2,j=C+1,X=L+1;let ie=0,V=0;const he=new y;for(let xe=0;xe<X;xe++){const be=xe*P-k;for(let He=0;He<j;He++){const Je=He*b-D;he[v]=Je*w,he[m]=be*M,he[p]=Y,c.push(he.x,he.y,he.z),he[v]=0,he[m]=0,he[p]=E>0?1:-1,h.push(he.x,he.y,he.z),d.push(He/C),d.push(1-xe/L),ie+=1}}for(let xe=0;xe<L;xe++)for(let be=0;be<C;be++){const He=u+be+j*xe,Je=u+be+j*(xe+1),J=u+(be+1)+j*(xe+1),ae=u+(be+1)+j*xe;l.push(He,Je,ae),l.push(Je,J,ae),V+=6}o.addGroup(f,V,_),f+=V,u+=ie}}copy(e){return super.copy(e),this.parameters=Object.assign({},e.parameters),this}static fromJSON(e){return new Mn(e.width,e.height,e.depth,e.widthSegments,e.heightSegments,e.depthSegments)}}function ss(r){const e={};for(const t in r){e[t]={};for(const i in r[t]){const n=r[t][i];n&&(n.isColor||n.isMatrix3||n.isMatrix4||n.isVector2||n.isVector3||n.isVector4||n.isTexture||n.isQuaternion)?n.isRenderTargetTexture?(console.warn("UniformsUtils: Textures of render targets cannot be cloned via cloneUniforms() or mergeUniforms()."),e[t][i]=null):e[t][i]=n.clone():Array.isArray(n)?e[t][i]=n.slice():e[t][i]=n}}return e}function Ot(r){const e={};for(let t=0;t<r.length;t++){const i=ss(r[t]);for(const n in i)e[n]=i[n]}return e}function tf(r){const e=[];for(let t=0;t<r.length;t++)e.push(r[t].clone());return e}function Zh(r){const e=r.getRenderTarget();return e===null?r.outputColorSpace:e.isXRRenderTarget===!0?e.texture.colorSpace:je.workingColorSpace}const yi={clone:ss,merge:Ot};var nf=`void main() {
	gl_Position = projectionMatrix * modelViewMatrix * vec4( position, 1.0 );
}`,sf=`void main() {
	gl_FragColor = vec4( 1.0, 0.0, 0.0, 1.0 );
}`;class gt extends mi{static get type(){return"ShaderMaterial"}constructor(e){super(),this.isShaderMaterial=!0,this.defines={},this.uniforms={},this.uniformsGroups=[],this.vertexShader=nf,this.fragmentShader=sf,this.linewidth=1,this.wireframe=!1,this.wireframeLinewidth=1,this.fog=!1,this.lights=!1,this.clipping=!1,this.forceSinglePass=!0,this.extensions={clipCullDistance:!1,multiDraw:!1},this.defaultAttributeValues={color:[1,1,1],uv:[0,0],uv1:[0,0]},this.index0AttributeName=void 0,this.uniformsNeedUpdate=!1,this.glslVersion=null,e!==void 0&&this.setValues(e)}copy(e){return super.copy(e),this.fragmentShader=e.fragmentShader,this.vertexShader=e.vertexShader,this.uniforms=ss(e.uniforms),this.uniformsGroups=tf(e.uniformsGroups),this.defines=Object.assign({},e.defines),this.wireframe=e.wireframe,this.wireframeLinewidth=e.wireframeLinewidth,this.fog=e.fog,this.lights=e.lights,this.clipping=e.clipping,this.extensions=Object.assign({},e.extensions),this.glslVersion=e.glslVersion,this}toJSON(e){const t=super.toJSON(e);t.glslVersion=this.glslVersion,t.uniforms={};for(const n in this.uniforms){const a=this.uniforms[n].value;a&&a.isTexture?t.uniforms[n]={type:"t",value:a.toJSON(e).uuid}:a&&a.isColor?t.uniforms[n]={type:"c",value:a.getHex()}:a&&a.isVector2?t.uniforms[n]={type:"v2",value:a.toArray()}:a&&a.isVector3?t.uniforms[n]={type:"v3",value:a.toArray()}:a&&a.isVector4?t.uniforms[n]={type:"v4",value:a.toArray()}:a&&a.isMatrix3?t.uniforms[n]={type:"m3",value:a.toArray()}:a&&a.isMatrix4?t.uniforms[n]={type:"m4",value:a.toArray()}:t.uniforms[n]={value:a}}Object.keys(this.defines).length>0&&(t.defines=this.defines),t.vertexShader=this.vertexShader,t.fragmentShader=this.fragmentShader,t.lights=this.lights,t.clipping=this.clipping;const i={};for(const n in this.extensions)this.extensions[n]===!0&&(i[n]=!0);return Object.keys(i).length>0&&(t.extensions=i),t}}class qh extends ft{constructor(){super(),this.isCamera=!0,this.type="Camera",this.matrixWorldInverse=new Oe,this.projectionMatrix=new Oe,this.projectionMatrixInverse=new Oe,this.coordinateSystem=Fi}copy(e,t){return super.copy(e,t),this.matrixWorldInverse.copy(e.matrixWorldInverse),this.projectionMatrix.copy(e.projectionMatrix),this.projectionMatrixInverse.copy(e.projectionMatrixInverse),this.coordinateSystem=e.coordinateSystem,this}getWorldDirection(e){return super.getWorldDirection(e).negate()}updateMatrixWorld(e){super.updateMatrixWorld(e),this.matrixWorldInverse.copy(this.matrixWorld).invert()}updateWorldMatrix(e,t){super.updateWorldMatrix(e,t),this.matrixWorldInverse.copy(this.matrixWorld).invert()}clone(){return new this.constructor().copy(this)}}const Ki=new y,ic=new Q,nc=new Q;class kt extends qh{constructor(e=50,t=1,i=.1,n=2e3){super(),this.isPerspectiveCamera=!0,this.type="PerspectiveCamera",this.fov=e,this.zoom=1,this.near=i,this.far=n,this.focus=10,this.aspect=t,this.view=null,this.filmGauge=35,this.filmOffset=0,this.updateProjectionMatrix()}copy(e,t){return super.copy(e,t),this.fov=e.fov,this.zoom=e.zoom,this.near=e.near,this.far=e.far,this.focus=e.focus,this.aspect=e.aspect,this.view=e.view===null?null:Object.assign({},e.view),this.filmGauge=e.filmGauge,this.filmOffset=e.filmOffset,this}setFocalLength(e){const t=.5*this.getFilmHeight()/e;this.fov=ns*2*Math.atan(t),this.updateProjectionMatrix()}getFocalLength(){const e=Math.tan(Ds*.5*this.fov);return .5*this.getFilmHeight()/e}getEffectiveFOV(){return ns*2*Math.atan(Math.tan(Ds*.5*this.fov)/this.zoom)}getFilmWidth(){return this.filmGauge*Math.min(this.aspect,1)}getFilmHeight(){return this.filmGauge/Math.max(this.aspect,1)}getViewBounds(e,t,i){Ki.set(-1,-1,.5).applyMatrix4(this.projectionMatrixInverse),t.set(Ki.x,Ki.y).multiplyScalar(-e/Ki.z),Ki.set(1,1,.5).applyMatrix4(this.projectionMatrixInverse),i.set(Ki.x,Ki.y).multiplyScalar(-e/Ki.z)}getViewSize(e,t){return this.getViewBounds(e,ic,nc),t.subVectors(nc,ic)}setViewOffset(e,t,i,n,s,a){this.aspect=e/t,this.view===null&&(this.view={enabled:!0,fullWidth:1,fullHeight:1,offsetX:0,offsetY:0,width:1,height:1}),this.view.enabled=!0,this.view.fullWidth=e,this.view.fullHeight=t,this.view.offsetX=i,this.view.offsetY=n,this.view.width=s,this.view.height=a,this.updateProjectionMatrix()}clearViewOffset(){this.view!==null&&(this.view.enabled=!1),this.updateProjectionMatrix()}updateProjectionMatrix(){const e=this.near;let t=e*Math.tan(Ds*.5*this.fov)/this.zoom,i=2*t,n=this.aspect*i,s=-.5*n;const a=this.view;if(this.view!==null&&this.view.enabled){const l=a.fullWidth,c=a.fullHeight;s+=a.offsetX*n/l,t-=a.offsetY*i/c,n*=a.width/l,i*=a.height/c}const o=this.filmOffset;o!==0&&(s+=e*o/this.getFilmWidth()),this.projectionMatrix.makePerspective(s,s+n,t,t-i,e,this.far,this.coordinateSystem),this.projectionMatrixInverse.copy(this.projectionMatrix).invert()}toJSON(e){const t=super.toJSON(e);return t.object.fov=this.fov,t.object.zoom=this.zoom,t.object.near=this.near,t.object.far=this.far,t.object.focus=this.focus,t.object.aspect=this.aspect,this.view!==null&&(t.object.view=Object.assign({},this.view)),t.object.filmGauge=this.filmGauge,t.object.filmOffset=this.filmOffset,t}}const Un=-90,Fn=1;class rf extends ft{constructor(e,t,i){super(),this.type="CubeCamera",this.renderTarget=i,this.coordinateSystem=null,this.activeMipmapLevel=0;const n=new kt(Un,Fn,e,t);n.layers=this.layers,this.add(n);const s=new kt(Un,Fn,e,t);s.layers=this.layers,this.add(s);const a=new kt(Un,Fn,e,t);a.layers=this.layers,this.add(a);const o=new kt(Un,Fn,e,t);o.layers=this.layers,this.add(o);const l=new kt(Un,Fn,e,t);l.layers=this.layers,this.add(l);const c=new kt(Un,Fn,e,t);c.layers=this.layers,this.add(c)}updateCoordinateSystem(){const e=this.coordinateSystem,t=this.children.concat(),[i,n,s,a,o,l]=t;for(const c of t)this.remove(c);if(e===Fi)i.up.set(0,1,0),i.lookAt(1,0,0),n.up.set(0,1,0),n.lookAt(-1,0,0),s.up.set(0,0,-1),s.lookAt(0,1,0),a.up.set(0,0,1),a.lookAt(0,-1,0),o.up.set(0,1,0),o.lookAt(0,0,1),l.up.set(0,1,0),l.lookAt(0,0,-1);else if(e===Yr)i.up.set(0,-1,0),i.lookAt(-1,0,0),n.up.set(0,-1,0),n.lookAt(1,0,0),s.up.set(0,0,1),s.lookAt(0,1,0),a.up.set(0,0,-1),a.lookAt(0,-1,0),o.up.set(0,-1,0),o.lookAt(0,0,1),l.up.set(0,-1,0),l.lookAt(0,0,-1);else throw new Error("THREE.CubeCamera.updateCoordinateSystem(): Invalid coordinate system: "+e);for(const c of t)this.add(c),c.updateMatrixWorld()}update(e,t){this.parent===null&&this.updateMatrixWorld();const{renderTarget:i,activeMipmapLevel:n}=this;this.coordinateSystem!==e.coordinateSystem&&(this.coordinateSystem=e.coordinateSystem,this.updateCoordinateSystem());const[s,a,o,l,c,h]=this.children,d=e.getRenderTarget(),u=e.getActiveCubeFace(),f=e.getActiveMipmapLevel(),g=e.xr.enabled;e.xr.enabled=!1;const v=i.texture.generateMipmaps;i.texture.generateMipmaps=!1,e.setRenderTarget(i,0,n),e.render(t,s),e.setRenderTarget(i,1,n),e.render(t,a),e.setRenderTarget(i,2,n),e.render(t,o),e.setRenderTarget(i,3,n),e.render(t,l),e.setRenderTarget(i,4,n),e.render(t,c),i.texture.generateMipmaps=v,e.setRenderTarget(i,5,n),e.render(t,h),e.setRenderTarget(d,u,f),e.xr.enabled=g,i.texture.needsPMREMUpdate=!0}}class Kh extends wt{constructor(e,t,i,n,s,a,o,l,c,h){e=e!==void 0?e:[],t=t!==void 0?t:$n,super(e,t,i,n,s,a,o,l,c,h),this.isCubeTexture=!0,this.flipY=!1}get images(){return this.image}set images(e){this.image=e}}class af extends Zt{constructor(e=1,t={}){super(e,e,t),this.isWebGLCubeRenderTarget=!0;const i={width:e,height:e,depth:1},n=[i,i,i,i,i,i];this.texture=new Kh(n,t.mapping,t.wrapS,t.wrapT,t.magFilter,t.minFilter,t.format,t.type,t.anisotropy,t.colorSpace),this.texture.isRenderTargetTexture=!0,this.texture.generateMipmaps=t.generateMipmaps!==void 0?t.generateMipmaps:!1,this.texture.minFilter=t.minFilter!==void 0?t.minFilter:Yt}fromEquirectangularTexture(e,t){this.texture.type=t.type,this.texture.colorSpace=t.colorSpace,this.texture.generateMipmaps=t.generateMipmaps,this.texture.minFilter=t.minFilter,this.texture.magFilter=t.magFilter;const i={uniforms:{tEquirect:{value:null}},vertexShader:`

				varying vec3 vWorldDirection;

				vec3 transformDirection( in vec3 dir, in mat4 matrix ) {

					return normalize( ( matrix * vec4( dir, 0.0 ) ).xyz );

				}

				void main() {

					vWorldDirection = transformDirection( position, modelMatrix );

					#include <begin_vertex>
					#include <project_vertex>

				}
			`,fragmentShader:`

				uniform sampler2D tEquirect;

				varying vec3 vWorldDirection;

				#include <common>

				void main() {

					vec3 direction = normalize( vWorldDirection );

					vec2 sampleUV = equirectUv( direction );

					gl_FragColor = texture2D( tEquirect, sampleUV );

				}
			`},n=new Mn(5,5,5),s=new gt({name:"CubemapFromEquirect",uniforms:ss(i.uniforms),vertexShader:i.vertexShader,fragmentShader:i.fragmentShader,side:Ft,blending:Bi});s.uniforms.tEquirect.value=t;const a=new Fe(n,s),o=t.minFilter;return t.minFilter===Ui&&(t.minFilter=Yt),new rf(1,10,this).update(e,a),t.minFilter=o,a.geometry.dispose(),a.material.dispose(),this}clear(e,t,i,n){const s=e.getRenderTarget();for(let a=0;a<6;a++)e.setRenderTarget(this,a),e.clear(t,i,n);e.setRenderTarget(s)}}const Ca=new y,of=new y,lf=new We;class dn{constructor(e=new y(1,0,0),t=0){this.isPlane=!0,this.normal=e,this.constant=t}set(e,t){return this.normal.copy(e),this.constant=t,this}setComponents(e,t,i,n){return this.normal.set(e,t,i),this.constant=n,this}setFromNormalAndCoplanarPoint(e,t){return this.normal.copy(e),this.constant=-t.dot(this.normal),this}setFromCoplanarPoints(e,t,i){const n=Ca.subVectors(i,t).cross(of.subVectors(e,t)).normalize();return this.setFromNormalAndCoplanarPoint(n,e),this}copy(e){return this.normal.copy(e.normal),this.constant=e.constant,this}normalize(){const e=1/this.normal.length();return this.normal.multiplyScalar(e),this.constant*=e,this}negate(){return this.constant*=-1,this.normal.negate(),this}distanceToPoint(e){return this.normal.dot(e)+this.constant}distanceToSphere(e){return this.distanceToPoint(e.center)-e.radius}projectPoint(e,t){return t.copy(e).addScaledVector(this.normal,-this.distanceToPoint(e))}intersectLine(e,t){const i=e.delta(Ca),n=this.normal.dot(i);if(n===0)return this.distanceToPoint(e.start)===0?t.copy(e.start):null;const s=-(e.start.dot(this.normal)+this.constant)/n;return s<0||s>1?null:t.copy(e.start).addScaledVector(i,s)}intersectsLine(e){const t=this.distanceToPoint(e.start),i=this.distanceToPoint(e.end);return t<0&&i>0||i<0&&t>0}intersectsBox(e){return e.intersectsPlane(this)}intersectsSphere(e){return e.intersectsPlane(this)}coplanarPoint(e){return e.copy(this.normal).multiplyScalar(-this.constant)}applyMatrix4(e,t){const i=t||lf.getNormalMatrix(e),n=this.coplanarPoint(Ca).applyMatrix4(e),s=this.normal.applyMatrix3(i).normalize();return this.constant=-n.dot(s),this}translate(e){return this.constant-=e.dot(this.normal),this}equals(e){return e.normal.equals(this.normal)&&e.constant===this.constant}clone(){return new this.constructor().copy(this)}}const ln=new Mi,pr=new y;class ol{constructor(e=new dn,t=new dn,i=new dn,n=new dn,s=new dn,a=new dn){this.planes=[e,t,i,n,s,a]}set(e,t,i,n,s,a){const o=this.planes;return o[0].copy(e),o[1].copy(t),o[2].copy(i),o[3].copy(n),o[4].copy(s),o[5].copy(a),this}copy(e){const t=this.planes;for(let i=0;i<6;i++)t[i].copy(e.planes[i]);return this}setFromProjectionMatrix(e,t=Fi){const i=this.planes,n=e.elements,s=n[0],a=n[1],o=n[2],l=n[3],c=n[4],h=n[5],d=n[6],u=n[7],f=n[8],g=n[9],v=n[10],m=n[11],p=n[12],w=n[13],M=n[14],x=n[15];if(i[0].setComponents(l-s,u-c,m-f,x-p).normalize(),i[1].setComponents(l+s,u+c,m+f,x+p).normalize(),i[2].setComponents(l+a,u+h,m+g,x+w).normalize(),i[3].setComponents(l-a,u-h,m-g,x-w).normalize(),i[4].setComponents(l-o,u-d,m-v,x-M).normalize(),t===Fi)i[5].setComponents(l+o,u+d,m+v,x+M).normalize();else if(t===Yr)i[5].setComponents(o,d,v,M).normalize();else throw new Error("THREE.Frustum.setFromProjectionMatrix(): Invalid coordinate system: "+t);return this}intersectsObject(e){if(e.boundingSphere!==void 0)e.boundingSphere===null&&e.computeBoundingSphere(),ln.copy(e.boundingSphere).applyMatrix4(e.matrixWorld);else{const t=e.geometry;t.boundingSphere===null&&t.computeBoundingSphere(),ln.copy(t.boundingSphere).applyMatrix4(e.matrixWorld)}return this.intersectsSphere(ln)}intersectsSprite(e){return ln.center.set(0,0,0),ln.radius=.7071067811865476,ln.applyMatrix4(e.matrixWorld),this.intersectsSphere(ln)}intersectsSphere(e){const t=this.planes,i=e.center,n=-e.radius;for(let s=0;s<6;s++)if(t[s].distanceToPoint(i)<n)return!1;return!0}intersectsBox(e){const t=this.planes;for(let i=0;i<6;i++){const n=t[i];if(pr.x=n.normal.x>0?e.max.x:e.min.x,pr.y=n.normal.y>0?e.max.y:e.min.y,pr.z=n.normal.z>0?e.max.z:e.min.z,n.distanceToPoint(pr)<0)return!1}return!0}containsPoint(e){const t=this.planes;for(let i=0;i<6;i++)if(t[i].distanceToPoint(e)<0)return!1;return!0}clone(){return new this.constructor().copy(this)}}function jh(){let r=null,e=!1,t=null,i=null;function n(s,a){t(s,a),i=r.requestAnimationFrame(n)}return{start:function(){e!==!0&&t!==null&&(i=r.requestAnimationFrame(n),e=!0)},stop:function(){r.cancelAnimationFrame(i),e=!1},setAnimationLoop:function(s){t=s},setContext:function(s){r=s}}}function cf(r){const e=new WeakMap;function t(o,l){const c=o.array,h=o.usage,d=c.byteLength,u=r.createBuffer();r.bindBuffer(l,u),r.bufferData(l,c,h),o.onUploadCallback();let f;if(c instanceof Float32Array)f=r.FLOAT;else if(c instanceof Uint16Array)o.isFloat16BufferAttribute?f=r.HALF_FLOAT:f=r.UNSIGNED_SHORT;else if(c instanceof Int16Array)f=r.SHORT;else if(c instanceof Uint32Array)f=r.UNSIGNED_INT;else if(c instanceof Int32Array)f=r.INT;else if(c instanceof Int8Array)f=r.BYTE;else if(c instanceof Uint8Array)f=r.UNSIGNED_BYTE;else if(c instanceof Uint8ClampedArray)f=r.UNSIGNED_BYTE;else throw new Error("THREE.WebGLAttributes: Unsupported buffer data format: "+c);return{buffer:u,type:f,bytesPerElement:c.BYTES_PER_ELEMENT,version:o.version,size:d}}function i(o,l,c){const h=l.array,d=l.updateRanges;if(r.bindBuffer(c,o),d.length===0)r.bufferSubData(c,0,h);else{d.sort((f,g)=>f.start-g.start);let u=0;for(let f=1;f<d.length;f++){const g=d[u],v=d[f];v.start<=g.start+g.count+1?g.count=Math.max(g.count,v.start+v.count-g.start):(++u,d[u]=v)}d.length=u+1;for(let f=0,g=d.length;f<g;f++){const v=d[f];r.bufferSubData(c,v.start*h.BYTES_PER_ELEMENT,h,v.start,v.count)}l.clearUpdateRanges()}l.onUploadCallback()}function n(o){return o.isInterleavedBufferAttribute&&(o=o.data),e.get(o)}function s(o){o.isInterleavedBufferAttribute&&(o=o.data);const l=e.get(o);l&&(r.deleteBuffer(l.buffer),e.delete(o))}function a(o,l){if(o.isInterleavedBufferAttribute&&(o=o.data),o.isGLBufferAttribute){const h=e.get(o);(!h||h.version<o.version)&&e.set(o,{buffer:o.buffer,type:o.type,bytesPerElement:o.elementSize,version:o.version});return}const c=e.get(o);if(c===void 0)e.set(o,t(o,l));else if(c.version<o.version){if(c.size!==o.array.byteLength)throw new Error("THREE.WebGLAttributes: The size of the buffer attribute's array buffer does not match the original size. Resizing buffer attributes is not supported.");i(c.buffer,o,l),c.version=o.version}}return{get:n,remove:s,update:a}}class Nt extends vt{constructor(e=1,t=1,i=1,n=1){super(),this.type="PlaneGeometry",this.parameters={width:e,height:t,widthSegments:i,heightSegments:n};const s=e/2,a=t/2,o=Math.floor(i),l=Math.floor(n),c=o+1,h=l+1,d=e/o,u=t/l,f=[],g=[],v=[],m=[];for(let p=0;p<h;p++){const w=p*u-a;for(let M=0;M<c;M++){const x=M*d-s;g.push(x,-w,0),v.push(0,0,1),m.push(M/o),m.push(1-p/l)}}for(let p=0;p<l;p++)for(let w=0;w<o;w++){const M=w+c*p,x=w+c*(p+1),R=w+1+c*(p+1),E=w+1+c*p;f.push(M,x,E),f.push(x,R,E)}this.setIndex(f),this.setAttribute("position",new et(g,3)),this.setAttribute("normal",new et(v,3)),this.setAttribute("uv",new et(m,2))}copy(e){return super.copy(e),this.parameters=Object.assign({},e.parameters),this}static fromJSON(e){return new Nt(e.width,e.height,e.widthSegments,e.heightSegments)}}var hf=`#ifdef USE_ALPHAHASH
	if ( diffuseColor.a < getAlphaHashThreshold( vPosition ) ) discard;
#endif`,uf=`#ifdef USE_ALPHAHASH
	const float ALPHA_HASH_SCALE = 0.05;
	float hash2D( vec2 value ) {
		return fract( 1.0e4 * sin( 17.0 * value.x + 0.1 * value.y ) * ( 0.1 + abs( sin( 13.0 * value.y + value.x ) ) ) );
	}
	float hash3D( vec3 value ) {
		return hash2D( vec2( hash2D( value.xy ), value.z ) );
	}
	float getAlphaHashThreshold( vec3 position ) {
		float maxDeriv = max(
			length( dFdx( position.xyz ) ),
			length( dFdy( position.xyz ) )
		);
		float pixScale = 1.0 / ( ALPHA_HASH_SCALE * maxDeriv );
		vec2 pixScales = vec2(
			exp2( floor( log2( pixScale ) ) ),
			exp2( ceil( log2( pixScale ) ) )
		);
		vec2 alpha = vec2(
			hash3D( floor( pixScales.x * position.xyz ) ),
			hash3D( floor( pixScales.y * position.xyz ) )
		);
		float lerpFactor = fract( log2( pixScale ) );
		float x = ( 1.0 - lerpFactor ) * alpha.x + lerpFactor * alpha.y;
		float a = min( lerpFactor, 1.0 - lerpFactor );
		vec3 cases = vec3(
			x * x / ( 2.0 * a * ( 1.0 - a ) ),
			( x - 0.5 * a ) / ( 1.0 - a ),
			1.0 - ( ( 1.0 - x ) * ( 1.0 - x ) / ( 2.0 * a * ( 1.0 - a ) ) )
		);
		float threshold = ( x < ( 1.0 - a ) )
			? ( ( x < a ) ? cases.x : cases.y )
			: cases.z;
		return clamp( threshold , 1.0e-6, 1.0 );
	}
#endif`,df=`#ifdef USE_ALPHAMAP
	diffuseColor.a *= texture2D( alphaMap, vAlphaMapUv ).g;
#endif`,ff=`#ifdef USE_ALPHAMAP
	uniform sampler2D alphaMap;
#endif`,pf=`#ifdef USE_ALPHATEST
	#ifdef ALPHA_TO_COVERAGE
	diffuseColor.a = smoothstep( alphaTest, alphaTest + fwidth( diffuseColor.a ), diffuseColor.a );
	if ( diffuseColor.a == 0.0 ) discard;
	#else
	if ( diffuseColor.a < alphaTest ) discard;
	#endif
#endif`,mf=`#ifdef USE_ALPHATEST
	uniform float alphaTest;
#endif`,gf=`#ifdef USE_AOMAP
	float ambientOcclusion = ( texture2D( aoMap, vAoMapUv ).r - 1.0 ) * aoMapIntensity + 1.0;
	reflectedLight.indirectDiffuse *= ambientOcclusion;
	#if defined( USE_CLEARCOAT ) 
		clearcoatSpecularIndirect *= ambientOcclusion;
	#endif
	#if defined( USE_SHEEN ) 
		sheenSpecularIndirect *= ambientOcclusion;
	#endif
	#if defined( USE_ENVMAP ) && defined( STANDARD )
		float dotNV = saturate( dot( geometryNormal, geometryViewDir ) );
		reflectedLight.indirectSpecular *= computeSpecularOcclusion( dotNV, ambientOcclusion, material.roughness );
	#endif
#endif`,vf=`#ifdef USE_AOMAP
	uniform sampler2D aoMap;
	uniform float aoMapIntensity;
#endif`,xf=`#ifdef USE_BATCHING
	#if ! defined( GL_ANGLE_multi_draw )
	#define gl_DrawID _gl_DrawID
	uniform int _gl_DrawID;
	#endif
	uniform highp sampler2D batchingTexture;
	uniform highp usampler2D batchingIdTexture;
	mat4 getBatchingMatrix( const in float i ) {
		int size = textureSize( batchingTexture, 0 ).x;
		int j = int( i ) * 4;
		int x = j % size;
		int y = j / size;
		vec4 v1 = texelFetch( batchingTexture, ivec2( x, y ), 0 );
		vec4 v2 = texelFetch( batchingTexture, ivec2( x + 1, y ), 0 );
		vec4 v3 = texelFetch( batchingTexture, ivec2( x + 2, y ), 0 );
		vec4 v4 = texelFetch( batchingTexture, ivec2( x + 3, y ), 0 );
		return mat4( v1, v2, v3, v4 );
	}
	float getIndirectIndex( const in int i ) {
		int size = textureSize( batchingIdTexture, 0 ).x;
		int x = i % size;
		int y = i / size;
		return float( texelFetch( batchingIdTexture, ivec2( x, y ), 0 ).r );
	}
#endif
#ifdef USE_BATCHING_COLOR
	uniform sampler2D batchingColorTexture;
	vec3 getBatchingColor( const in float i ) {
		int size = textureSize( batchingColorTexture, 0 ).x;
		int j = int( i );
		int x = j % size;
		int y = j / size;
		return texelFetch( batchingColorTexture, ivec2( x, y ), 0 ).rgb;
	}
#endif`,_f=`#ifdef USE_BATCHING
	mat4 batchingMatrix = getBatchingMatrix( getIndirectIndex( gl_DrawID ) );
#endif`,yf=`vec3 transformed = vec3( position );
#ifdef USE_ALPHAHASH
	vPosition = vec3( position );
#endif`,Mf=`vec3 objectNormal = vec3( normal );
#ifdef USE_TANGENT
	vec3 objectTangent = vec3( tangent.xyz );
#endif`,wf=`float G_BlinnPhong_Implicit( ) {
	return 0.25;
}
float D_BlinnPhong( const in float shininess, const in float dotNH ) {
	return RECIPROCAL_PI * ( shininess * 0.5 + 1.0 ) * pow( dotNH, shininess );
}
vec3 BRDF_BlinnPhong( const in vec3 lightDir, const in vec3 viewDir, const in vec3 normal, const in vec3 specularColor, const in float shininess ) {
	vec3 halfDir = normalize( lightDir + viewDir );
	float dotNH = saturate( dot( normal, halfDir ) );
	float dotVH = saturate( dot( viewDir, halfDir ) );
	vec3 F = F_Schlick( specularColor, 1.0, dotVH );
	float G = G_BlinnPhong_Implicit( );
	float D = D_BlinnPhong( shininess, dotNH );
	return F * ( G * D );
} // validated`,Sf=`#ifdef USE_IRIDESCENCE
	const mat3 XYZ_TO_REC709 = mat3(
		 3.2404542, -0.9692660,  0.0556434,
		-1.5371385,  1.8760108, -0.2040259,
		-0.4985314,  0.0415560,  1.0572252
	);
	vec3 Fresnel0ToIor( vec3 fresnel0 ) {
		vec3 sqrtF0 = sqrt( fresnel0 );
		return ( vec3( 1.0 ) + sqrtF0 ) / ( vec3( 1.0 ) - sqrtF0 );
	}
	vec3 IorToFresnel0( vec3 transmittedIor, float incidentIor ) {
		return pow2( ( transmittedIor - vec3( incidentIor ) ) / ( transmittedIor + vec3( incidentIor ) ) );
	}
	float IorToFresnel0( float transmittedIor, float incidentIor ) {
		return pow2( ( transmittedIor - incidentIor ) / ( transmittedIor + incidentIor ));
	}
	vec3 evalSensitivity( float OPD, vec3 shift ) {
		float phase = 2.0 * PI * OPD * 1.0e-9;
		vec3 val = vec3( 5.4856e-13, 4.4201e-13, 5.2481e-13 );
		vec3 pos = vec3( 1.6810e+06, 1.7953e+06, 2.2084e+06 );
		vec3 var = vec3( 4.3278e+09, 9.3046e+09, 6.6121e+09 );
		vec3 xyz = val * sqrt( 2.0 * PI * var ) * cos( pos * phase + shift ) * exp( - pow2( phase ) * var );
		xyz.x += 9.7470e-14 * sqrt( 2.0 * PI * 4.5282e+09 ) * cos( 2.2399e+06 * phase + shift[ 0 ] ) * exp( - 4.5282e+09 * pow2( phase ) );
		xyz /= 1.0685e-7;
		vec3 rgb = XYZ_TO_REC709 * xyz;
		return rgb;
	}
	vec3 evalIridescence( float outsideIOR, float eta2, float cosTheta1, float thinFilmThickness, vec3 baseF0 ) {
		vec3 I;
		float iridescenceIOR = mix( outsideIOR, eta2, smoothstep( 0.0, 0.03, thinFilmThickness ) );
		float sinTheta2Sq = pow2( outsideIOR / iridescenceIOR ) * ( 1.0 - pow2( cosTheta1 ) );
		float cosTheta2Sq = 1.0 - sinTheta2Sq;
		if ( cosTheta2Sq < 0.0 ) {
			return vec3( 1.0 );
		}
		float cosTheta2 = sqrt( cosTheta2Sq );
		float R0 = IorToFresnel0( iridescenceIOR, outsideIOR );
		float R12 = F_Schlick( R0, 1.0, cosTheta1 );
		float T121 = 1.0 - R12;
		float phi12 = 0.0;
		if ( iridescenceIOR < outsideIOR ) phi12 = PI;
		float phi21 = PI - phi12;
		vec3 baseIOR = Fresnel0ToIor( clamp( baseF0, 0.0, 0.9999 ) );		vec3 R1 = IorToFresnel0( baseIOR, iridescenceIOR );
		vec3 R23 = F_Schlick( R1, 1.0, cosTheta2 );
		vec3 phi23 = vec3( 0.0 );
		if ( baseIOR[ 0 ] < iridescenceIOR ) phi23[ 0 ] = PI;
		if ( baseIOR[ 1 ] < iridescenceIOR ) phi23[ 1 ] = PI;
		if ( baseIOR[ 2 ] < iridescenceIOR ) phi23[ 2 ] = PI;
		float OPD = 2.0 * iridescenceIOR * thinFilmThickness * cosTheta2;
		vec3 phi = vec3( phi21 ) + phi23;
		vec3 R123 = clamp( R12 * R23, 1e-5, 0.9999 );
		vec3 r123 = sqrt( R123 );
		vec3 Rs = pow2( T121 ) * R23 / ( vec3( 1.0 ) - R123 );
		vec3 C0 = R12 + Rs;
		I = C0;
		vec3 Cm = Rs - T121;
		for ( int m = 1; m <= 2; ++ m ) {
			Cm *= r123;
			vec3 Sm = 2.0 * evalSensitivity( float( m ) * OPD, float( m ) * phi );
			I += Cm * Sm;
		}
		return max( I, vec3( 0.0 ) );
	}
#endif`,bf=`#ifdef USE_BUMPMAP
	uniform sampler2D bumpMap;
	uniform float bumpScale;
	vec2 dHdxy_fwd() {
		vec2 dSTdx = dFdx( vBumpMapUv );
		vec2 dSTdy = dFdy( vBumpMapUv );
		float Hll = bumpScale * texture2D( bumpMap, vBumpMapUv ).x;
		float dBx = bumpScale * texture2D( bumpMap, vBumpMapUv + dSTdx ).x - Hll;
		float dBy = bumpScale * texture2D( bumpMap, vBumpMapUv + dSTdy ).x - Hll;
		return vec2( dBx, dBy );
	}
	vec3 perturbNormalArb( vec3 surf_pos, vec3 surf_norm, vec2 dHdxy, float faceDirection ) {
		vec3 vSigmaX = normalize( dFdx( surf_pos.xyz ) );
		vec3 vSigmaY = normalize( dFdy( surf_pos.xyz ) );
		vec3 vN = surf_norm;
		vec3 R1 = cross( vSigmaY, vN );
		vec3 R2 = cross( vN, vSigmaX );
		float fDet = dot( vSigmaX, R1 ) * faceDirection;
		vec3 vGrad = sign( fDet ) * ( dHdxy.x * R1 + dHdxy.y * R2 );
		return normalize( abs( fDet ) * surf_norm - vGrad );
	}
#endif`,Tf=`#if NUM_CLIPPING_PLANES > 0
	vec4 plane;
	#ifdef ALPHA_TO_COVERAGE
		float distanceToPlane, distanceGradient;
		float clipOpacity = 1.0;
		#pragma unroll_loop_start
		for ( int i = 0; i < UNION_CLIPPING_PLANES; i ++ ) {
			plane = clippingPlanes[ i ];
			distanceToPlane = - dot( vClipPosition, plane.xyz ) + plane.w;
			distanceGradient = fwidth( distanceToPlane ) / 2.0;
			clipOpacity *= smoothstep( - distanceGradient, distanceGradient, distanceToPlane );
			if ( clipOpacity == 0.0 ) discard;
		}
		#pragma unroll_loop_end
		#if UNION_CLIPPING_PLANES < NUM_CLIPPING_PLANES
			float unionClipOpacity = 1.0;
			#pragma unroll_loop_start
			for ( int i = UNION_CLIPPING_PLANES; i < NUM_CLIPPING_PLANES; i ++ ) {
				plane = clippingPlanes[ i ];
				distanceToPlane = - dot( vClipPosition, plane.xyz ) + plane.w;
				distanceGradient = fwidth( distanceToPlane ) / 2.0;
				unionClipOpacity *= 1.0 - smoothstep( - distanceGradient, distanceGradient, distanceToPlane );
			}
			#pragma unroll_loop_end
			clipOpacity *= 1.0 - unionClipOpacity;
		#endif
		diffuseColor.a *= clipOpacity;
		if ( diffuseColor.a == 0.0 ) discard;
	#else
		#pragma unroll_loop_start
		for ( int i = 0; i < UNION_CLIPPING_PLANES; i ++ ) {
			plane = clippingPlanes[ i ];
			if ( dot( vClipPosition, plane.xyz ) > plane.w ) discard;
		}
		#pragma unroll_loop_end
		#if UNION_CLIPPING_PLANES < NUM_CLIPPING_PLANES
			bool clipped = true;
			#pragma unroll_loop_start
			for ( int i = UNION_CLIPPING_PLANES; i < NUM_CLIPPING_PLANES; i ++ ) {
				plane = clippingPlanes[ i ];
				clipped = ( dot( vClipPosition, plane.xyz ) > plane.w ) && clipped;
			}
			#pragma unroll_loop_end
			if ( clipped ) discard;
		#endif
	#endif
#endif`,Af=`#if NUM_CLIPPING_PLANES > 0
	varying vec3 vClipPosition;
	uniform vec4 clippingPlanes[ NUM_CLIPPING_PLANES ];
#endif`,Ef=`#if NUM_CLIPPING_PLANES > 0
	varying vec3 vClipPosition;
#endif`,Cf=`#if NUM_CLIPPING_PLANES > 0
	vClipPosition = - mvPosition.xyz;
#endif`,Rf=`#if defined( USE_COLOR_ALPHA )
	diffuseColor *= vColor;
#elif defined( USE_COLOR )
	diffuseColor.rgb *= vColor;
#endif`,If=`#if defined( USE_COLOR_ALPHA )
	varying vec4 vColor;
#elif defined( USE_COLOR )
	varying vec3 vColor;
#endif`,Lf=`#if defined( USE_COLOR_ALPHA )
	varying vec4 vColor;
#elif defined( USE_COLOR ) || defined( USE_INSTANCING_COLOR ) || defined( USE_BATCHING_COLOR )
	varying vec3 vColor;
#endif`,Pf=`#if defined( USE_COLOR_ALPHA )
	vColor = vec4( 1.0 );
#elif defined( USE_COLOR ) || defined( USE_INSTANCING_COLOR ) || defined( USE_BATCHING_COLOR )
	vColor = vec3( 1.0 );
#endif
#ifdef USE_COLOR
	vColor *= color;
#endif
#ifdef USE_INSTANCING_COLOR
	vColor.xyz *= instanceColor.xyz;
#endif
#ifdef USE_BATCHING_COLOR
	vec3 batchingColor = getBatchingColor( getIndirectIndex( gl_DrawID ) );
	vColor.xyz *= batchingColor.xyz;
#endif`,Df=`#define PI 3.141592653589793
#define PI2 6.283185307179586
#define PI_HALF 1.5707963267948966
#define RECIPROCAL_PI 0.3183098861837907
#define RECIPROCAL_PI2 0.15915494309189535
#define EPSILON 1e-6
#ifndef saturate
#define saturate( a ) clamp( a, 0.0, 1.0 )
#endif
#define whiteComplement( a ) ( 1.0 - saturate( a ) )
float pow2( const in float x ) { return x*x; }
vec3 pow2( const in vec3 x ) { return x*x; }
float pow3( const in float x ) { return x*x*x; }
float pow4( const in float x ) { float x2 = x*x; return x2*x2; }
float max3( const in vec3 v ) { return max( max( v.x, v.y ), v.z ); }
float average( const in vec3 v ) { return dot( v, vec3( 0.3333333 ) ); }
highp float rand( const in vec2 uv ) {
	const highp float a = 12.9898, b = 78.233, c = 43758.5453;
	highp float dt = dot( uv.xy, vec2( a,b ) ), sn = mod( dt, PI );
	return fract( sin( sn ) * c );
}
#ifdef HIGH_PRECISION
	float precisionSafeLength( vec3 v ) { return length( v ); }
#else
	float precisionSafeLength( vec3 v ) {
		float maxComponent = max3( abs( v ) );
		return length( v / maxComponent ) * maxComponent;
	}
#endif
struct IncidentLight {
	vec3 color;
	vec3 direction;
	bool visible;
};
struct ReflectedLight {
	vec3 directDiffuse;
	vec3 directSpecular;
	vec3 indirectDiffuse;
	vec3 indirectSpecular;
};
#ifdef USE_ALPHAHASH
	varying vec3 vPosition;
#endif
vec3 transformDirection( in vec3 dir, in mat4 matrix ) {
	return normalize( ( matrix * vec4( dir, 0.0 ) ).xyz );
}
vec3 inverseTransformDirection( in vec3 dir, in mat4 matrix ) {
	return normalize( ( vec4( dir, 0.0 ) * matrix ).xyz );
}
mat3 transposeMat3( const in mat3 m ) {
	mat3 tmp;
	tmp[ 0 ] = vec3( m[ 0 ].x, m[ 1 ].x, m[ 2 ].x );
	tmp[ 1 ] = vec3( m[ 0 ].y, m[ 1 ].y, m[ 2 ].y );
	tmp[ 2 ] = vec3( m[ 0 ].z, m[ 1 ].z, m[ 2 ].z );
	return tmp;
}
bool isPerspectiveMatrix( mat4 m ) {
	return m[ 2 ][ 3 ] == - 1.0;
}
vec2 equirectUv( in vec3 dir ) {
	float u = atan( dir.z, dir.x ) * RECIPROCAL_PI2 + 0.5;
	float v = asin( clamp( dir.y, - 1.0, 1.0 ) ) * RECIPROCAL_PI + 0.5;
	return vec2( u, v );
}
vec3 BRDF_Lambert( const in vec3 diffuseColor ) {
	return RECIPROCAL_PI * diffuseColor;
}
vec3 F_Schlick( const in vec3 f0, const in float f90, const in float dotVH ) {
	float fresnel = exp2( ( - 5.55473 * dotVH - 6.98316 ) * dotVH );
	return f0 * ( 1.0 - fresnel ) + ( f90 * fresnel );
}
float F_Schlick( const in float f0, const in float f90, const in float dotVH ) {
	float fresnel = exp2( ( - 5.55473 * dotVH - 6.98316 ) * dotVH );
	return f0 * ( 1.0 - fresnel ) + ( f90 * fresnel );
} // validated`,Nf=`#ifdef ENVMAP_TYPE_CUBE_UV
	#define cubeUV_minMipLevel 4.0
	#define cubeUV_minTileSize 16.0
	float getFace( vec3 direction ) {
		vec3 absDirection = abs( direction );
		float face = - 1.0;
		if ( absDirection.x > absDirection.z ) {
			if ( absDirection.x > absDirection.y )
				face = direction.x > 0.0 ? 0.0 : 3.0;
			else
				face = direction.y > 0.0 ? 1.0 : 4.0;
		} else {
			if ( absDirection.z > absDirection.y )
				face = direction.z > 0.0 ? 2.0 : 5.0;
			else
				face = direction.y > 0.0 ? 1.0 : 4.0;
		}
		return face;
	}
	vec2 getUV( vec3 direction, float face ) {
		vec2 uv;
		if ( face == 0.0 ) {
			uv = vec2( direction.z, direction.y ) / abs( direction.x );
		} else if ( face == 1.0 ) {
			uv = vec2( - direction.x, - direction.z ) / abs( direction.y );
		} else if ( face == 2.0 ) {
			uv = vec2( - direction.x, direction.y ) / abs( direction.z );
		} else if ( face == 3.0 ) {
			uv = vec2( - direction.z, direction.y ) / abs( direction.x );
		} else if ( face == 4.0 ) {
			uv = vec2( - direction.x, direction.z ) / abs( direction.y );
		} else {
			uv = vec2( direction.x, direction.y ) / abs( direction.z );
		}
		return 0.5 * ( uv + 1.0 );
	}
	vec3 bilinearCubeUV( sampler2D envMap, vec3 direction, float mipInt ) {
		float face = getFace( direction );
		float filterInt = max( cubeUV_minMipLevel - mipInt, 0.0 );
		mipInt = max( mipInt, cubeUV_minMipLevel );
		float faceSize = exp2( mipInt );
		highp vec2 uv = getUV( direction, face ) * ( faceSize - 2.0 ) + 1.0;
		if ( face > 2.0 ) {
			uv.y += faceSize;
			face -= 3.0;
		}
		uv.x += face * faceSize;
		uv.x += filterInt * 3.0 * cubeUV_minTileSize;
		uv.y += 4.0 * ( exp2( CUBEUV_MAX_MIP ) - faceSize );
		uv.x *= CUBEUV_TEXEL_WIDTH;
		uv.y *= CUBEUV_TEXEL_HEIGHT;
		#ifdef texture2DGradEXT
			return texture2DGradEXT( envMap, uv, vec2( 0.0 ), vec2( 0.0 ) ).rgb;
		#else
			return texture2D( envMap, uv ).rgb;
		#endif
	}
	#define cubeUV_r0 1.0
	#define cubeUV_m0 - 2.0
	#define cubeUV_r1 0.8
	#define cubeUV_m1 - 1.0
	#define cubeUV_r4 0.4
	#define cubeUV_m4 2.0
	#define cubeUV_r5 0.305
	#define cubeUV_m5 3.0
	#define cubeUV_r6 0.21
	#define cubeUV_m6 4.0
	float roughnessToMip( float roughness ) {
		float mip = 0.0;
		if ( roughness >= cubeUV_r1 ) {
			mip = ( cubeUV_r0 - roughness ) * ( cubeUV_m1 - cubeUV_m0 ) / ( cubeUV_r0 - cubeUV_r1 ) + cubeUV_m0;
		} else if ( roughness >= cubeUV_r4 ) {
			mip = ( cubeUV_r1 - roughness ) * ( cubeUV_m4 - cubeUV_m1 ) / ( cubeUV_r1 - cubeUV_r4 ) + cubeUV_m1;
		} else if ( roughness >= cubeUV_r5 ) {
			mip = ( cubeUV_r4 - roughness ) * ( cubeUV_m5 - cubeUV_m4 ) / ( cubeUV_r4 - cubeUV_r5 ) + cubeUV_m4;
		} else if ( roughness >= cubeUV_r6 ) {
			mip = ( cubeUV_r5 - roughness ) * ( cubeUV_m6 - cubeUV_m5 ) / ( cubeUV_r5 - cubeUV_r6 ) + cubeUV_m5;
		} else {
			mip = - 2.0 * log2( 1.16 * roughness );		}
		return mip;
	}
	vec4 textureCubeUV( sampler2D envMap, vec3 sampleDir, float roughness ) {
		float mip = clamp( roughnessToMip( roughness ), cubeUV_m0, CUBEUV_MAX_MIP );
		float mipF = fract( mip );
		float mipInt = floor( mip );
		vec3 color0 = bilinearCubeUV( envMap, sampleDir, mipInt );
		if ( mipF == 0.0 ) {
			return vec4( color0, 1.0 );
		} else {
			vec3 color1 = bilinearCubeUV( envMap, sampleDir, mipInt + 1.0 );
			return vec4( mix( color0, color1, mipF ), 1.0 );
		}
	}
#endif`,Uf=`vec3 transformedNormal = objectNormal;
#ifdef USE_TANGENT
	vec3 transformedTangent = objectTangent;
#endif
#ifdef USE_BATCHING
	mat3 bm = mat3( batchingMatrix );
	transformedNormal /= vec3( dot( bm[ 0 ], bm[ 0 ] ), dot( bm[ 1 ], bm[ 1 ] ), dot( bm[ 2 ], bm[ 2 ] ) );
	transformedNormal = bm * transformedNormal;
	#ifdef USE_TANGENT
		transformedTangent = bm * transformedTangent;
	#endif
#endif
#ifdef USE_INSTANCING
	mat3 im = mat3( instanceMatrix );
	transformedNormal /= vec3( dot( im[ 0 ], im[ 0 ] ), dot( im[ 1 ], im[ 1 ] ), dot( im[ 2 ], im[ 2 ] ) );
	transformedNormal = im * transformedNormal;
	#ifdef USE_TANGENT
		transformedTangent = im * transformedTangent;
	#endif
#endif
transformedNormal = normalMatrix * transformedNormal;
#ifdef FLIP_SIDED
	transformedNormal = - transformedNormal;
#endif
#ifdef USE_TANGENT
	transformedTangent = ( modelViewMatrix * vec4( transformedTangent, 0.0 ) ).xyz;
	#ifdef FLIP_SIDED
		transformedTangent = - transformedTangent;
	#endif
#endif`,Ff=`#ifdef USE_DISPLACEMENTMAP
	uniform sampler2D displacementMap;
	uniform float displacementScale;
	uniform float displacementBias;
#endif`,Bf=`#ifdef USE_DISPLACEMENTMAP
	transformed += normalize( objectNormal ) * ( texture2D( displacementMap, vDisplacementMapUv ).x * displacementScale + displacementBias );
#endif`,Of=`#ifdef USE_EMISSIVEMAP
	vec4 emissiveColor = texture2D( emissiveMap, vEmissiveMapUv );
	#ifdef DECODE_VIDEO_TEXTURE_EMISSIVE
		emissiveColor = sRGBTransferEOTF( emissiveColor );
	#endif
	totalEmissiveRadiance *= emissiveColor.rgb;
#endif`,kf=`#ifdef USE_EMISSIVEMAP
	uniform sampler2D emissiveMap;
#endif`,zf="gl_FragColor = linearToOutputTexel( gl_FragColor );",Gf=`vec4 LinearTransferOETF( in vec4 value ) {
	return value;
}
vec4 sRGBTransferEOTF( in vec4 value ) {
	return vec4( mix( pow( value.rgb * 0.9478672986 + vec3( 0.0521327014 ), vec3( 2.4 ) ), value.rgb * 0.0773993808, vec3( lessThanEqual( value.rgb, vec3( 0.04045 ) ) ) ), value.a );
}
vec4 sRGBTransferOETF( in vec4 value ) {
	return vec4( mix( pow( value.rgb, vec3( 0.41666 ) ) * 1.055 - vec3( 0.055 ), value.rgb * 12.92, vec3( lessThanEqual( value.rgb, vec3( 0.0031308 ) ) ) ), value.a );
}`,Hf=`#ifdef USE_ENVMAP
	#ifdef ENV_WORLDPOS
		vec3 cameraToFrag;
		if ( isOrthographic ) {
			cameraToFrag = normalize( vec3( - viewMatrix[ 0 ][ 2 ], - viewMatrix[ 1 ][ 2 ], - viewMatrix[ 2 ][ 2 ] ) );
		} else {
			cameraToFrag = normalize( vWorldPosition - cameraPosition );
		}
		vec3 worldNormal = inverseTransformDirection( normal, viewMatrix );
		#ifdef ENVMAP_MODE_REFLECTION
			vec3 reflectVec = reflect( cameraToFrag, worldNormal );
		#else
			vec3 reflectVec = refract( cameraToFrag, worldNormal, refractionRatio );
		#endif
	#else
		vec3 reflectVec = vReflect;
	#endif
	#ifdef ENVMAP_TYPE_CUBE
		vec4 envColor = textureCube( envMap, envMapRotation * vec3( flipEnvMap * reflectVec.x, reflectVec.yz ) );
	#else
		vec4 envColor = vec4( 0.0 );
	#endif
	#ifdef ENVMAP_BLENDING_MULTIPLY
		outgoingLight = mix( outgoingLight, outgoingLight * envColor.xyz, specularStrength * reflectivity );
	#elif defined( ENVMAP_BLENDING_MIX )
		outgoingLight = mix( outgoingLight, envColor.xyz, specularStrength * reflectivity );
	#elif defined( ENVMAP_BLENDING_ADD )
		outgoingLight += envColor.xyz * specularStrength * reflectivity;
	#endif
#endif`,Wf=`#ifdef USE_ENVMAP
	uniform float envMapIntensity;
	uniform float flipEnvMap;
	uniform mat3 envMapRotation;
	#ifdef ENVMAP_TYPE_CUBE
		uniform samplerCube envMap;
	#else
		uniform sampler2D envMap;
	#endif
	
#endif`,Vf=`#ifdef USE_ENVMAP
	uniform float reflectivity;
	#if defined( USE_BUMPMAP ) || defined( USE_NORMALMAP ) || defined( PHONG ) || defined( LAMBERT )
		#define ENV_WORLDPOS
	#endif
	#ifdef ENV_WORLDPOS
		varying vec3 vWorldPosition;
		uniform float refractionRatio;
	#else
		varying vec3 vReflect;
	#endif
#endif`,Xf=`#ifdef USE_ENVMAP
	#if defined( USE_BUMPMAP ) || defined( USE_NORMALMAP ) || defined( PHONG ) || defined( LAMBERT )
		#define ENV_WORLDPOS
	#endif
	#ifdef ENV_WORLDPOS
		
		varying vec3 vWorldPosition;
	#else
		varying vec3 vReflect;
		uniform float refractionRatio;
	#endif
#endif`,Yf=`#ifdef USE_ENVMAP
	#ifdef ENV_WORLDPOS
		vWorldPosition = worldPosition.xyz;
	#else
		vec3 cameraToVertex;
		if ( isOrthographic ) {
			cameraToVertex = normalize( vec3( - viewMatrix[ 0 ][ 2 ], - viewMatrix[ 1 ][ 2 ], - viewMatrix[ 2 ][ 2 ] ) );
		} else {
			cameraToVertex = normalize( worldPosition.xyz - cameraPosition );
		}
		vec3 worldNormal = inverseTransformDirection( transformedNormal, viewMatrix );
		#ifdef ENVMAP_MODE_REFLECTION
			vReflect = reflect( cameraToVertex, worldNormal );
		#else
			vReflect = refract( cameraToVertex, worldNormal, refractionRatio );
		#endif
	#endif
#endif`,Zf=`#ifdef USE_FOG
	vFogDepth = - mvPosition.z;
#endif`,qf=`#ifdef USE_FOG
	varying float vFogDepth;
#endif`,Kf=`#ifdef USE_FOG
	#ifdef FOG_EXP2
		float fogFactor = 1.0 - exp( - fogDensity * fogDensity * vFogDepth * vFogDepth );
	#else
		float fogFactor = smoothstep( fogNear, fogFar, vFogDepth );
	#endif
	gl_FragColor.rgb = mix( gl_FragColor.rgb, fogColor, fogFactor );
#endif`,jf=`#ifdef USE_FOG
	uniform vec3 fogColor;
	varying float vFogDepth;
	#ifdef FOG_EXP2
		uniform float fogDensity;
	#else
		uniform float fogNear;
		uniform float fogFar;
	#endif
#endif`,Jf=`#ifdef USE_GRADIENTMAP
	uniform sampler2D gradientMap;
#endif
vec3 getGradientIrradiance( vec3 normal, vec3 lightDirection ) {
	float dotNL = dot( normal, lightDirection );
	vec2 coord = vec2( dotNL * 0.5 + 0.5, 0.0 );
	#ifdef USE_GRADIENTMAP
		return vec3( texture2D( gradientMap, coord ).r );
	#else
		vec2 fw = fwidth( coord ) * 0.5;
		return mix( vec3( 0.7 ), vec3( 1.0 ), smoothstep( 0.7 - fw.x, 0.7 + fw.x, coord.x ) );
	#endif
}`,Qf=`#ifdef USE_LIGHTMAP
	uniform sampler2D lightMap;
	uniform float lightMapIntensity;
#endif`,$f=`LambertMaterial material;
material.diffuseColor = diffuseColor.rgb;
material.specularStrength = specularStrength;`,ep=`varying vec3 vViewPosition;
struct LambertMaterial {
	vec3 diffuseColor;
	float specularStrength;
};
void RE_Direct_Lambert( const in IncidentLight directLight, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in LambertMaterial material, inout ReflectedLight reflectedLight ) {
	float dotNL = saturate( dot( geometryNormal, directLight.direction ) );
	vec3 irradiance = dotNL * directLight.color;
	reflectedLight.directDiffuse += irradiance * BRDF_Lambert( material.diffuseColor );
}
void RE_IndirectDiffuse_Lambert( const in vec3 irradiance, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in LambertMaterial material, inout ReflectedLight reflectedLight ) {
	reflectedLight.indirectDiffuse += irradiance * BRDF_Lambert( material.diffuseColor );
}
#define RE_Direct				RE_Direct_Lambert
#define RE_IndirectDiffuse		RE_IndirectDiffuse_Lambert`,tp=`uniform bool receiveShadow;
uniform vec3 ambientLightColor;
#if defined( USE_LIGHT_PROBES )
	uniform vec3 lightProbe[ 9 ];
#endif
vec3 shGetIrradianceAt( in vec3 normal, in vec3 shCoefficients[ 9 ] ) {
	float x = normal.x, y = normal.y, z = normal.z;
	vec3 result = shCoefficients[ 0 ] * 0.886227;
	result += shCoefficients[ 1 ] * 2.0 * 0.511664 * y;
	result += shCoefficients[ 2 ] * 2.0 * 0.511664 * z;
	result += shCoefficients[ 3 ] * 2.0 * 0.511664 * x;
	result += shCoefficients[ 4 ] * 2.0 * 0.429043 * x * y;
	result += shCoefficients[ 5 ] * 2.0 * 0.429043 * y * z;
	result += shCoefficients[ 6 ] * ( 0.743125 * z * z - 0.247708 );
	result += shCoefficients[ 7 ] * 2.0 * 0.429043 * x * z;
	result += shCoefficients[ 8 ] * 0.429043 * ( x * x - y * y );
	return result;
}
vec3 getLightProbeIrradiance( const in vec3 lightProbe[ 9 ], const in vec3 normal ) {
	vec3 worldNormal = inverseTransformDirection( normal, viewMatrix );
	vec3 irradiance = shGetIrradianceAt( worldNormal, lightProbe );
	return irradiance;
}
vec3 getAmbientLightIrradiance( const in vec3 ambientLightColor ) {
	vec3 irradiance = ambientLightColor;
	return irradiance;
}
float getDistanceAttenuation( const in float lightDistance, const in float cutoffDistance, const in float decayExponent ) {
	float distanceFalloff = 1.0 / max( pow( lightDistance, decayExponent ), 0.01 );
	if ( cutoffDistance > 0.0 ) {
		distanceFalloff *= pow2( saturate( 1.0 - pow4( lightDistance / cutoffDistance ) ) );
	}
	return distanceFalloff;
}
float getSpotAttenuation( const in float coneCosine, const in float penumbraCosine, const in float angleCosine ) {
	return smoothstep( coneCosine, penumbraCosine, angleCosine );
}
#if NUM_DIR_LIGHTS > 0
	struct DirectionalLight {
		vec3 direction;
		vec3 color;
	};
	uniform DirectionalLight directionalLights[ NUM_DIR_LIGHTS ];
	void getDirectionalLightInfo( const in DirectionalLight directionalLight, out IncidentLight light ) {
		light.color = directionalLight.color;
		light.direction = directionalLight.direction;
		light.visible = true;
	}
#endif
#if NUM_POINT_LIGHTS > 0
	struct PointLight {
		vec3 position;
		vec3 color;
		float distance;
		float decay;
	};
	uniform PointLight pointLights[ NUM_POINT_LIGHTS ];
	void getPointLightInfo( const in PointLight pointLight, const in vec3 geometryPosition, out IncidentLight light ) {
		vec3 lVector = pointLight.position - geometryPosition;
		light.direction = normalize( lVector );
		float lightDistance = length( lVector );
		light.color = pointLight.color;
		light.color *= getDistanceAttenuation( lightDistance, pointLight.distance, pointLight.decay );
		light.visible = ( light.color != vec3( 0.0 ) );
	}
#endif
#if NUM_SPOT_LIGHTS > 0
	struct SpotLight {
		vec3 position;
		vec3 direction;
		vec3 color;
		float distance;
		float decay;
		float coneCos;
		float penumbraCos;
	};
	uniform SpotLight spotLights[ NUM_SPOT_LIGHTS ];
	void getSpotLightInfo( const in SpotLight spotLight, const in vec3 geometryPosition, out IncidentLight light ) {
		vec3 lVector = spotLight.position - geometryPosition;
		light.direction = normalize( lVector );
		float angleCos = dot( light.direction, spotLight.direction );
		float spotAttenuation = getSpotAttenuation( spotLight.coneCos, spotLight.penumbraCos, angleCos );
		if ( spotAttenuation > 0.0 ) {
			float lightDistance = length( lVector );
			light.color = spotLight.color * spotAttenuation;
			light.color *= getDistanceAttenuation( lightDistance, spotLight.distance, spotLight.decay );
			light.visible = ( light.color != vec3( 0.0 ) );
		} else {
			light.color = vec3( 0.0 );
			light.visible = false;
		}
	}
#endif
#if NUM_RECT_AREA_LIGHTS > 0
	struct RectAreaLight {
		vec3 color;
		vec3 position;
		vec3 halfWidth;
		vec3 halfHeight;
	};
	uniform sampler2D ltc_1;	uniform sampler2D ltc_2;
	uniform RectAreaLight rectAreaLights[ NUM_RECT_AREA_LIGHTS ];
#endif
#if NUM_HEMI_LIGHTS > 0
	struct HemisphereLight {
		vec3 direction;
		vec3 skyColor;
		vec3 groundColor;
	};
	uniform HemisphereLight hemisphereLights[ NUM_HEMI_LIGHTS ];
	vec3 getHemisphereLightIrradiance( const in HemisphereLight hemiLight, const in vec3 normal ) {
		float dotNL = dot( normal, hemiLight.direction );
		float hemiDiffuseWeight = 0.5 * dotNL + 0.5;
		vec3 irradiance = mix( hemiLight.groundColor, hemiLight.skyColor, hemiDiffuseWeight );
		return irradiance;
	}
#endif`,ip=`#ifdef USE_ENVMAP
	vec3 getIBLIrradiance( const in vec3 normal ) {
		#ifdef ENVMAP_TYPE_CUBE_UV
			vec3 worldNormal = inverseTransformDirection( normal, viewMatrix );
			vec4 envMapColor = textureCubeUV( envMap, envMapRotation * worldNormal, 1.0 );
			return PI * envMapColor.rgb * envMapIntensity;
		#else
			return vec3( 0.0 );
		#endif
	}
	vec3 getIBLRadiance( const in vec3 viewDir, const in vec3 normal, const in float roughness ) {
		#ifdef ENVMAP_TYPE_CUBE_UV
			vec3 reflectVec = reflect( - viewDir, normal );
			reflectVec = normalize( mix( reflectVec, normal, roughness * roughness) );
			reflectVec = inverseTransformDirection( reflectVec, viewMatrix );
			vec4 envMapColor = textureCubeUV( envMap, envMapRotation * reflectVec, roughness );
			return envMapColor.rgb * envMapIntensity;
		#else
			return vec3( 0.0 );
		#endif
	}
	#ifdef USE_ANISOTROPY
		vec3 getIBLAnisotropyRadiance( const in vec3 viewDir, const in vec3 normal, const in float roughness, const in vec3 bitangent, const in float anisotropy ) {
			#ifdef ENVMAP_TYPE_CUBE_UV
				vec3 bentNormal = cross( bitangent, viewDir );
				bentNormal = normalize( cross( bentNormal, bitangent ) );
				bentNormal = normalize( mix( bentNormal, normal, pow2( pow2( 1.0 - anisotropy * ( 1.0 - roughness ) ) ) ) );
				return getIBLRadiance( viewDir, bentNormal, roughness );
			#else
				return vec3( 0.0 );
			#endif
		}
	#endif
#endif`,np=`ToonMaterial material;
material.diffuseColor = diffuseColor.rgb;`,sp=`varying vec3 vViewPosition;
struct ToonMaterial {
	vec3 diffuseColor;
};
void RE_Direct_Toon( const in IncidentLight directLight, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in ToonMaterial material, inout ReflectedLight reflectedLight ) {
	vec3 irradiance = getGradientIrradiance( geometryNormal, directLight.direction ) * directLight.color;
	reflectedLight.directDiffuse += irradiance * BRDF_Lambert( material.diffuseColor );
}
void RE_IndirectDiffuse_Toon( const in vec3 irradiance, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in ToonMaterial material, inout ReflectedLight reflectedLight ) {
	reflectedLight.indirectDiffuse += irradiance * BRDF_Lambert( material.diffuseColor );
}
#define RE_Direct				RE_Direct_Toon
#define RE_IndirectDiffuse		RE_IndirectDiffuse_Toon`,rp=`BlinnPhongMaterial material;
material.diffuseColor = diffuseColor.rgb;
material.specularColor = specular;
material.specularShininess = shininess;
material.specularStrength = specularStrength;`,ap=`varying vec3 vViewPosition;
struct BlinnPhongMaterial {
	vec3 diffuseColor;
	vec3 specularColor;
	float specularShininess;
	float specularStrength;
};
void RE_Direct_BlinnPhong( const in IncidentLight directLight, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in BlinnPhongMaterial material, inout ReflectedLight reflectedLight ) {
	float dotNL = saturate( dot( geometryNormal, directLight.direction ) );
	vec3 irradiance = dotNL * directLight.color;
	reflectedLight.directDiffuse += irradiance * BRDF_Lambert( material.diffuseColor );
	reflectedLight.directSpecular += irradiance * BRDF_BlinnPhong( directLight.direction, geometryViewDir, geometryNormal, material.specularColor, material.specularShininess ) * material.specularStrength;
}
void RE_IndirectDiffuse_BlinnPhong( const in vec3 irradiance, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in BlinnPhongMaterial material, inout ReflectedLight reflectedLight ) {
	reflectedLight.indirectDiffuse += irradiance * BRDF_Lambert( material.diffuseColor );
}
#define RE_Direct				RE_Direct_BlinnPhong
#define RE_IndirectDiffuse		RE_IndirectDiffuse_BlinnPhong`,op=`PhysicalMaterial material;
material.diffuseColor = diffuseColor.rgb * ( 1.0 - metalnessFactor );
vec3 dxy = max( abs( dFdx( nonPerturbedNormal ) ), abs( dFdy( nonPerturbedNormal ) ) );
float geometryRoughness = max( max( dxy.x, dxy.y ), dxy.z );
material.roughness = max( roughnessFactor, 0.0525 );material.roughness += geometryRoughness;
material.roughness = min( material.roughness, 1.0 );
#ifdef IOR
	material.ior = ior;
	#ifdef USE_SPECULAR
		float specularIntensityFactor = specularIntensity;
		vec3 specularColorFactor = specularColor;
		#ifdef USE_SPECULAR_COLORMAP
			specularColorFactor *= texture2D( specularColorMap, vSpecularColorMapUv ).rgb;
		#endif
		#ifdef USE_SPECULAR_INTENSITYMAP
			specularIntensityFactor *= texture2D( specularIntensityMap, vSpecularIntensityMapUv ).a;
		#endif
		material.specularF90 = mix( specularIntensityFactor, 1.0, metalnessFactor );
	#else
		float specularIntensityFactor = 1.0;
		vec3 specularColorFactor = vec3( 1.0 );
		material.specularF90 = 1.0;
	#endif
	material.specularColor = mix( min( pow2( ( material.ior - 1.0 ) / ( material.ior + 1.0 ) ) * specularColorFactor, vec3( 1.0 ) ) * specularIntensityFactor, diffuseColor.rgb, metalnessFactor );
#else
	material.specularColor = mix( vec3( 0.04 ), diffuseColor.rgb, metalnessFactor );
	material.specularF90 = 1.0;
#endif
#ifdef USE_CLEARCOAT
	material.clearcoat = clearcoat;
	material.clearcoatRoughness = clearcoatRoughness;
	material.clearcoatF0 = vec3( 0.04 );
	material.clearcoatF90 = 1.0;
	#ifdef USE_CLEARCOATMAP
		material.clearcoat *= texture2D( clearcoatMap, vClearcoatMapUv ).x;
	#endif
	#ifdef USE_CLEARCOAT_ROUGHNESSMAP
		material.clearcoatRoughness *= texture2D( clearcoatRoughnessMap, vClearcoatRoughnessMapUv ).y;
	#endif
	material.clearcoat = saturate( material.clearcoat );	material.clearcoatRoughness = max( material.clearcoatRoughness, 0.0525 );
	material.clearcoatRoughness += geometryRoughness;
	material.clearcoatRoughness = min( material.clearcoatRoughness, 1.0 );
#endif
#ifdef USE_DISPERSION
	material.dispersion = dispersion;
#endif
#ifdef USE_IRIDESCENCE
	material.iridescence = iridescence;
	material.iridescenceIOR = iridescenceIOR;
	#ifdef USE_IRIDESCENCEMAP
		material.iridescence *= texture2D( iridescenceMap, vIridescenceMapUv ).r;
	#endif
	#ifdef USE_IRIDESCENCE_THICKNESSMAP
		material.iridescenceThickness = (iridescenceThicknessMaximum - iridescenceThicknessMinimum) * texture2D( iridescenceThicknessMap, vIridescenceThicknessMapUv ).g + iridescenceThicknessMinimum;
	#else
		material.iridescenceThickness = iridescenceThicknessMaximum;
	#endif
#endif
#ifdef USE_SHEEN
	material.sheenColor = sheenColor;
	#ifdef USE_SHEEN_COLORMAP
		material.sheenColor *= texture2D( sheenColorMap, vSheenColorMapUv ).rgb;
	#endif
	material.sheenRoughness = clamp( sheenRoughness, 0.07, 1.0 );
	#ifdef USE_SHEEN_ROUGHNESSMAP
		material.sheenRoughness *= texture2D( sheenRoughnessMap, vSheenRoughnessMapUv ).a;
	#endif
#endif
#ifdef USE_ANISOTROPY
	#ifdef USE_ANISOTROPYMAP
		mat2 anisotropyMat = mat2( anisotropyVector.x, anisotropyVector.y, - anisotropyVector.y, anisotropyVector.x );
		vec3 anisotropyPolar = texture2D( anisotropyMap, vAnisotropyMapUv ).rgb;
		vec2 anisotropyV = anisotropyMat * normalize( 2.0 * anisotropyPolar.rg - vec2( 1.0 ) ) * anisotropyPolar.b;
	#else
		vec2 anisotropyV = anisotropyVector;
	#endif
	material.anisotropy = length( anisotropyV );
	if( material.anisotropy == 0.0 ) {
		anisotropyV = vec2( 1.0, 0.0 );
	} else {
		anisotropyV /= material.anisotropy;
		material.anisotropy = saturate( material.anisotropy );
	}
	material.alphaT = mix( pow2( material.roughness ), 1.0, pow2( material.anisotropy ) );
	material.anisotropyT = tbn[ 0 ] * anisotropyV.x + tbn[ 1 ] * anisotropyV.y;
	material.anisotropyB = tbn[ 1 ] * anisotropyV.x - tbn[ 0 ] * anisotropyV.y;
#endif`,lp=`struct PhysicalMaterial {
	vec3 diffuseColor;
	float roughness;
	vec3 specularColor;
	float specularF90;
	float dispersion;
	#ifdef USE_CLEARCOAT
		float clearcoat;
		float clearcoatRoughness;
		vec3 clearcoatF0;
		float clearcoatF90;
	#endif
	#ifdef USE_IRIDESCENCE
		float iridescence;
		float iridescenceIOR;
		float iridescenceThickness;
		vec3 iridescenceFresnel;
		vec3 iridescenceF0;
	#endif
	#ifdef USE_SHEEN
		vec3 sheenColor;
		float sheenRoughness;
	#endif
	#ifdef IOR
		float ior;
	#endif
	#ifdef USE_TRANSMISSION
		float transmission;
		float transmissionAlpha;
		float thickness;
		float attenuationDistance;
		vec3 attenuationColor;
	#endif
	#ifdef USE_ANISOTROPY
		float anisotropy;
		float alphaT;
		vec3 anisotropyT;
		vec3 anisotropyB;
	#endif
};
vec3 clearcoatSpecularDirect = vec3( 0.0 );
vec3 clearcoatSpecularIndirect = vec3( 0.0 );
vec3 sheenSpecularDirect = vec3( 0.0 );
vec3 sheenSpecularIndirect = vec3(0.0 );
vec3 Schlick_to_F0( const in vec3 f, const in float f90, const in float dotVH ) {
    float x = clamp( 1.0 - dotVH, 0.0, 1.0 );
    float x2 = x * x;
    float x5 = clamp( x * x2 * x2, 0.0, 0.9999 );
    return ( f - vec3( f90 ) * x5 ) / ( 1.0 - x5 );
}
float V_GGX_SmithCorrelated( const in float alpha, const in float dotNL, const in float dotNV ) {
	float a2 = pow2( alpha );
	float gv = dotNL * sqrt( a2 + ( 1.0 - a2 ) * pow2( dotNV ) );
	float gl = dotNV * sqrt( a2 + ( 1.0 - a2 ) * pow2( dotNL ) );
	return 0.5 / max( gv + gl, EPSILON );
}
float D_GGX( const in float alpha, const in float dotNH ) {
	float a2 = pow2( alpha );
	float denom = pow2( dotNH ) * ( a2 - 1.0 ) + 1.0;
	return RECIPROCAL_PI * a2 / pow2( denom );
}
#ifdef USE_ANISOTROPY
	float V_GGX_SmithCorrelated_Anisotropic( const in float alphaT, const in float alphaB, const in float dotTV, const in float dotBV, const in float dotTL, const in float dotBL, const in float dotNV, const in float dotNL ) {
		float gv = dotNL * length( vec3( alphaT * dotTV, alphaB * dotBV, dotNV ) );
		float gl = dotNV * length( vec3( alphaT * dotTL, alphaB * dotBL, dotNL ) );
		float v = 0.5 / ( gv + gl );
		return saturate(v);
	}
	float D_GGX_Anisotropic( const in float alphaT, const in float alphaB, const in float dotNH, const in float dotTH, const in float dotBH ) {
		float a2 = alphaT * alphaB;
		highp vec3 v = vec3( alphaB * dotTH, alphaT * dotBH, a2 * dotNH );
		highp float v2 = dot( v, v );
		float w2 = a2 / v2;
		return RECIPROCAL_PI * a2 * pow2 ( w2 );
	}
#endif
#ifdef USE_CLEARCOAT
	vec3 BRDF_GGX_Clearcoat( const in vec3 lightDir, const in vec3 viewDir, const in vec3 normal, const in PhysicalMaterial material) {
		vec3 f0 = material.clearcoatF0;
		float f90 = material.clearcoatF90;
		float roughness = material.clearcoatRoughness;
		float alpha = pow2( roughness );
		vec3 halfDir = normalize( lightDir + viewDir );
		float dotNL = saturate( dot( normal, lightDir ) );
		float dotNV = saturate( dot( normal, viewDir ) );
		float dotNH = saturate( dot( normal, halfDir ) );
		float dotVH = saturate( dot( viewDir, halfDir ) );
		vec3 F = F_Schlick( f0, f90, dotVH );
		float V = V_GGX_SmithCorrelated( alpha, dotNL, dotNV );
		float D = D_GGX( alpha, dotNH );
		return F * ( V * D );
	}
#endif
vec3 BRDF_GGX( const in vec3 lightDir, const in vec3 viewDir, const in vec3 normal, const in PhysicalMaterial material ) {
	vec3 f0 = material.specularColor;
	float f90 = material.specularF90;
	float roughness = material.roughness;
	float alpha = pow2( roughness );
	vec3 halfDir = normalize( lightDir + viewDir );
	float dotNL = saturate( dot( normal, lightDir ) );
	float dotNV = saturate( dot( normal, viewDir ) );
	float dotNH = saturate( dot( normal, halfDir ) );
	float dotVH = saturate( dot( viewDir, halfDir ) );
	vec3 F = F_Schlick( f0, f90, dotVH );
	#ifdef USE_IRIDESCENCE
		F = mix( F, material.iridescenceFresnel, material.iridescence );
	#endif
	#ifdef USE_ANISOTROPY
		float dotTL = dot( material.anisotropyT, lightDir );
		float dotTV = dot( material.anisotropyT, viewDir );
		float dotTH = dot( material.anisotropyT, halfDir );
		float dotBL = dot( material.anisotropyB, lightDir );
		float dotBV = dot( material.anisotropyB, viewDir );
		float dotBH = dot( material.anisotropyB, halfDir );
		float V = V_GGX_SmithCorrelated_Anisotropic( material.alphaT, alpha, dotTV, dotBV, dotTL, dotBL, dotNV, dotNL );
		float D = D_GGX_Anisotropic( material.alphaT, alpha, dotNH, dotTH, dotBH );
	#else
		float V = V_GGX_SmithCorrelated( alpha, dotNL, dotNV );
		float D = D_GGX( alpha, dotNH );
	#endif
	return F * ( V * D );
}
vec2 LTC_Uv( const in vec3 N, const in vec3 V, const in float roughness ) {
	const float LUT_SIZE = 64.0;
	const float LUT_SCALE = ( LUT_SIZE - 1.0 ) / LUT_SIZE;
	const float LUT_BIAS = 0.5 / LUT_SIZE;
	float dotNV = saturate( dot( N, V ) );
	vec2 uv = vec2( roughness, sqrt( 1.0 - dotNV ) );
	uv = uv * LUT_SCALE + LUT_BIAS;
	return uv;
}
float LTC_ClippedSphereFormFactor( const in vec3 f ) {
	float l = length( f );
	return max( ( l * l + f.z ) / ( l + 1.0 ), 0.0 );
}
vec3 LTC_EdgeVectorFormFactor( const in vec3 v1, const in vec3 v2 ) {
	float x = dot( v1, v2 );
	float y = abs( x );
	float a = 0.8543985 + ( 0.4965155 + 0.0145206 * y ) * y;
	float b = 3.4175940 + ( 4.1616724 + y ) * y;
	float v = a / b;
	float theta_sintheta = ( x > 0.0 ) ? v : 0.5 * inversesqrt( max( 1.0 - x * x, 1e-7 ) ) - v;
	return cross( v1, v2 ) * theta_sintheta;
}
vec3 LTC_Evaluate( const in vec3 N, const in vec3 V, const in vec3 P, const in mat3 mInv, const in vec3 rectCoords[ 4 ] ) {
	vec3 v1 = rectCoords[ 1 ] - rectCoords[ 0 ];
	vec3 v2 = rectCoords[ 3 ] - rectCoords[ 0 ];
	vec3 lightNormal = cross( v1, v2 );
	if( dot( lightNormal, P - rectCoords[ 0 ] ) < 0.0 ) return vec3( 0.0 );
	vec3 T1, T2;
	T1 = normalize( V - N * dot( V, N ) );
	T2 = - cross( N, T1 );
	mat3 mat = mInv * transposeMat3( mat3( T1, T2, N ) );
	vec3 coords[ 4 ];
	coords[ 0 ] = mat * ( rectCoords[ 0 ] - P );
	coords[ 1 ] = mat * ( rectCoords[ 1 ] - P );
	coords[ 2 ] = mat * ( rectCoords[ 2 ] - P );
	coords[ 3 ] = mat * ( rectCoords[ 3 ] - P );
	coords[ 0 ] = normalize( coords[ 0 ] );
	coords[ 1 ] = normalize( coords[ 1 ] );
	coords[ 2 ] = normalize( coords[ 2 ] );
	coords[ 3 ] = normalize( coords[ 3 ] );
	vec3 vectorFormFactor = vec3( 0.0 );
	vectorFormFactor += LTC_EdgeVectorFormFactor( coords[ 0 ], coords[ 1 ] );
	vectorFormFactor += LTC_EdgeVectorFormFactor( coords[ 1 ], coords[ 2 ] );
	vectorFormFactor += LTC_EdgeVectorFormFactor( coords[ 2 ], coords[ 3 ] );
	vectorFormFactor += LTC_EdgeVectorFormFactor( coords[ 3 ], coords[ 0 ] );
	float result = LTC_ClippedSphereFormFactor( vectorFormFactor );
	return vec3( result );
}
#if defined( USE_SHEEN )
float D_Charlie( float roughness, float dotNH ) {
	float alpha = pow2( roughness );
	float invAlpha = 1.0 / alpha;
	float cos2h = dotNH * dotNH;
	float sin2h = max( 1.0 - cos2h, 0.0078125 );
	return ( 2.0 + invAlpha ) * pow( sin2h, invAlpha * 0.5 ) / ( 2.0 * PI );
}
float V_Neubelt( float dotNV, float dotNL ) {
	return saturate( 1.0 / ( 4.0 * ( dotNL + dotNV - dotNL * dotNV ) ) );
}
vec3 BRDF_Sheen( const in vec3 lightDir, const in vec3 viewDir, const in vec3 normal, vec3 sheenColor, const in float sheenRoughness ) {
	vec3 halfDir = normalize( lightDir + viewDir );
	float dotNL = saturate( dot( normal, lightDir ) );
	float dotNV = saturate( dot( normal, viewDir ) );
	float dotNH = saturate( dot( normal, halfDir ) );
	float D = D_Charlie( sheenRoughness, dotNH );
	float V = V_Neubelt( dotNV, dotNL );
	return sheenColor * ( D * V );
}
#endif
float IBLSheenBRDF( const in vec3 normal, const in vec3 viewDir, const in float roughness ) {
	float dotNV = saturate( dot( normal, viewDir ) );
	float r2 = roughness * roughness;
	float a = roughness < 0.25 ? -339.2 * r2 + 161.4 * roughness - 25.9 : -8.48 * r2 + 14.3 * roughness - 9.95;
	float b = roughness < 0.25 ? 44.0 * r2 - 23.7 * roughness + 3.26 : 1.97 * r2 - 3.27 * roughness + 0.72;
	float DG = exp( a * dotNV + b ) + ( roughness < 0.25 ? 0.0 : 0.1 * ( roughness - 0.25 ) );
	return saturate( DG * RECIPROCAL_PI );
}
vec2 DFGApprox( const in vec3 normal, const in vec3 viewDir, const in float roughness ) {
	float dotNV = saturate( dot( normal, viewDir ) );
	const vec4 c0 = vec4( - 1, - 0.0275, - 0.572, 0.022 );
	const vec4 c1 = vec4( 1, 0.0425, 1.04, - 0.04 );
	vec4 r = roughness * c0 + c1;
	float a004 = min( r.x * r.x, exp2( - 9.28 * dotNV ) ) * r.x + r.y;
	vec2 fab = vec2( - 1.04, 1.04 ) * a004 + r.zw;
	return fab;
}
vec3 EnvironmentBRDF( const in vec3 normal, const in vec3 viewDir, const in vec3 specularColor, const in float specularF90, const in float roughness ) {
	vec2 fab = DFGApprox( normal, viewDir, roughness );
	return specularColor * fab.x + specularF90 * fab.y;
}
#ifdef USE_IRIDESCENCE
void computeMultiscatteringIridescence( const in vec3 normal, const in vec3 viewDir, const in vec3 specularColor, const in float specularF90, const in float iridescence, const in vec3 iridescenceF0, const in float roughness, inout vec3 singleScatter, inout vec3 multiScatter ) {
#else
void computeMultiscattering( const in vec3 normal, const in vec3 viewDir, const in vec3 specularColor, const in float specularF90, const in float roughness, inout vec3 singleScatter, inout vec3 multiScatter ) {
#endif
	vec2 fab = DFGApprox( normal, viewDir, roughness );
	#ifdef USE_IRIDESCENCE
		vec3 Fr = mix( specularColor, iridescenceF0, iridescence );
	#else
		vec3 Fr = specularColor;
	#endif
	vec3 FssEss = Fr * fab.x + specularF90 * fab.y;
	float Ess = fab.x + fab.y;
	float Ems = 1.0 - Ess;
	vec3 Favg = Fr + ( 1.0 - Fr ) * 0.047619;	vec3 Fms = FssEss * Favg / ( 1.0 - Ems * Favg );
	singleScatter += FssEss;
	multiScatter += Fms * Ems;
}
#if NUM_RECT_AREA_LIGHTS > 0
	void RE_Direct_RectArea_Physical( const in RectAreaLight rectAreaLight, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in PhysicalMaterial material, inout ReflectedLight reflectedLight ) {
		vec3 normal = geometryNormal;
		vec3 viewDir = geometryViewDir;
		vec3 position = geometryPosition;
		vec3 lightPos = rectAreaLight.position;
		vec3 halfWidth = rectAreaLight.halfWidth;
		vec3 halfHeight = rectAreaLight.halfHeight;
		vec3 lightColor = rectAreaLight.color;
		float roughness = material.roughness;
		vec3 rectCoords[ 4 ];
		rectCoords[ 0 ] = lightPos + halfWidth - halfHeight;		rectCoords[ 1 ] = lightPos - halfWidth - halfHeight;
		rectCoords[ 2 ] = lightPos - halfWidth + halfHeight;
		rectCoords[ 3 ] = lightPos + halfWidth + halfHeight;
		vec2 uv = LTC_Uv( normal, viewDir, roughness );
		vec4 t1 = texture2D( ltc_1, uv );
		vec4 t2 = texture2D( ltc_2, uv );
		mat3 mInv = mat3(
			vec3( t1.x, 0, t1.y ),
			vec3(    0, 1,    0 ),
			vec3( t1.z, 0, t1.w )
		);
		vec3 fresnel = ( material.specularColor * t2.x + ( vec3( 1.0 ) - material.specularColor ) * t2.y );
		reflectedLight.directSpecular += lightColor * fresnel * LTC_Evaluate( normal, viewDir, position, mInv, rectCoords );
		reflectedLight.directDiffuse += lightColor * material.diffuseColor * LTC_Evaluate( normal, viewDir, position, mat3( 1.0 ), rectCoords );
	}
#endif
void RE_Direct_Physical( const in IncidentLight directLight, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in PhysicalMaterial material, inout ReflectedLight reflectedLight ) {
	float dotNL = saturate( dot( geometryNormal, directLight.direction ) );
	vec3 irradiance = dotNL * directLight.color;
	#ifdef USE_CLEARCOAT
		float dotNLcc = saturate( dot( geometryClearcoatNormal, directLight.direction ) );
		vec3 ccIrradiance = dotNLcc * directLight.color;
		clearcoatSpecularDirect += ccIrradiance * BRDF_GGX_Clearcoat( directLight.direction, geometryViewDir, geometryClearcoatNormal, material );
	#endif
	#ifdef USE_SHEEN
		sheenSpecularDirect += irradiance * BRDF_Sheen( directLight.direction, geometryViewDir, geometryNormal, material.sheenColor, material.sheenRoughness );
	#endif
	reflectedLight.directSpecular += irradiance * BRDF_GGX( directLight.direction, geometryViewDir, geometryNormal, material );
	reflectedLight.directDiffuse += irradiance * BRDF_Lambert( material.diffuseColor );
}
void RE_IndirectDiffuse_Physical( const in vec3 irradiance, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in PhysicalMaterial material, inout ReflectedLight reflectedLight ) {
	reflectedLight.indirectDiffuse += irradiance * BRDF_Lambert( material.diffuseColor );
}
void RE_IndirectSpecular_Physical( const in vec3 radiance, const in vec3 irradiance, const in vec3 clearcoatRadiance, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in PhysicalMaterial material, inout ReflectedLight reflectedLight) {
	#ifdef USE_CLEARCOAT
		clearcoatSpecularIndirect += clearcoatRadiance * EnvironmentBRDF( geometryClearcoatNormal, geometryViewDir, material.clearcoatF0, material.clearcoatF90, material.clearcoatRoughness );
	#endif
	#ifdef USE_SHEEN
		sheenSpecularIndirect += irradiance * material.sheenColor * IBLSheenBRDF( geometryNormal, geometryViewDir, material.sheenRoughness );
	#endif
	vec3 singleScattering = vec3( 0.0 );
	vec3 multiScattering = vec3( 0.0 );
	vec3 cosineWeightedIrradiance = irradiance * RECIPROCAL_PI;
	#ifdef USE_IRIDESCENCE
		computeMultiscatteringIridescence( geometryNormal, geometryViewDir, material.specularColor, material.specularF90, material.iridescence, material.iridescenceFresnel, material.roughness, singleScattering, multiScattering );
	#else
		computeMultiscattering( geometryNormal, geometryViewDir, material.specularColor, material.specularF90, material.roughness, singleScattering, multiScattering );
	#endif
	vec3 totalScattering = singleScattering + multiScattering;
	vec3 diffuse = material.diffuseColor * ( 1.0 - max( max( totalScattering.r, totalScattering.g ), totalScattering.b ) );
	reflectedLight.indirectSpecular += radiance * singleScattering;
	reflectedLight.indirectSpecular += multiScattering * cosineWeightedIrradiance;
	reflectedLight.indirectDiffuse += diffuse * cosineWeightedIrradiance;
}
#define RE_Direct				RE_Direct_Physical
#define RE_Direct_RectArea		RE_Direct_RectArea_Physical
#define RE_IndirectDiffuse		RE_IndirectDiffuse_Physical
#define RE_IndirectSpecular		RE_IndirectSpecular_Physical
float computeSpecularOcclusion( const in float dotNV, const in float ambientOcclusion, const in float roughness ) {
	return saturate( pow( dotNV + ambientOcclusion, exp2( - 16.0 * roughness - 1.0 ) ) - 1.0 + ambientOcclusion );
}`,cp=`
vec3 geometryPosition = - vViewPosition;
vec3 geometryNormal = normal;
vec3 geometryViewDir = ( isOrthographic ) ? vec3( 0, 0, 1 ) : normalize( vViewPosition );
vec3 geometryClearcoatNormal = vec3( 0.0 );
#ifdef USE_CLEARCOAT
	geometryClearcoatNormal = clearcoatNormal;
#endif
#ifdef USE_IRIDESCENCE
	float dotNVi = saturate( dot( normal, geometryViewDir ) );
	if ( material.iridescenceThickness == 0.0 ) {
		material.iridescence = 0.0;
	} else {
		material.iridescence = saturate( material.iridescence );
	}
	if ( material.iridescence > 0.0 ) {
		material.iridescenceFresnel = evalIridescence( 1.0, material.iridescenceIOR, dotNVi, material.iridescenceThickness, material.specularColor );
		material.iridescenceF0 = Schlick_to_F0( material.iridescenceFresnel, 1.0, dotNVi );
	}
#endif
IncidentLight directLight;
#if ( NUM_POINT_LIGHTS > 0 ) && defined( RE_Direct )
	PointLight pointLight;
	#if defined( USE_SHADOWMAP ) && NUM_POINT_LIGHT_SHADOWS > 0
	PointLightShadow pointLightShadow;
	#endif
	#pragma unroll_loop_start
	for ( int i = 0; i < NUM_POINT_LIGHTS; i ++ ) {
		pointLight = pointLights[ i ];
		getPointLightInfo( pointLight, geometryPosition, directLight );
		#if defined( USE_SHADOWMAP ) && ( UNROLLED_LOOP_INDEX < NUM_POINT_LIGHT_SHADOWS )
		pointLightShadow = pointLightShadows[ i ];
		directLight.color *= ( directLight.visible && receiveShadow ) ? getPointShadow( pointShadowMap[ i ], pointLightShadow.shadowMapSize, pointLightShadow.shadowIntensity, pointLightShadow.shadowBias, pointLightShadow.shadowRadius, vPointShadowCoord[ i ], pointLightShadow.shadowCameraNear, pointLightShadow.shadowCameraFar ) : 1.0;
		#endif
		RE_Direct( directLight, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight );
	}
	#pragma unroll_loop_end
#endif
#if ( NUM_SPOT_LIGHTS > 0 ) && defined( RE_Direct )
	SpotLight spotLight;
	vec4 spotColor;
	vec3 spotLightCoord;
	bool inSpotLightMap;
	#if defined( USE_SHADOWMAP ) && NUM_SPOT_LIGHT_SHADOWS > 0
	SpotLightShadow spotLightShadow;
	#endif
	#pragma unroll_loop_start
	for ( int i = 0; i < NUM_SPOT_LIGHTS; i ++ ) {
		spotLight = spotLights[ i ];
		getSpotLightInfo( spotLight, geometryPosition, directLight );
		#if ( UNROLLED_LOOP_INDEX < NUM_SPOT_LIGHT_SHADOWS_WITH_MAPS )
		#define SPOT_LIGHT_MAP_INDEX UNROLLED_LOOP_INDEX
		#elif ( UNROLLED_LOOP_INDEX < NUM_SPOT_LIGHT_SHADOWS )
		#define SPOT_LIGHT_MAP_INDEX NUM_SPOT_LIGHT_MAPS
		#else
		#define SPOT_LIGHT_MAP_INDEX ( UNROLLED_LOOP_INDEX - NUM_SPOT_LIGHT_SHADOWS + NUM_SPOT_LIGHT_SHADOWS_WITH_MAPS )
		#endif
		#if ( SPOT_LIGHT_MAP_INDEX < NUM_SPOT_LIGHT_MAPS )
			spotLightCoord = vSpotLightCoord[ i ].xyz / vSpotLightCoord[ i ].w;
			inSpotLightMap = all( lessThan( abs( spotLightCoord * 2. - 1. ), vec3( 1.0 ) ) );
			spotColor = texture2D( spotLightMap[ SPOT_LIGHT_MAP_INDEX ], spotLightCoord.xy );
			directLight.color = inSpotLightMap ? directLight.color * spotColor.rgb : directLight.color;
		#endif
		#undef SPOT_LIGHT_MAP_INDEX
		#if defined( USE_SHADOWMAP ) && ( UNROLLED_LOOP_INDEX < NUM_SPOT_LIGHT_SHADOWS )
		spotLightShadow = spotLightShadows[ i ];
		directLight.color *= ( directLight.visible && receiveShadow ) ? getShadow( spotShadowMap[ i ], spotLightShadow.shadowMapSize, spotLightShadow.shadowIntensity, spotLightShadow.shadowBias, spotLightShadow.shadowRadius, vSpotLightCoord[ i ] ) : 1.0;
		#endif
		RE_Direct( directLight, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight );
	}
	#pragma unroll_loop_end
#endif
#if ( NUM_DIR_LIGHTS > 0 ) && defined( RE_Direct )
	DirectionalLight directionalLight;
	#if defined( USE_SHADOWMAP ) && NUM_DIR_LIGHT_SHADOWS > 0
	DirectionalLightShadow directionalLightShadow;
	#endif
	#pragma unroll_loop_start
	for ( int i = 0; i < NUM_DIR_LIGHTS; i ++ ) {
		directionalLight = directionalLights[ i ];
		getDirectionalLightInfo( directionalLight, directLight );
		#if defined( USE_SHADOWMAP ) && ( UNROLLED_LOOP_INDEX < NUM_DIR_LIGHT_SHADOWS )
		directionalLightShadow = directionalLightShadows[ i ];
		directLight.color *= ( directLight.visible && receiveShadow ) ? getShadow( directionalShadowMap[ i ], directionalLightShadow.shadowMapSize, directionalLightShadow.shadowIntensity, directionalLightShadow.shadowBias, directionalLightShadow.shadowRadius, vDirectionalShadowCoord[ i ] ) : 1.0;
		#endif
		RE_Direct( directLight, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight );
	}
	#pragma unroll_loop_end
#endif
#if ( NUM_RECT_AREA_LIGHTS > 0 ) && defined( RE_Direct_RectArea )
	RectAreaLight rectAreaLight;
	#pragma unroll_loop_start
	for ( int i = 0; i < NUM_RECT_AREA_LIGHTS; i ++ ) {
		rectAreaLight = rectAreaLights[ i ];
		RE_Direct_RectArea( rectAreaLight, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight );
	}
	#pragma unroll_loop_end
#endif
#if defined( RE_IndirectDiffuse )
	vec3 iblIrradiance = vec3( 0.0 );
	vec3 irradiance = getAmbientLightIrradiance( ambientLightColor );
	#if defined( USE_LIGHT_PROBES )
		irradiance += getLightProbeIrradiance( lightProbe, geometryNormal );
	#endif
	#if ( NUM_HEMI_LIGHTS > 0 )
		#pragma unroll_loop_start
		for ( int i = 0; i < NUM_HEMI_LIGHTS; i ++ ) {
			irradiance += getHemisphereLightIrradiance( hemisphereLights[ i ], geometryNormal );
		}
		#pragma unroll_loop_end
	#endif
#endif
#if defined( RE_IndirectSpecular )
	vec3 radiance = vec3( 0.0 );
	vec3 clearcoatRadiance = vec3( 0.0 );
#endif`,hp=`#if defined( RE_IndirectDiffuse )
	#ifdef USE_LIGHTMAP
		vec4 lightMapTexel = texture2D( lightMap, vLightMapUv );
		vec3 lightMapIrradiance = lightMapTexel.rgb * lightMapIntensity;
		irradiance += lightMapIrradiance;
	#endif
	#if defined( USE_ENVMAP ) && defined( STANDARD ) && defined( ENVMAP_TYPE_CUBE_UV )
		iblIrradiance += getIBLIrradiance( geometryNormal );
	#endif
#endif
#if defined( USE_ENVMAP ) && defined( RE_IndirectSpecular )
	#ifdef USE_ANISOTROPY
		radiance += getIBLAnisotropyRadiance( geometryViewDir, geometryNormal, material.roughness, material.anisotropyB, material.anisotropy );
	#else
		radiance += getIBLRadiance( geometryViewDir, geometryNormal, material.roughness );
	#endif
	#ifdef USE_CLEARCOAT
		clearcoatRadiance += getIBLRadiance( geometryViewDir, geometryClearcoatNormal, material.clearcoatRoughness );
	#endif
#endif`,up=`#if defined( RE_IndirectDiffuse )
	RE_IndirectDiffuse( irradiance, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight );
#endif
#if defined( RE_IndirectSpecular )
	RE_IndirectSpecular( radiance, iblIrradiance, clearcoatRadiance, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight );
#endif`,dp=`#if defined( USE_LOGDEPTHBUF )
	gl_FragDepth = vIsPerspective == 0.0 ? gl_FragCoord.z : log2( vFragDepth ) * logDepthBufFC * 0.5;
#endif`,fp=`#if defined( USE_LOGDEPTHBUF )
	uniform float logDepthBufFC;
	varying float vFragDepth;
	varying float vIsPerspective;
#endif`,pp=`#ifdef USE_LOGDEPTHBUF
	varying float vFragDepth;
	varying float vIsPerspective;
#endif`,mp=`#ifdef USE_LOGDEPTHBUF
	vFragDepth = 1.0 + gl_Position.w;
	vIsPerspective = float( isPerspectiveMatrix( projectionMatrix ) );
#endif`,gp=`#ifdef USE_MAP
	vec4 sampledDiffuseColor = texture2D( map, vMapUv );
	#ifdef DECODE_VIDEO_TEXTURE
		sampledDiffuseColor = sRGBTransferEOTF( sampledDiffuseColor );
	#endif
	diffuseColor *= sampledDiffuseColor;
#endif`,vp=`#ifdef USE_MAP
	uniform sampler2D map;
#endif`,xp=`#if defined( USE_MAP ) || defined( USE_ALPHAMAP )
	#if defined( USE_POINTS_UV )
		vec2 uv = vUv;
	#else
		vec2 uv = ( uvTransform * vec3( gl_PointCoord.x, 1.0 - gl_PointCoord.y, 1 ) ).xy;
	#endif
#endif
#ifdef USE_MAP
	diffuseColor *= texture2D( map, uv );
#endif
#ifdef USE_ALPHAMAP
	diffuseColor.a *= texture2D( alphaMap, uv ).g;
#endif`,_p=`#if defined( USE_POINTS_UV )
	varying vec2 vUv;
#else
	#if defined( USE_MAP ) || defined( USE_ALPHAMAP )
		uniform mat3 uvTransform;
	#endif
#endif
#ifdef USE_MAP
	uniform sampler2D map;
#endif
#ifdef USE_ALPHAMAP
	uniform sampler2D alphaMap;
#endif`,yp=`float metalnessFactor = metalness;
#ifdef USE_METALNESSMAP
	vec4 texelMetalness = texture2D( metalnessMap, vMetalnessMapUv );
	metalnessFactor *= texelMetalness.b;
#endif`,Mp=`#ifdef USE_METALNESSMAP
	uniform sampler2D metalnessMap;
#endif`,wp=`#ifdef USE_INSTANCING_MORPH
	float morphTargetInfluences[ MORPHTARGETS_COUNT ];
	float morphTargetBaseInfluence = texelFetch( morphTexture, ivec2( 0, gl_InstanceID ), 0 ).r;
	for ( int i = 0; i < MORPHTARGETS_COUNT; i ++ ) {
		morphTargetInfluences[i] =  texelFetch( morphTexture, ivec2( i + 1, gl_InstanceID ), 0 ).r;
	}
#endif`,Sp=`#if defined( USE_MORPHCOLORS )
	vColor *= morphTargetBaseInfluence;
	for ( int i = 0; i < MORPHTARGETS_COUNT; i ++ ) {
		#if defined( USE_COLOR_ALPHA )
			if ( morphTargetInfluences[ i ] != 0.0 ) vColor += getMorph( gl_VertexID, i, 2 ) * morphTargetInfluences[ i ];
		#elif defined( USE_COLOR )
			if ( morphTargetInfluences[ i ] != 0.0 ) vColor += getMorph( gl_VertexID, i, 2 ).rgb * morphTargetInfluences[ i ];
		#endif
	}
#endif`,bp=`#ifdef USE_MORPHNORMALS
	objectNormal *= morphTargetBaseInfluence;
	for ( int i = 0; i < MORPHTARGETS_COUNT; i ++ ) {
		if ( morphTargetInfluences[ i ] != 0.0 ) objectNormal += getMorph( gl_VertexID, i, 1 ).xyz * morphTargetInfluences[ i ];
	}
#endif`,Tp=`#ifdef USE_MORPHTARGETS
	#ifndef USE_INSTANCING_MORPH
		uniform float morphTargetBaseInfluence;
		uniform float morphTargetInfluences[ MORPHTARGETS_COUNT ];
	#endif
	uniform sampler2DArray morphTargetsTexture;
	uniform ivec2 morphTargetsTextureSize;
	vec4 getMorph( const in int vertexIndex, const in int morphTargetIndex, const in int offset ) {
		int texelIndex = vertexIndex * MORPHTARGETS_TEXTURE_STRIDE + offset;
		int y = texelIndex / morphTargetsTextureSize.x;
		int x = texelIndex - y * morphTargetsTextureSize.x;
		ivec3 morphUV = ivec3( x, y, morphTargetIndex );
		return texelFetch( morphTargetsTexture, morphUV, 0 );
	}
#endif`,Ap=`#ifdef USE_MORPHTARGETS
	transformed *= morphTargetBaseInfluence;
	for ( int i = 0; i < MORPHTARGETS_COUNT; i ++ ) {
		if ( morphTargetInfluences[ i ] != 0.0 ) transformed += getMorph( gl_VertexID, i, 0 ).xyz * morphTargetInfluences[ i ];
	}
#endif`,Ep=`float faceDirection = gl_FrontFacing ? 1.0 : - 1.0;
#ifdef FLAT_SHADED
	vec3 fdx = dFdx( vViewPosition );
	vec3 fdy = dFdy( vViewPosition );
	vec3 normal = normalize( cross( fdx, fdy ) );
#else
	vec3 normal = normalize( vNormal );
	#ifdef DOUBLE_SIDED
		normal *= faceDirection;
	#endif
#endif
#if defined( USE_NORMALMAP_TANGENTSPACE ) || defined( USE_CLEARCOAT_NORMALMAP ) || defined( USE_ANISOTROPY )
	#ifdef USE_TANGENT
		mat3 tbn = mat3( normalize( vTangent ), normalize( vBitangent ), normal );
	#else
		mat3 tbn = getTangentFrame( - vViewPosition, normal,
		#if defined( USE_NORMALMAP )
			vNormalMapUv
		#elif defined( USE_CLEARCOAT_NORMALMAP )
			vClearcoatNormalMapUv
		#else
			vUv
		#endif
		);
	#endif
	#if defined( DOUBLE_SIDED ) && ! defined( FLAT_SHADED )
		tbn[0] *= faceDirection;
		tbn[1] *= faceDirection;
	#endif
#endif
#ifdef USE_CLEARCOAT_NORMALMAP
	#ifdef USE_TANGENT
		mat3 tbn2 = mat3( normalize( vTangent ), normalize( vBitangent ), normal );
	#else
		mat3 tbn2 = getTangentFrame( - vViewPosition, normal, vClearcoatNormalMapUv );
	#endif
	#if defined( DOUBLE_SIDED ) && ! defined( FLAT_SHADED )
		tbn2[0] *= faceDirection;
		tbn2[1] *= faceDirection;
	#endif
#endif
vec3 nonPerturbedNormal = normal;`,Cp=`#ifdef USE_NORMALMAP_OBJECTSPACE
	normal = texture2D( normalMap, vNormalMapUv ).xyz * 2.0 - 1.0;
	#ifdef FLIP_SIDED
		normal = - normal;
	#endif
	#ifdef DOUBLE_SIDED
		normal = normal * faceDirection;
	#endif
	normal = normalize( normalMatrix * normal );
#elif defined( USE_NORMALMAP_TANGENTSPACE )
	vec3 mapN = texture2D( normalMap, vNormalMapUv ).xyz * 2.0 - 1.0;
	mapN.xy *= normalScale;
	normal = normalize( tbn * mapN );
#elif defined( USE_BUMPMAP )
	normal = perturbNormalArb( - vViewPosition, normal, dHdxy_fwd(), faceDirection );
#endif`,Rp=`#ifndef FLAT_SHADED
	varying vec3 vNormal;
	#ifdef USE_TANGENT
		varying vec3 vTangent;
		varying vec3 vBitangent;
	#endif
#endif`,Ip=`#ifndef FLAT_SHADED
	varying vec3 vNormal;
	#ifdef USE_TANGENT
		varying vec3 vTangent;
		varying vec3 vBitangent;
	#endif
#endif`,Lp=`#ifndef FLAT_SHADED
	vNormal = normalize( transformedNormal );
	#ifdef USE_TANGENT
		vTangent = normalize( transformedTangent );
		vBitangent = normalize( cross( vNormal, vTangent ) * tangent.w );
	#endif
#endif`,Pp=`#ifdef USE_NORMALMAP
	uniform sampler2D normalMap;
	uniform vec2 normalScale;
#endif
#ifdef USE_NORMALMAP_OBJECTSPACE
	uniform mat3 normalMatrix;
#endif
#if ! defined ( USE_TANGENT ) && ( defined ( USE_NORMALMAP_TANGENTSPACE ) || defined ( USE_CLEARCOAT_NORMALMAP ) || defined( USE_ANISOTROPY ) )
	mat3 getTangentFrame( vec3 eye_pos, vec3 surf_norm, vec2 uv ) {
		vec3 q0 = dFdx( eye_pos.xyz );
		vec3 q1 = dFdy( eye_pos.xyz );
		vec2 st0 = dFdx( uv.st );
		vec2 st1 = dFdy( uv.st );
		vec3 N = surf_norm;
		vec3 q1perp = cross( q1, N );
		vec3 q0perp = cross( N, q0 );
		vec3 T = q1perp * st0.x + q0perp * st1.x;
		vec3 B = q1perp * st0.y + q0perp * st1.y;
		float det = max( dot( T, T ), dot( B, B ) );
		float scale = ( det == 0.0 ) ? 0.0 : inversesqrt( det );
		return mat3( T * scale, B * scale, N );
	}
#endif`,Dp=`#ifdef USE_CLEARCOAT
	vec3 clearcoatNormal = nonPerturbedNormal;
#endif`,Np=`#ifdef USE_CLEARCOAT_NORMALMAP
	vec3 clearcoatMapN = texture2D( clearcoatNormalMap, vClearcoatNormalMapUv ).xyz * 2.0 - 1.0;
	clearcoatMapN.xy *= clearcoatNormalScale;
	clearcoatNormal = normalize( tbn2 * clearcoatMapN );
#endif`,Up=`#ifdef USE_CLEARCOATMAP
	uniform sampler2D clearcoatMap;
#endif
#ifdef USE_CLEARCOAT_NORMALMAP
	uniform sampler2D clearcoatNormalMap;
	uniform vec2 clearcoatNormalScale;
#endif
#ifdef USE_CLEARCOAT_ROUGHNESSMAP
	uniform sampler2D clearcoatRoughnessMap;
#endif`,Fp=`#ifdef USE_IRIDESCENCEMAP
	uniform sampler2D iridescenceMap;
#endif
#ifdef USE_IRIDESCENCE_THICKNESSMAP
	uniform sampler2D iridescenceThicknessMap;
#endif`,Bp=`#ifdef OPAQUE
diffuseColor.a = 1.0;
#endif
#ifdef USE_TRANSMISSION
diffuseColor.a *= material.transmissionAlpha;
#endif
gl_FragColor = vec4( outgoingLight, diffuseColor.a );`,Op=`vec3 packNormalToRGB( const in vec3 normal ) {
	return normalize( normal ) * 0.5 + 0.5;
}
vec3 unpackRGBToNormal( const in vec3 rgb ) {
	return 2.0 * rgb.xyz - 1.0;
}
const float PackUpscale = 256. / 255.;const float UnpackDownscale = 255. / 256.;const float ShiftRight8 = 1. / 256.;
const float Inv255 = 1. / 255.;
const vec4 PackFactors = vec4( 1.0, 256.0, 256.0 * 256.0, 256.0 * 256.0 * 256.0 );
const vec2 UnpackFactors2 = vec2( UnpackDownscale, 1.0 / PackFactors.g );
const vec3 UnpackFactors3 = vec3( UnpackDownscale / PackFactors.rg, 1.0 / PackFactors.b );
const vec4 UnpackFactors4 = vec4( UnpackDownscale / PackFactors.rgb, 1.0 / PackFactors.a );
vec4 packDepthToRGBA( const in float v ) {
	if( v <= 0.0 )
		return vec4( 0., 0., 0., 0. );
	if( v >= 1.0 )
		return vec4( 1., 1., 1., 1. );
	float vuf;
	float af = modf( v * PackFactors.a, vuf );
	float bf = modf( vuf * ShiftRight8, vuf );
	float gf = modf( vuf * ShiftRight8, vuf );
	return vec4( vuf * Inv255, gf * PackUpscale, bf * PackUpscale, af );
}
vec3 packDepthToRGB( const in float v ) {
	if( v <= 0.0 )
		return vec3( 0., 0., 0. );
	if( v >= 1.0 )
		return vec3( 1., 1., 1. );
	float vuf;
	float bf = modf( v * PackFactors.b, vuf );
	float gf = modf( vuf * ShiftRight8, vuf );
	return vec3( vuf * Inv255, gf * PackUpscale, bf );
}
vec2 packDepthToRG( const in float v ) {
	if( v <= 0.0 )
		return vec2( 0., 0. );
	if( v >= 1.0 )
		return vec2( 1., 1. );
	float vuf;
	float gf = modf( v * 256., vuf );
	return vec2( vuf * Inv255, gf );
}
float unpackRGBAToDepth( const in vec4 v ) {
	return dot( v, UnpackFactors4 );
}
float unpackRGBToDepth( const in vec3 v ) {
	return dot( v, UnpackFactors3 );
}
float unpackRGToDepth( const in vec2 v ) {
	return v.r * UnpackFactors2.r + v.g * UnpackFactors2.g;
}
vec4 pack2HalfToRGBA( const in vec2 v ) {
	vec4 r = vec4( v.x, fract( v.x * 255.0 ), v.y, fract( v.y * 255.0 ) );
	return vec4( r.x - r.y / 255.0, r.y, r.z - r.w / 255.0, r.w );
}
vec2 unpackRGBATo2Half( const in vec4 v ) {
	return vec2( v.x + ( v.y / 255.0 ), v.z + ( v.w / 255.0 ) );
}
float viewZToOrthographicDepth( const in float viewZ, const in float near, const in float far ) {
	return ( viewZ + near ) / ( near - far );
}
float orthographicDepthToViewZ( const in float depth, const in float near, const in float far ) {
	return depth * ( near - far ) - near;
}
float viewZToPerspectiveDepth( const in float viewZ, const in float near, const in float far ) {
	return ( ( near + viewZ ) * far ) / ( ( far - near ) * viewZ );
}
float perspectiveDepthToViewZ( const in float depth, const in float near, const in float far ) {
	return ( near * far ) / ( ( far - near ) * depth - far );
}`,kp=`#ifdef PREMULTIPLIED_ALPHA
	gl_FragColor.rgb *= gl_FragColor.a;
#endif`,zp=`vec4 mvPosition = vec4( transformed, 1.0 );
#ifdef USE_BATCHING
	mvPosition = batchingMatrix * mvPosition;
#endif
#ifdef USE_INSTANCING
	mvPosition = instanceMatrix * mvPosition;
#endif
mvPosition = modelViewMatrix * mvPosition;
gl_Position = projectionMatrix * mvPosition;`,Gp=`#ifdef DITHERING
	gl_FragColor.rgb = dithering( gl_FragColor.rgb );
#endif`,Hp=`#ifdef DITHERING
	vec3 dithering( vec3 color ) {
		float grid_position = rand( gl_FragCoord.xy );
		vec3 dither_shift_RGB = vec3( 0.25 / 255.0, -0.25 / 255.0, 0.25 / 255.0 );
		dither_shift_RGB = mix( 2.0 * dither_shift_RGB, -2.0 * dither_shift_RGB, grid_position );
		return color + dither_shift_RGB;
	}
#endif`,Wp=`float roughnessFactor = roughness;
#ifdef USE_ROUGHNESSMAP
	vec4 texelRoughness = texture2D( roughnessMap, vRoughnessMapUv );
	roughnessFactor *= texelRoughness.g;
#endif`,Vp=`#ifdef USE_ROUGHNESSMAP
	uniform sampler2D roughnessMap;
#endif`,Xp=`#if NUM_SPOT_LIGHT_COORDS > 0
	varying vec4 vSpotLightCoord[ NUM_SPOT_LIGHT_COORDS ];
#endif
#if NUM_SPOT_LIGHT_MAPS > 0
	uniform sampler2D spotLightMap[ NUM_SPOT_LIGHT_MAPS ];
#endif
#ifdef USE_SHADOWMAP
	#if NUM_DIR_LIGHT_SHADOWS > 0
		uniform sampler2D directionalShadowMap[ NUM_DIR_LIGHT_SHADOWS ];
		varying vec4 vDirectionalShadowCoord[ NUM_DIR_LIGHT_SHADOWS ];
		struct DirectionalLightShadow {
			float shadowIntensity;
			float shadowBias;
			float shadowNormalBias;
			float shadowRadius;
			vec2 shadowMapSize;
		};
		uniform DirectionalLightShadow directionalLightShadows[ NUM_DIR_LIGHT_SHADOWS ];
	#endif
	#if NUM_SPOT_LIGHT_SHADOWS > 0
		uniform sampler2D spotShadowMap[ NUM_SPOT_LIGHT_SHADOWS ];
		struct SpotLightShadow {
			float shadowIntensity;
			float shadowBias;
			float shadowNormalBias;
			float shadowRadius;
			vec2 shadowMapSize;
		};
		uniform SpotLightShadow spotLightShadows[ NUM_SPOT_LIGHT_SHADOWS ];
	#endif
	#if NUM_POINT_LIGHT_SHADOWS > 0
		uniform sampler2D pointShadowMap[ NUM_POINT_LIGHT_SHADOWS ];
		varying vec4 vPointShadowCoord[ NUM_POINT_LIGHT_SHADOWS ];
		struct PointLightShadow {
			float shadowIntensity;
			float shadowBias;
			float shadowNormalBias;
			float shadowRadius;
			vec2 shadowMapSize;
			float shadowCameraNear;
			float shadowCameraFar;
		};
		uniform PointLightShadow pointLightShadows[ NUM_POINT_LIGHT_SHADOWS ];
	#endif
	float texture2DCompare( sampler2D depths, vec2 uv, float compare ) {
		return step( compare, unpackRGBAToDepth( texture2D( depths, uv ) ) );
	}
	vec2 texture2DDistribution( sampler2D shadow, vec2 uv ) {
		return unpackRGBATo2Half( texture2D( shadow, uv ) );
	}
	float VSMShadow (sampler2D shadow, vec2 uv, float compare ){
		float occlusion = 1.0;
		vec2 distribution = texture2DDistribution( shadow, uv );
		float hard_shadow = step( compare , distribution.x );
		if (hard_shadow != 1.0 ) {
			float distance = compare - distribution.x ;
			float variance = max( 0.00000, distribution.y * distribution.y );
			float softness_probability = variance / (variance + distance * distance );			softness_probability = clamp( ( softness_probability - 0.3 ) / ( 0.95 - 0.3 ), 0.0, 1.0 );			occlusion = clamp( max( hard_shadow, softness_probability ), 0.0, 1.0 );
		}
		return occlusion;
	}
	float getShadow( sampler2D shadowMap, vec2 shadowMapSize, float shadowIntensity, float shadowBias, float shadowRadius, vec4 shadowCoord ) {
		float shadow = 1.0;
		shadowCoord.xyz /= shadowCoord.w;
		shadowCoord.z += shadowBias;
		bool inFrustum = shadowCoord.x >= 0.0 && shadowCoord.x <= 1.0 && shadowCoord.y >= 0.0 && shadowCoord.y <= 1.0;
		bool frustumTest = inFrustum && shadowCoord.z <= 1.0;
		if ( frustumTest ) {
		#if defined( SHADOWMAP_TYPE_PCF )
			vec2 texelSize = vec2( 1.0 ) / shadowMapSize;
			float dx0 = - texelSize.x * shadowRadius;
			float dy0 = - texelSize.y * shadowRadius;
			float dx1 = + texelSize.x * shadowRadius;
			float dy1 = + texelSize.y * shadowRadius;
			float dx2 = dx0 / 2.0;
			float dy2 = dy0 / 2.0;
			float dx3 = dx1 / 2.0;
			float dy3 = dy1 / 2.0;
			shadow = (
				texture2DCompare( shadowMap, shadowCoord.xy + vec2( dx0, dy0 ), shadowCoord.z ) +
				texture2DCompare( shadowMap, shadowCoord.xy + vec2( 0.0, dy0 ), shadowCoord.z ) +
				texture2DCompare( shadowMap, shadowCoord.xy + vec2( dx1, dy0 ), shadowCoord.z ) +
				texture2DCompare( shadowMap, shadowCoord.xy + vec2( dx2, dy2 ), shadowCoord.z ) +
				texture2DCompare( shadowMap, shadowCoord.xy + vec2( 0.0, dy2 ), shadowCoord.z ) +
				texture2DCompare( shadowMap, shadowCoord.xy + vec2( dx3, dy2 ), shadowCoord.z ) +
				texture2DCompare( shadowMap, shadowCoord.xy + vec2( dx0, 0.0 ), shadowCoord.z ) +
				texture2DCompare( shadowMap, shadowCoord.xy + vec2( dx2, 0.0 ), shadowCoord.z ) +
				texture2DCompare( shadowMap, shadowCoord.xy, shadowCoord.z ) +
				texture2DCompare( shadowMap, shadowCoord.xy + vec2( dx3, 0.0 ), shadowCoord.z ) +
				texture2DCompare( shadowMap, shadowCoord.xy + vec2( dx1, 0.0 ), shadowCoord.z ) +
				texture2DCompare( shadowMap, shadowCoord.xy + vec2( dx2, dy3 ), shadowCoord.z ) +
				texture2DCompare( shadowMap, shadowCoord.xy + vec2( 0.0, dy3 ), shadowCoord.z ) +
				texture2DCompare( shadowMap, shadowCoord.xy + vec2( dx3, dy3 ), shadowCoord.z ) +
				texture2DCompare( shadowMap, shadowCoord.xy + vec2( dx0, dy1 ), shadowCoord.z ) +
				texture2DCompare( shadowMap, shadowCoord.xy + vec2( 0.0, dy1 ), shadowCoord.z ) +
				texture2DCompare( shadowMap, shadowCoord.xy + vec2( dx1, dy1 ), shadowCoord.z )
			) * ( 1.0 / 17.0 );
		#elif defined( SHADOWMAP_TYPE_PCF_SOFT )
			vec2 texelSize = vec2( 1.0 ) / shadowMapSize;
			float dx = texelSize.x;
			float dy = texelSize.y;
			vec2 uv = shadowCoord.xy;
			vec2 f = fract( uv * shadowMapSize + 0.5 );
			uv -= f * texelSize;
			shadow = (
				texture2DCompare( shadowMap, uv, shadowCoord.z ) +
				texture2DCompare( shadowMap, uv + vec2( dx, 0.0 ), shadowCoord.z ) +
				texture2DCompare( shadowMap, uv + vec2( 0.0, dy ), shadowCoord.z ) +
				texture2DCompare( shadowMap, uv + texelSize, shadowCoord.z ) +
				mix( texture2DCompare( shadowMap, uv + vec2( -dx, 0.0 ), shadowCoord.z ),
					 texture2DCompare( shadowMap, uv + vec2( 2.0 * dx, 0.0 ), shadowCoord.z ),
					 f.x ) +
				mix( texture2DCompare( shadowMap, uv + vec2( -dx, dy ), shadowCoord.z ),
					 texture2DCompare( shadowMap, uv + vec2( 2.0 * dx, dy ), shadowCoord.z ),
					 f.x ) +
				mix( texture2DCompare( shadowMap, uv + vec2( 0.0, -dy ), shadowCoord.z ),
					 texture2DCompare( shadowMap, uv + vec2( 0.0, 2.0 * dy ), shadowCoord.z ),
					 f.y ) +
				mix( texture2DCompare( shadowMap, uv + vec2( dx, -dy ), shadowCoord.z ),
					 texture2DCompare( shadowMap, uv + vec2( dx, 2.0 * dy ), shadowCoord.z ),
					 f.y ) +
				mix( mix( texture2DCompare( shadowMap, uv + vec2( -dx, -dy ), shadowCoord.z ),
						  texture2DCompare( shadowMap, uv + vec2( 2.0 * dx, -dy ), shadowCoord.z ),
						  f.x ),
					 mix( texture2DCompare( shadowMap, uv + vec2( -dx, 2.0 * dy ), shadowCoord.z ),
						  texture2DCompare( shadowMap, uv + vec2( 2.0 * dx, 2.0 * dy ), shadowCoord.z ),
						  f.x ),
					 f.y )
			) * ( 1.0 / 9.0 );
		#elif defined( SHADOWMAP_TYPE_VSM )
			shadow = VSMShadow( shadowMap, shadowCoord.xy, shadowCoord.z );
		#else
			shadow = texture2DCompare( shadowMap, shadowCoord.xy, shadowCoord.z );
		#endif
		}
		return mix( 1.0, shadow, shadowIntensity );
	}
	vec2 cubeToUV( vec3 v, float texelSizeY ) {
		vec3 absV = abs( v );
		float scaleToCube = 1.0 / max( absV.x, max( absV.y, absV.z ) );
		absV *= scaleToCube;
		v *= scaleToCube * ( 1.0 - 2.0 * texelSizeY );
		vec2 planar = v.xy;
		float almostATexel = 1.5 * texelSizeY;
		float almostOne = 1.0 - almostATexel;
		if ( absV.z >= almostOne ) {
			if ( v.z > 0.0 )
				planar.x = 4.0 - v.x;
		} else if ( absV.x >= almostOne ) {
			float signX = sign( v.x );
			planar.x = v.z * signX + 2.0 * signX;
		} else if ( absV.y >= almostOne ) {
			float signY = sign( v.y );
			planar.x = v.x + 2.0 * signY + 2.0;
			planar.y = v.z * signY - 2.0;
		}
		return vec2( 0.125, 0.25 ) * planar + vec2( 0.375, 0.75 );
	}
	float getPointShadow( sampler2D shadowMap, vec2 shadowMapSize, float shadowIntensity, float shadowBias, float shadowRadius, vec4 shadowCoord, float shadowCameraNear, float shadowCameraFar ) {
		float shadow = 1.0;
		vec3 lightToPosition = shadowCoord.xyz;
		
		float lightToPositionLength = length( lightToPosition );
		if ( lightToPositionLength - shadowCameraFar <= 0.0 && lightToPositionLength - shadowCameraNear >= 0.0 ) {
			float dp = ( lightToPositionLength - shadowCameraNear ) / ( shadowCameraFar - shadowCameraNear );			dp += shadowBias;
			vec3 bd3D = normalize( lightToPosition );
			vec2 texelSize = vec2( 1.0 ) / ( shadowMapSize * vec2( 4.0, 2.0 ) );
			#if defined( SHADOWMAP_TYPE_PCF ) || defined( SHADOWMAP_TYPE_PCF_SOFT ) || defined( SHADOWMAP_TYPE_VSM )
				vec2 offset = vec2( - 1, 1 ) * shadowRadius * texelSize.y;
				shadow = (
					texture2DCompare( shadowMap, cubeToUV( bd3D + offset.xyy, texelSize.y ), dp ) +
					texture2DCompare( shadowMap, cubeToUV( bd3D + offset.yyy, texelSize.y ), dp ) +
					texture2DCompare( shadowMap, cubeToUV( bd3D + offset.xyx, texelSize.y ), dp ) +
					texture2DCompare( shadowMap, cubeToUV( bd3D + offset.yyx, texelSize.y ), dp ) +
					texture2DCompare( shadowMap, cubeToUV( bd3D, texelSize.y ), dp ) +
					texture2DCompare( shadowMap, cubeToUV( bd3D + offset.xxy, texelSize.y ), dp ) +
					texture2DCompare( shadowMap, cubeToUV( bd3D + offset.yxy, texelSize.y ), dp ) +
					texture2DCompare( shadowMap, cubeToUV( bd3D + offset.xxx, texelSize.y ), dp ) +
					texture2DCompare( shadowMap, cubeToUV( bd3D + offset.yxx, texelSize.y ), dp )
				) * ( 1.0 / 9.0 );
			#else
				shadow = texture2DCompare( shadowMap, cubeToUV( bd3D, texelSize.y ), dp );
			#endif
		}
		return mix( 1.0, shadow, shadowIntensity );
	}
#endif`,Yp=`#if NUM_SPOT_LIGHT_COORDS > 0
	uniform mat4 spotLightMatrix[ NUM_SPOT_LIGHT_COORDS ];
	varying vec4 vSpotLightCoord[ NUM_SPOT_LIGHT_COORDS ];
#endif
#ifdef USE_SHADOWMAP
	#if NUM_DIR_LIGHT_SHADOWS > 0
		uniform mat4 directionalShadowMatrix[ NUM_DIR_LIGHT_SHADOWS ];
		varying vec4 vDirectionalShadowCoord[ NUM_DIR_LIGHT_SHADOWS ];
		struct DirectionalLightShadow {
			float shadowIntensity;
			float shadowBias;
			float shadowNormalBias;
			float shadowRadius;
			vec2 shadowMapSize;
		};
		uniform DirectionalLightShadow directionalLightShadows[ NUM_DIR_LIGHT_SHADOWS ];
	#endif
	#if NUM_SPOT_LIGHT_SHADOWS > 0
		struct SpotLightShadow {
			float shadowIntensity;
			float shadowBias;
			float shadowNormalBias;
			float shadowRadius;
			vec2 shadowMapSize;
		};
		uniform SpotLightShadow spotLightShadows[ NUM_SPOT_LIGHT_SHADOWS ];
	#endif
	#if NUM_POINT_LIGHT_SHADOWS > 0
		uniform mat4 pointShadowMatrix[ NUM_POINT_LIGHT_SHADOWS ];
		varying vec4 vPointShadowCoord[ NUM_POINT_LIGHT_SHADOWS ];
		struct PointLightShadow {
			float shadowIntensity;
			float shadowBias;
			float shadowNormalBias;
			float shadowRadius;
			vec2 shadowMapSize;
			float shadowCameraNear;
			float shadowCameraFar;
		};
		uniform PointLightShadow pointLightShadows[ NUM_POINT_LIGHT_SHADOWS ];
	#endif
#endif`,Zp=`#if ( defined( USE_SHADOWMAP ) && ( NUM_DIR_LIGHT_SHADOWS > 0 || NUM_POINT_LIGHT_SHADOWS > 0 ) ) || ( NUM_SPOT_LIGHT_COORDS > 0 )
	vec3 shadowWorldNormal = inverseTransformDirection( transformedNormal, viewMatrix );
	vec4 shadowWorldPosition;
#endif
#if defined( USE_SHADOWMAP )
	#if NUM_DIR_LIGHT_SHADOWS > 0
		#pragma unroll_loop_start
		for ( int i = 0; i < NUM_DIR_LIGHT_SHADOWS; i ++ ) {
			shadowWorldPosition = worldPosition + vec4( shadowWorldNormal * directionalLightShadows[ i ].shadowNormalBias, 0 );
			vDirectionalShadowCoord[ i ] = directionalShadowMatrix[ i ] * shadowWorldPosition;
		}
		#pragma unroll_loop_end
	#endif
	#if NUM_POINT_LIGHT_SHADOWS > 0
		#pragma unroll_loop_start
		for ( int i = 0; i < NUM_POINT_LIGHT_SHADOWS; i ++ ) {
			shadowWorldPosition = worldPosition + vec4( shadowWorldNormal * pointLightShadows[ i ].shadowNormalBias, 0 );
			vPointShadowCoord[ i ] = pointShadowMatrix[ i ] * shadowWorldPosition;
		}
		#pragma unroll_loop_end
	#endif
#endif
#if NUM_SPOT_LIGHT_COORDS > 0
	#pragma unroll_loop_start
	for ( int i = 0; i < NUM_SPOT_LIGHT_COORDS; i ++ ) {
		shadowWorldPosition = worldPosition;
		#if ( defined( USE_SHADOWMAP ) && UNROLLED_LOOP_INDEX < NUM_SPOT_LIGHT_SHADOWS )
			shadowWorldPosition.xyz += shadowWorldNormal * spotLightShadows[ i ].shadowNormalBias;
		#endif
		vSpotLightCoord[ i ] = spotLightMatrix[ i ] * shadowWorldPosition;
	}
	#pragma unroll_loop_end
#endif`,qp=`float getShadowMask() {
	float shadow = 1.0;
	#ifdef USE_SHADOWMAP
	#if NUM_DIR_LIGHT_SHADOWS > 0
	DirectionalLightShadow directionalLight;
	#pragma unroll_loop_start
	for ( int i = 0; i < NUM_DIR_LIGHT_SHADOWS; i ++ ) {
		directionalLight = directionalLightShadows[ i ];
		shadow *= receiveShadow ? getShadow( directionalShadowMap[ i ], directionalLight.shadowMapSize, directionalLight.shadowIntensity, directionalLight.shadowBias, directionalLight.shadowRadius, vDirectionalShadowCoord[ i ] ) : 1.0;
	}
	#pragma unroll_loop_end
	#endif
	#if NUM_SPOT_LIGHT_SHADOWS > 0
	SpotLightShadow spotLight;
	#pragma unroll_loop_start
	for ( int i = 0; i < NUM_SPOT_LIGHT_SHADOWS; i ++ ) {
		spotLight = spotLightShadows[ i ];
		shadow *= receiveShadow ? getShadow( spotShadowMap[ i ], spotLight.shadowMapSize, spotLight.shadowIntensity, spotLight.shadowBias, spotLight.shadowRadius, vSpotLightCoord[ i ] ) : 1.0;
	}
	#pragma unroll_loop_end
	#endif
	#if NUM_POINT_LIGHT_SHADOWS > 0
	PointLightShadow pointLight;
	#pragma unroll_loop_start
	for ( int i = 0; i < NUM_POINT_LIGHT_SHADOWS; i ++ ) {
		pointLight = pointLightShadows[ i ];
		shadow *= receiveShadow ? getPointShadow( pointShadowMap[ i ], pointLight.shadowMapSize, pointLight.shadowIntensity, pointLight.shadowBias, pointLight.shadowRadius, vPointShadowCoord[ i ], pointLight.shadowCameraNear, pointLight.shadowCameraFar ) : 1.0;
	}
	#pragma unroll_loop_end
	#endif
	#endif
	return shadow;
}`,Kp=`#ifdef USE_SKINNING
	mat4 boneMatX = getBoneMatrix( skinIndex.x );
	mat4 boneMatY = getBoneMatrix( skinIndex.y );
	mat4 boneMatZ = getBoneMatrix( skinIndex.z );
	mat4 boneMatW = getBoneMatrix( skinIndex.w );
#endif`,jp=`#ifdef USE_SKINNING
	uniform mat4 bindMatrix;
	uniform mat4 bindMatrixInverse;
	uniform highp sampler2D boneTexture;
	mat4 getBoneMatrix( const in float i ) {
		int size = textureSize( boneTexture, 0 ).x;
		int j = int( i ) * 4;
		int x = j % size;
		int y = j / size;
		vec4 v1 = texelFetch( boneTexture, ivec2( x, y ), 0 );
		vec4 v2 = texelFetch( boneTexture, ivec2( x + 1, y ), 0 );
		vec4 v3 = texelFetch( boneTexture, ivec2( x + 2, y ), 0 );
		vec4 v4 = texelFetch( boneTexture, ivec2( x + 3, y ), 0 );
		return mat4( v1, v2, v3, v4 );
	}
#endif`,Jp=`#ifdef USE_SKINNING
	vec4 skinVertex = bindMatrix * vec4( transformed, 1.0 );
	vec4 skinned = vec4( 0.0 );
	skinned += boneMatX * skinVertex * skinWeight.x;
	skinned += boneMatY * skinVertex * skinWeight.y;
	skinned += boneMatZ * skinVertex * skinWeight.z;
	skinned += boneMatW * skinVertex * skinWeight.w;
	transformed = ( bindMatrixInverse * skinned ).xyz;
#endif`,Qp=`#ifdef USE_SKINNING
	mat4 skinMatrix = mat4( 0.0 );
	skinMatrix += skinWeight.x * boneMatX;
	skinMatrix += skinWeight.y * boneMatY;
	skinMatrix += skinWeight.z * boneMatZ;
	skinMatrix += skinWeight.w * boneMatW;
	skinMatrix = bindMatrixInverse * skinMatrix * bindMatrix;
	objectNormal = vec4( skinMatrix * vec4( objectNormal, 0.0 ) ).xyz;
	#ifdef USE_TANGENT
		objectTangent = vec4( skinMatrix * vec4( objectTangent, 0.0 ) ).xyz;
	#endif
#endif`,$p=`float specularStrength;
#ifdef USE_SPECULARMAP
	vec4 texelSpecular = texture2D( specularMap, vSpecularMapUv );
	specularStrength = texelSpecular.r;
#else
	specularStrength = 1.0;
#endif`,em=`#ifdef USE_SPECULARMAP
	uniform sampler2D specularMap;
#endif`,tm=`#if defined( TONE_MAPPING )
	gl_FragColor.rgb = toneMapping( gl_FragColor.rgb );
#endif`,im=`#ifndef saturate
#define saturate( a ) clamp( a, 0.0, 1.0 )
#endif
uniform float toneMappingExposure;
vec3 LinearToneMapping( vec3 color ) {
	return saturate( toneMappingExposure * color );
}
vec3 ReinhardToneMapping( vec3 color ) {
	color *= toneMappingExposure;
	return saturate( color / ( vec3( 1.0 ) + color ) );
}
vec3 CineonToneMapping( vec3 color ) {
	color *= toneMappingExposure;
	color = max( vec3( 0.0 ), color - 0.004 );
	return pow( ( color * ( 6.2 * color + 0.5 ) ) / ( color * ( 6.2 * color + 1.7 ) + 0.06 ), vec3( 2.2 ) );
}
vec3 RRTAndODTFit( vec3 v ) {
	vec3 a = v * ( v + 0.0245786 ) - 0.000090537;
	vec3 b = v * ( 0.983729 * v + 0.4329510 ) + 0.238081;
	return a / b;
}
vec3 ACESFilmicToneMapping( vec3 color ) {
	const mat3 ACESInputMat = mat3(
		vec3( 0.59719, 0.07600, 0.02840 ),		vec3( 0.35458, 0.90834, 0.13383 ),
		vec3( 0.04823, 0.01566, 0.83777 )
	);
	const mat3 ACESOutputMat = mat3(
		vec3(  1.60475, -0.10208, -0.00327 ),		vec3( -0.53108,  1.10813, -0.07276 ),
		vec3( -0.07367, -0.00605,  1.07602 )
	);
	color *= toneMappingExposure / 0.6;
	color = ACESInputMat * color;
	color = RRTAndODTFit( color );
	color = ACESOutputMat * color;
	return saturate( color );
}
const mat3 LINEAR_REC2020_TO_LINEAR_SRGB = mat3(
	vec3( 1.6605, - 0.1246, - 0.0182 ),
	vec3( - 0.5876, 1.1329, - 0.1006 ),
	vec3( - 0.0728, - 0.0083, 1.1187 )
);
const mat3 LINEAR_SRGB_TO_LINEAR_REC2020 = mat3(
	vec3( 0.6274, 0.0691, 0.0164 ),
	vec3( 0.3293, 0.9195, 0.0880 ),
	vec3( 0.0433, 0.0113, 0.8956 )
);
vec3 agxDefaultContrastApprox( vec3 x ) {
	vec3 x2 = x * x;
	vec3 x4 = x2 * x2;
	return + 15.5 * x4 * x2
		- 40.14 * x4 * x
		+ 31.96 * x4
		- 6.868 * x2 * x
		+ 0.4298 * x2
		+ 0.1191 * x
		- 0.00232;
}
vec3 AgXToneMapping( vec3 color ) {
	const mat3 AgXInsetMatrix = mat3(
		vec3( 0.856627153315983, 0.137318972929847, 0.11189821299995 ),
		vec3( 0.0951212405381588, 0.761241990602591, 0.0767994186031903 ),
		vec3( 0.0482516061458583, 0.101439036467562, 0.811302368396859 )
	);
	const mat3 AgXOutsetMatrix = mat3(
		vec3( 1.1271005818144368, - 0.1413297634984383, - 0.14132976349843826 ),
		vec3( - 0.11060664309660323, 1.157823702216272, - 0.11060664309660294 ),
		vec3( - 0.016493938717834573, - 0.016493938717834257, 1.2519364065950405 )
	);
	const float AgxMinEv = - 12.47393;	const float AgxMaxEv = 4.026069;
	color *= toneMappingExposure;
	color = LINEAR_SRGB_TO_LINEAR_REC2020 * color;
	color = AgXInsetMatrix * color;
	color = max( color, 1e-10 );	color = log2( color );
	color = ( color - AgxMinEv ) / ( AgxMaxEv - AgxMinEv );
	color = clamp( color, 0.0, 1.0 );
	color = agxDefaultContrastApprox( color );
	color = AgXOutsetMatrix * color;
	color = pow( max( vec3( 0.0 ), color ), vec3( 2.2 ) );
	color = LINEAR_REC2020_TO_LINEAR_SRGB * color;
	color = clamp( color, 0.0, 1.0 );
	return color;
}
vec3 NeutralToneMapping( vec3 color ) {
	const float StartCompression = 0.8 - 0.04;
	const float Desaturation = 0.15;
	color *= toneMappingExposure;
	float x = min( color.r, min( color.g, color.b ) );
	float offset = x < 0.08 ? x - 6.25 * x * x : 0.04;
	color -= offset;
	float peak = max( color.r, max( color.g, color.b ) );
	if ( peak < StartCompression ) return color;
	float d = 1. - StartCompression;
	float newPeak = 1. - d * d / ( peak + d - StartCompression );
	color *= newPeak / peak;
	float g = 1. - 1. / ( Desaturation * ( peak - newPeak ) + 1. );
	return mix( color, vec3( newPeak ), g );
}
vec3 CustomToneMapping( vec3 color ) { return color; }`,nm=`#ifdef USE_TRANSMISSION
	material.transmission = transmission;
	material.transmissionAlpha = 1.0;
	material.thickness = thickness;
	material.attenuationDistance = attenuationDistance;
	material.attenuationColor = attenuationColor;
	#ifdef USE_TRANSMISSIONMAP
		material.transmission *= texture2D( transmissionMap, vTransmissionMapUv ).r;
	#endif
	#ifdef USE_THICKNESSMAP
		material.thickness *= texture2D( thicknessMap, vThicknessMapUv ).g;
	#endif
	vec3 pos = vWorldPosition;
	vec3 v = normalize( cameraPosition - pos );
	vec3 n = inverseTransformDirection( normal, viewMatrix );
	vec4 transmitted = getIBLVolumeRefraction(
		n, v, material.roughness, material.diffuseColor, material.specularColor, material.specularF90,
		pos, modelMatrix, viewMatrix, projectionMatrix, material.dispersion, material.ior, material.thickness,
		material.attenuationColor, material.attenuationDistance );
	material.transmissionAlpha = mix( material.transmissionAlpha, transmitted.a, material.transmission );
	totalDiffuse = mix( totalDiffuse, transmitted.rgb, material.transmission );
#endif`,sm=`#ifdef USE_TRANSMISSION
	uniform float transmission;
	uniform float thickness;
	uniform float attenuationDistance;
	uniform vec3 attenuationColor;
	#ifdef USE_TRANSMISSIONMAP
		uniform sampler2D transmissionMap;
	#endif
	#ifdef USE_THICKNESSMAP
		uniform sampler2D thicknessMap;
	#endif
	uniform vec2 transmissionSamplerSize;
	uniform sampler2D transmissionSamplerMap;
	uniform mat4 modelMatrix;
	uniform mat4 projectionMatrix;
	varying vec3 vWorldPosition;
	float w0( float a ) {
		return ( 1.0 / 6.0 ) * ( a * ( a * ( - a + 3.0 ) - 3.0 ) + 1.0 );
	}
	float w1( float a ) {
		return ( 1.0 / 6.0 ) * ( a *  a * ( 3.0 * a - 6.0 ) + 4.0 );
	}
	float w2( float a ){
		return ( 1.0 / 6.0 ) * ( a * ( a * ( - 3.0 * a + 3.0 ) + 3.0 ) + 1.0 );
	}
	float w3( float a ) {
		return ( 1.0 / 6.0 ) * ( a * a * a );
	}
	float g0( float a ) {
		return w0( a ) + w1( a );
	}
	float g1( float a ) {
		return w2( a ) + w3( a );
	}
	float h0( float a ) {
		return - 1.0 + w1( a ) / ( w0( a ) + w1( a ) );
	}
	float h1( float a ) {
		return 1.0 + w3( a ) / ( w2( a ) + w3( a ) );
	}
	vec4 bicubic( sampler2D tex, vec2 uv, vec4 texelSize, float lod ) {
		uv = uv * texelSize.zw + 0.5;
		vec2 iuv = floor( uv );
		vec2 fuv = fract( uv );
		float g0x = g0( fuv.x );
		float g1x = g1( fuv.x );
		float h0x = h0( fuv.x );
		float h1x = h1( fuv.x );
		float h0y = h0( fuv.y );
		float h1y = h1( fuv.y );
		vec2 p0 = ( vec2( iuv.x + h0x, iuv.y + h0y ) - 0.5 ) * texelSize.xy;
		vec2 p1 = ( vec2( iuv.x + h1x, iuv.y + h0y ) - 0.5 ) * texelSize.xy;
		vec2 p2 = ( vec2( iuv.x + h0x, iuv.y + h1y ) - 0.5 ) * texelSize.xy;
		vec2 p3 = ( vec2( iuv.x + h1x, iuv.y + h1y ) - 0.5 ) * texelSize.xy;
		return g0( fuv.y ) * ( g0x * textureLod( tex, p0, lod ) + g1x * textureLod( tex, p1, lod ) ) +
			g1( fuv.y ) * ( g0x * textureLod( tex, p2, lod ) + g1x * textureLod( tex, p3, lod ) );
	}
	vec4 textureBicubic( sampler2D sampler, vec2 uv, float lod ) {
		vec2 fLodSize = vec2( textureSize( sampler, int( lod ) ) );
		vec2 cLodSize = vec2( textureSize( sampler, int( lod + 1.0 ) ) );
		vec2 fLodSizeInv = 1.0 / fLodSize;
		vec2 cLodSizeInv = 1.0 / cLodSize;
		vec4 fSample = bicubic( sampler, uv, vec4( fLodSizeInv, fLodSize ), floor( lod ) );
		vec4 cSample = bicubic( sampler, uv, vec4( cLodSizeInv, cLodSize ), ceil( lod ) );
		return mix( fSample, cSample, fract( lod ) );
	}
	vec3 getVolumeTransmissionRay( const in vec3 n, const in vec3 v, const in float thickness, const in float ior, const in mat4 modelMatrix ) {
		vec3 refractionVector = refract( - v, normalize( n ), 1.0 / ior );
		vec3 modelScale;
		modelScale.x = length( vec3( modelMatrix[ 0 ].xyz ) );
		modelScale.y = length( vec3( modelMatrix[ 1 ].xyz ) );
		modelScale.z = length( vec3( modelMatrix[ 2 ].xyz ) );
		return normalize( refractionVector ) * thickness * modelScale;
	}
	float applyIorToRoughness( const in float roughness, const in float ior ) {
		return roughness * clamp( ior * 2.0 - 2.0, 0.0, 1.0 );
	}
	vec4 getTransmissionSample( const in vec2 fragCoord, const in float roughness, const in float ior ) {
		float lod = log2( transmissionSamplerSize.x ) * applyIorToRoughness( roughness, ior );
		return textureBicubic( transmissionSamplerMap, fragCoord.xy, lod );
	}
	vec3 volumeAttenuation( const in float transmissionDistance, const in vec3 attenuationColor, const in float attenuationDistance ) {
		if ( isinf( attenuationDistance ) ) {
			return vec3( 1.0 );
		} else {
			vec3 attenuationCoefficient = -log( attenuationColor ) / attenuationDistance;
			vec3 transmittance = exp( - attenuationCoefficient * transmissionDistance );			return transmittance;
		}
	}
	vec4 getIBLVolumeRefraction( const in vec3 n, const in vec3 v, const in float roughness, const in vec3 diffuseColor,
		const in vec3 specularColor, const in float specularF90, const in vec3 position, const in mat4 modelMatrix,
		const in mat4 viewMatrix, const in mat4 projMatrix, const in float dispersion, const in float ior, const in float thickness,
		const in vec3 attenuationColor, const in float attenuationDistance ) {
		vec4 transmittedLight;
		vec3 transmittance;
		#ifdef USE_DISPERSION
			float halfSpread = ( ior - 1.0 ) * 0.025 * dispersion;
			vec3 iors = vec3( ior - halfSpread, ior, ior + halfSpread );
			for ( int i = 0; i < 3; i ++ ) {
				vec3 transmissionRay = getVolumeTransmissionRay( n, v, thickness, iors[ i ], modelMatrix );
				vec3 refractedRayExit = position + transmissionRay;
		
				vec4 ndcPos = projMatrix * viewMatrix * vec4( refractedRayExit, 1.0 );
				vec2 refractionCoords = ndcPos.xy / ndcPos.w;
				refractionCoords += 1.0;
				refractionCoords /= 2.0;
		
				vec4 transmissionSample = getTransmissionSample( refractionCoords, roughness, iors[ i ] );
				transmittedLight[ i ] = transmissionSample[ i ];
				transmittedLight.a += transmissionSample.a;
				transmittance[ i ] = diffuseColor[ i ] * volumeAttenuation( length( transmissionRay ), attenuationColor, attenuationDistance )[ i ];
			}
			transmittedLight.a /= 3.0;
		
		#else
		
			vec3 transmissionRay = getVolumeTransmissionRay( n, v, thickness, ior, modelMatrix );
			vec3 refractedRayExit = position + transmissionRay;
			vec4 ndcPos = projMatrix * viewMatrix * vec4( refractedRayExit, 1.0 );
			vec2 refractionCoords = ndcPos.xy / ndcPos.w;
			refractionCoords += 1.0;
			refractionCoords /= 2.0;
			transmittedLight = getTransmissionSample( refractionCoords, roughness, ior );
			transmittance = diffuseColor * volumeAttenuation( length( transmissionRay ), attenuationColor, attenuationDistance );
		
		#endif
		vec3 attenuatedColor = transmittance * transmittedLight.rgb;
		vec3 F = EnvironmentBRDF( n, v, specularColor, specularF90, roughness );
		float transmittanceFactor = ( transmittance.r + transmittance.g + transmittance.b ) / 3.0;
		return vec4( ( 1.0 - F ) * attenuatedColor, 1.0 - ( 1.0 - transmittedLight.a ) * transmittanceFactor );
	}
#endif`,rm=`#if defined( USE_UV ) || defined( USE_ANISOTROPY )
	varying vec2 vUv;
#endif
#ifdef USE_MAP
	varying vec2 vMapUv;
#endif
#ifdef USE_ALPHAMAP
	varying vec2 vAlphaMapUv;
#endif
#ifdef USE_LIGHTMAP
	varying vec2 vLightMapUv;
#endif
#ifdef USE_AOMAP
	varying vec2 vAoMapUv;
#endif
#ifdef USE_BUMPMAP
	varying vec2 vBumpMapUv;
#endif
#ifdef USE_NORMALMAP
	varying vec2 vNormalMapUv;
#endif
#ifdef USE_EMISSIVEMAP
	varying vec2 vEmissiveMapUv;
#endif
#ifdef USE_METALNESSMAP
	varying vec2 vMetalnessMapUv;
#endif
#ifdef USE_ROUGHNESSMAP
	varying vec2 vRoughnessMapUv;
#endif
#ifdef USE_ANISOTROPYMAP
	varying vec2 vAnisotropyMapUv;
#endif
#ifdef USE_CLEARCOATMAP
	varying vec2 vClearcoatMapUv;
#endif
#ifdef USE_CLEARCOAT_NORMALMAP
	varying vec2 vClearcoatNormalMapUv;
#endif
#ifdef USE_CLEARCOAT_ROUGHNESSMAP
	varying vec2 vClearcoatRoughnessMapUv;
#endif
#ifdef USE_IRIDESCENCEMAP
	varying vec2 vIridescenceMapUv;
#endif
#ifdef USE_IRIDESCENCE_THICKNESSMAP
	varying vec2 vIridescenceThicknessMapUv;
#endif
#ifdef USE_SHEEN_COLORMAP
	varying vec2 vSheenColorMapUv;
#endif
#ifdef USE_SHEEN_ROUGHNESSMAP
	varying vec2 vSheenRoughnessMapUv;
#endif
#ifdef USE_SPECULARMAP
	varying vec2 vSpecularMapUv;
#endif
#ifdef USE_SPECULAR_COLORMAP
	varying vec2 vSpecularColorMapUv;
#endif
#ifdef USE_SPECULAR_INTENSITYMAP
	varying vec2 vSpecularIntensityMapUv;
#endif
#ifdef USE_TRANSMISSIONMAP
	uniform mat3 transmissionMapTransform;
	varying vec2 vTransmissionMapUv;
#endif
#ifdef USE_THICKNESSMAP
	uniform mat3 thicknessMapTransform;
	varying vec2 vThicknessMapUv;
#endif`,am=`#if defined( USE_UV ) || defined( USE_ANISOTROPY )
	varying vec2 vUv;
#endif
#ifdef USE_MAP
	uniform mat3 mapTransform;
	varying vec2 vMapUv;
#endif
#ifdef USE_ALPHAMAP
	uniform mat3 alphaMapTransform;
	varying vec2 vAlphaMapUv;
#endif
#ifdef USE_LIGHTMAP
	uniform mat3 lightMapTransform;
	varying vec2 vLightMapUv;
#endif
#ifdef USE_AOMAP
	uniform mat3 aoMapTransform;
	varying vec2 vAoMapUv;
#endif
#ifdef USE_BUMPMAP
	uniform mat3 bumpMapTransform;
	varying vec2 vBumpMapUv;
#endif
#ifdef USE_NORMALMAP
	uniform mat3 normalMapTransform;
	varying vec2 vNormalMapUv;
#endif
#ifdef USE_DISPLACEMENTMAP
	uniform mat3 displacementMapTransform;
	varying vec2 vDisplacementMapUv;
#endif
#ifdef USE_EMISSIVEMAP
	uniform mat3 emissiveMapTransform;
	varying vec2 vEmissiveMapUv;
#endif
#ifdef USE_METALNESSMAP
	uniform mat3 metalnessMapTransform;
	varying vec2 vMetalnessMapUv;
#endif
#ifdef USE_ROUGHNESSMAP
	uniform mat3 roughnessMapTransform;
	varying vec2 vRoughnessMapUv;
#endif
#ifdef USE_ANISOTROPYMAP
	uniform mat3 anisotropyMapTransform;
	varying vec2 vAnisotropyMapUv;
#endif
#ifdef USE_CLEARCOATMAP
	uniform mat3 clearcoatMapTransform;
	varying vec2 vClearcoatMapUv;
#endif
#ifdef USE_CLEARCOAT_NORMALMAP
	uniform mat3 clearcoatNormalMapTransform;
	varying vec2 vClearcoatNormalMapUv;
#endif
#ifdef USE_CLEARCOAT_ROUGHNESSMAP
	uniform mat3 clearcoatRoughnessMapTransform;
	varying vec2 vClearcoatRoughnessMapUv;
#endif
#ifdef USE_SHEEN_COLORMAP
	uniform mat3 sheenColorMapTransform;
	varying vec2 vSheenColorMapUv;
#endif
#ifdef USE_SHEEN_ROUGHNESSMAP
	uniform mat3 sheenRoughnessMapTransform;
	varying vec2 vSheenRoughnessMapUv;
#endif
#ifdef USE_IRIDESCENCEMAP
	uniform mat3 iridescenceMapTransform;
	varying vec2 vIridescenceMapUv;
#endif
#ifdef USE_IRIDESCENCE_THICKNESSMAP
	uniform mat3 iridescenceThicknessMapTransform;
	varying vec2 vIridescenceThicknessMapUv;
#endif
#ifdef USE_SPECULARMAP
	uniform mat3 specularMapTransform;
	varying vec2 vSpecularMapUv;
#endif
#ifdef USE_SPECULAR_COLORMAP
	uniform mat3 specularColorMapTransform;
	varying vec2 vSpecularColorMapUv;
#endif
#ifdef USE_SPECULAR_INTENSITYMAP
	uniform mat3 specularIntensityMapTransform;
	varying vec2 vSpecularIntensityMapUv;
#endif
#ifdef USE_TRANSMISSIONMAP
	uniform mat3 transmissionMapTransform;
	varying vec2 vTransmissionMapUv;
#endif
#ifdef USE_THICKNESSMAP
	uniform mat3 thicknessMapTransform;
	varying vec2 vThicknessMapUv;
#endif`,om=`#if defined( USE_UV ) || defined( USE_ANISOTROPY )
	vUv = vec3( uv, 1 ).xy;
#endif
#ifdef USE_MAP
	vMapUv = ( mapTransform * vec3( MAP_UV, 1 ) ).xy;
#endif
#ifdef USE_ALPHAMAP
	vAlphaMapUv = ( alphaMapTransform * vec3( ALPHAMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_LIGHTMAP
	vLightMapUv = ( lightMapTransform * vec3( LIGHTMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_AOMAP
	vAoMapUv = ( aoMapTransform * vec3( AOMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_BUMPMAP
	vBumpMapUv = ( bumpMapTransform * vec3( BUMPMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_NORMALMAP
	vNormalMapUv = ( normalMapTransform * vec3( NORMALMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_DISPLACEMENTMAP
	vDisplacementMapUv = ( displacementMapTransform * vec3( DISPLACEMENTMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_EMISSIVEMAP
	vEmissiveMapUv = ( emissiveMapTransform * vec3( EMISSIVEMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_METALNESSMAP
	vMetalnessMapUv = ( metalnessMapTransform * vec3( METALNESSMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_ROUGHNESSMAP
	vRoughnessMapUv = ( roughnessMapTransform * vec3( ROUGHNESSMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_ANISOTROPYMAP
	vAnisotropyMapUv = ( anisotropyMapTransform * vec3( ANISOTROPYMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_CLEARCOATMAP
	vClearcoatMapUv = ( clearcoatMapTransform * vec3( CLEARCOATMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_CLEARCOAT_NORMALMAP
	vClearcoatNormalMapUv = ( clearcoatNormalMapTransform * vec3( CLEARCOAT_NORMALMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_CLEARCOAT_ROUGHNESSMAP
	vClearcoatRoughnessMapUv = ( clearcoatRoughnessMapTransform * vec3( CLEARCOAT_ROUGHNESSMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_IRIDESCENCEMAP
	vIridescenceMapUv = ( iridescenceMapTransform * vec3( IRIDESCENCEMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_IRIDESCENCE_THICKNESSMAP
	vIridescenceThicknessMapUv = ( iridescenceThicknessMapTransform * vec3( IRIDESCENCE_THICKNESSMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_SHEEN_COLORMAP
	vSheenColorMapUv = ( sheenColorMapTransform * vec3( SHEEN_COLORMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_SHEEN_ROUGHNESSMAP
	vSheenRoughnessMapUv = ( sheenRoughnessMapTransform * vec3( SHEEN_ROUGHNESSMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_SPECULARMAP
	vSpecularMapUv = ( specularMapTransform * vec3( SPECULARMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_SPECULAR_COLORMAP
	vSpecularColorMapUv = ( specularColorMapTransform * vec3( SPECULAR_COLORMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_SPECULAR_INTENSITYMAP
	vSpecularIntensityMapUv = ( specularIntensityMapTransform * vec3( SPECULAR_INTENSITYMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_TRANSMISSIONMAP
	vTransmissionMapUv = ( transmissionMapTransform * vec3( TRANSMISSIONMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_THICKNESSMAP
	vThicknessMapUv = ( thicknessMapTransform * vec3( THICKNESSMAP_UV, 1 ) ).xy;
#endif`,lm=`#if defined( USE_ENVMAP ) || defined( DISTANCE ) || defined ( USE_SHADOWMAP ) || defined ( USE_TRANSMISSION ) || NUM_SPOT_LIGHT_COORDS > 0
	vec4 worldPosition = vec4( transformed, 1.0 );
	#ifdef USE_BATCHING
		worldPosition = batchingMatrix * worldPosition;
	#endif
	#ifdef USE_INSTANCING
		worldPosition = instanceMatrix * worldPosition;
	#endif
	worldPosition = modelMatrix * worldPosition;
#endif`;const cm=`varying vec2 vUv;
uniform mat3 uvTransform;
void main() {
	vUv = ( uvTransform * vec3( uv, 1 ) ).xy;
	gl_Position = vec4( position.xy, 1.0, 1.0 );
}`,hm=`uniform sampler2D t2D;
uniform float backgroundIntensity;
varying vec2 vUv;
void main() {
	vec4 texColor = texture2D( t2D, vUv );
	#ifdef DECODE_VIDEO_TEXTURE
		texColor = vec4( mix( pow( texColor.rgb * 0.9478672986 + vec3( 0.0521327014 ), vec3( 2.4 ) ), texColor.rgb * 0.0773993808, vec3( lessThanEqual( texColor.rgb, vec3( 0.04045 ) ) ) ), texColor.w );
	#endif
	texColor.rgb *= backgroundIntensity;
	gl_FragColor = texColor;
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
}`,um=`varying vec3 vWorldDirection;
#include <common>
void main() {
	vWorldDirection = transformDirection( position, modelMatrix );
	#include <begin_vertex>
	#include <project_vertex>
	gl_Position.z = gl_Position.w;
}`,dm=`#ifdef ENVMAP_TYPE_CUBE
	uniform samplerCube envMap;
#elif defined( ENVMAP_TYPE_CUBE_UV )
	uniform sampler2D envMap;
#endif
uniform float flipEnvMap;
uniform float backgroundBlurriness;
uniform float backgroundIntensity;
uniform mat3 backgroundRotation;
varying vec3 vWorldDirection;
#include <cube_uv_reflection_fragment>
void main() {
	#ifdef ENVMAP_TYPE_CUBE
		vec4 texColor = textureCube( envMap, backgroundRotation * vec3( flipEnvMap * vWorldDirection.x, vWorldDirection.yz ) );
	#elif defined( ENVMAP_TYPE_CUBE_UV )
		vec4 texColor = textureCubeUV( envMap, backgroundRotation * vWorldDirection, backgroundBlurriness );
	#else
		vec4 texColor = vec4( 0.0, 0.0, 0.0, 1.0 );
	#endif
	texColor.rgb *= backgroundIntensity;
	gl_FragColor = texColor;
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
}`,fm=`varying vec3 vWorldDirection;
#include <common>
void main() {
	vWorldDirection = transformDirection( position, modelMatrix );
	#include <begin_vertex>
	#include <project_vertex>
	gl_Position.z = gl_Position.w;
}`,pm=`uniform samplerCube tCube;
uniform float tFlip;
uniform float opacity;
varying vec3 vWorldDirection;
void main() {
	vec4 texColor = textureCube( tCube, vec3( tFlip * vWorldDirection.x, vWorldDirection.yz ) );
	gl_FragColor = texColor;
	gl_FragColor.a *= opacity;
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
}`,mm=`#include <common>
#include <batching_pars_vertex>
#include <uv_pars_vertex>
#include <displacementmap_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
varying vec2 vHighPrecisionZW;
void main() {
	#include <uv_vertex>
	#include <batching_vertex>
	#include <skinbase_vertex>
	#include <morphinstance_vertex>
	#ifdef USE_DISPLACEMENTMAP
		#include <beginnormal_vertex>
		#include <morphnormal_vertex>
		#include <skinnormal_vertex>
	#endif
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <skinning_vertex>
	#include <displacementmap_vertex>
	#include <project_vertex>
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
	vHighPrecisionZW = gl_Position.zw;
}`,gm=`#if DEPTH_PACKING == 3200
	uniform float opacity;
#endif
#include <common>
#include <packing>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <alphamap_pars_fragment>
#include <alphatest_pars_fragment>
#include <alphahash_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
varying vec2 vHighPrecisionZW;
void main() {
	vec4 diffuseColor = vec4( 1.0 );
	#include <clipping_planes_fragment>
	#if DEPTH_PACKING == 3200
		diffuseColor.a = opacity;
	#endif
	#include <map_fragment>
	#include <alphamap_fragment>
	#include <alphatest_fragment>
	#include <alphahash_fragment>
	#include <logdepthbuf_fragment>
	float fragCoordZ = 0.5 * vHighPrecisionZW[0] / vHighPrecisionZW[1] + 0.5;
	#if DEPTH_PACKING == 3200
		gl_FragColor = vec4( vec3( 1.0 - fragCoordZ ), opacity );
	#elif DEPTH_PACKING == 3201
		gl_FragColor = packDepthToRGBA( fragCoordZ );
	#elif DEPTH_PACKING == 3202
		gl_FragColor = vec4( packDepthToRGB( fragCoordZ ), 1.0 );
	#elif DEPTH_PACKING == 3203
		gl_FragColor = vec4( packDepthToRG( fragCoordZ ), 0.0, 1.0 );
	#endif
}`,vm=`#define DISTANCE
varying vec3 vWorldPosition;
#include <common>
#include <batching_pars_vertex>
#include <uv_pars_vertex>
#include <displacementmap_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <clipping_planes_pars_vertex>
void main() {
	#include <uv_vertex>
	#include <batching_vertex>
	#include <skinbase_vertex>
	#include <morphinstance_vertex>
	#ifdef USE_DISPLACEMENTMAP
		#include <beginnormal_vertex>
		#include <morphnormal_vertex>
		#include <skinnormal_vertex>
	#endif
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <skinning_vertex>
	#include <displacementmap_vertex>
	#include <project_vertex>
	#include <worldpos_vertex>
	#include <clipping_planes_vertex>
	vWorldPosition = worldPosition.xyz;
}`,xm=`#define DISTANCE
uniform vec3 referencePosition;
uniform float nearDistance;
uniform float farDistance;
varying vec3 vWorldPosition;
#include <common>
#include <packing>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <alphamap_pars_fragment>
#include <alphatest_pars_fragment>
#include <alphahash_pars_fragment>
#include <clipping_planes_pars_fragment>
void main () {
	vec4 diffuseColor = vec4( 1.0 );
	#include <clipping_planes_fragment>
	#include <map_fragment>
	#include <alphamap_fragment>
	#include <alphatest_fragment>
	#include <alphahash_fragment>
	float dist = length( vWorldPosition - referencePosition );
	dist = ( dist - nearDistance ) / ( farDistance - nearDistance );
	dist = saturate( dist );
	gl_FragColor = packDepthToRGBA( dist );
}`,_m=`varying vec3 vWorldDirection;
#include <common>
void main() {
	vWorldDirection = transformDirection( position, modelMatrix );
	#include <begin_vertex>
	#include <project_vertex>
}`,ym=`uniform sampler2D tEquirect;
varying vec3 vWorldDirection;
#include <common>
void main() {
	vec3 direction = normalize( vWorldDirection );
	vec2 sampleUV = equirectUv( direction );
	gl_FragColor = texture2D( tEquirect, sampleUV );
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
}`,Mm=`uniform float scale;
attribute float lineDistance;
varying float vLineDistance;
#include <common>
#include <uv_pars_vertex>
#include <color_pars_vertex>
#include <fog_pars_vertex>
#include <morphtarget_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
void main() {
	vLineDistance = scale * lineDistance;
	#include <uv_vertex>
	#include <color_vertex>
	#include <morphinstance_vertex>
	#include <morphcolor_vertex>
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <project_vertex>
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
	#include <fog_vertex>
}`,wm=`uniform vec3 diffuse;
uniform float opacity;
uniform float dashSize;
uniform float totalSize;
varying float vLineDistance;
#include <common>
#include <color_pars_fragment>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <fog_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( diffuse, opacity );
	#include <clipping_planes_fragment>
	if ( mod( vLineDistance, totalSize ) > dashSize ) {
		discard;
	}
	vec3 outgoingLight = vec3( 0.0 );
	#include <logdepthbuf_fragment>
	#include <map_fragment>
	#include <color_fragment>
	outgoingLight = diffuseColor.rgb;
	#include <opaque_fragment>
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
	#include <premultiplied_alpha_fragment>
}`,Sm=`#include <common>
#include <batching_pars_vertex>
#include <uv_pars_vertex>
#include <envmap_pars_vertex>
#include <color_pars_vertex>
#include <fog_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
void main() {
	#include <uv_vertex>
	#include <color_vertex>
	#include <morphinstance_vertex>
	#include <morphcolor_vertex>
	#include <batching_vertex>
	#if defined ( USE_ENVMAP ) || defined ( USE_SKINNING )
		#include <beginnormal_vertex>
		#include <morphnormal_vertex>
		#include <skinbase_vertex>
		#include <skinnormal_vertex>
		#include <defaultnormal_vertex>
	#endif
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <skinning_vertex>
	#include <project_vertex>
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
	#include <worldpos_vertex>
	#include <envmap_vertex>
	#include <fog_vertex>
}`,bm=`uniform vec3 diffuse;
uniform float opacity;
#ifndef FLAT_SHADED
	varying vec3 vNormal;
#endif
#include <common>
#include <dithering_pars_fragment>
#include <color_pars_fragment>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <alphamap_pars_fragment>
#include <alphatest_pars_fragment>
#include <alphahash_pars_fragment>
#include <aomap_pars_fragment>
#include <lightmap_pars_fragment>
#include <envmap_common_pars_fragment>
#include <envmap_pars_fragment>
#include <fog_pars_fragment>
#include <specularmap_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( diffuse, opacity );
	#include <clipping_planes_fragment>
	#include <logdepthbuf_fragment>
	#include <map_fragment>
	#include <color_fragment>
	#include <alphamap_fragment>
	#include <alphatest_fragment>
	#include <alphahash_fragment>
	#include <specularmap_fragment>
	ReflectedLight reflectedLight = ReflectedLight( vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ) );
	#ifdef USE_LIGHTMAP
		vec4 lightMapTexel = texture2D( lightMap, vLightMapUv );
		reflectedLight.indirectDiffuse += lightMapTexel.rgb * lightMapIntensity * RECIPROCAL_PI;
	#else
		reflectedLight.indirectDiffuse += vec3( 1.0 );
	#endif
	#include <aomap_fragment>
	reflectedLight.indirectDiffuse *= diffuseColor.rgb;
	vec3 outgoingLight = reflectedLight.indirectDiffuse;
	#include <envmap_fragment>
	#include <opaque_fragment>
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
	#include <premultiplied_alpha_fragment>
	#include <dithering_fragment>
}`,Tm=`#define LAMBERT
varying vec3 vViewPosition;
#include <common>
#include <batching_pars_vertex>
#include <uv_pars_vertex>
#include <displacementmap_pars_vertex>
#include <envmap_pars_vertex>
#include <color_pars_vertex>
#include <fog_pars_vertex>
#include <normal_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <shadowmap_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
void main() {
	#include <uv_vertex>
	#include <color_vertex>
	#include <morphinstance_vertex>
	#include <morphcolor_vertex>
	#include <batching_vertex>
	#include <beginnormal_vertex>
	#include <morphnormal_vertex>
	#include <skinbase_vertex>
	#include <skinnormal_vertex>
	#include <defaultnormal_vertex>
	#include <normal_vertex>
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <skinning_vertex>
	#include <displacementmap_vertex>
	#include <project_vertex>
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
	vViewPosition = - mvPosition.xyz;
	#include <worldpos_vertex>
	#include <envmap_vertex>
	#include <shadowmap_vertex>
	#include <fog_vertex>
}`,Am=`#define LAMBERT
uniform vec3 diffuse;
uniform vec3 emissive;
uniform float opacity;
#include <common>
#include <packing>
#include <dithering_pars_fragment>
#include <color_pars_fragment>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <alphamap_pars_fragment>
#include <alphatest_pars_fragment>
#include <alphahash_pars_fragment>
#include <aomap_pars_fragment>
#include <lightmap_pars_fragment>
#include <emissivemap_pars_fragment>
#include <envmap_common_pars_fragment>
#include <envmap_pars_fragment>
#include <fog_pars_fragment>
#include <bsdfs>
#include <lights_pars_begin>
#include <normal_pars_fragment>
#include <lights_lambert_pars_fragment>
#include <shadowmap_pars_fragment>
#include <bumpmap_pars_fragment>
#include <normalmap_pars_fragment>
#include <specularmap_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( diffuse, opacity );
	#include <clipping_planes_fragment>
	ReflectedLight reflectedLight = ReflectedLight( vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ) );
	vec3 totalEmissiveRadiance = emissive;
	#include <logdepthbuf_fragment>
	#include <map_fragment>
	#include <color_fragment>
	#include <alphamap_fragment>
	#include <alphatest_fragment>
	#include <alphahash_fragment>
	#include <specularmap_fragment>
	#include <normal_fragment_begin>
	#include <normal_fragment_maps>
	#include <emissivemap_fragment>
	#include <lights_lambert_fragment>
	#include <lights_fragment_begin>
	#include <lights_fragment_maps>
	#include <lights_fragment_end>
	#include <aomap_fragment>
	vec3 outgoingLight = reflectedLight.directDiffuse + reflectedLight.indirectDiffuse + totalEmissiveRadiance;
	#include <envmap_fragment>
	#include <opaque_fragment>
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
	#include <premultiplied_alpha_fragment>
	#include <dithering_fragment>
}`,Em=`#define MATCAP
varying vec3 vViewPosition;
#include <common>
#include <batching_pars_vertex>
#include <uv_pars_vertex>
#include <color_pars_vertex>
#include <displacementmap_pars_vertex>
#include <fog_pars_vertex>
#include <normal_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
void main() {
	#include <uv_vertex>
	#include <color_vertex>
	#include <morphinstance_vertex>
	#include <morphcolor_vertex>
	#include <batching_vertex>
	#include <beginnormal_vertex>
	#include <morphnormal_vertex>
	#include <skinbase_vertex>
	#include <skinnormal_vertex>
	#include <defaultnormal_vertex>
	#include <normal_vertex>
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <skinning_vertex>
	#include <displacementmap_vertex>
	#include <project_vertex>
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
	#include <fog_vertex>
	vViewPosition = - mvPosition.xyz;
}`,Cm=`#define MATCAP
uniform vec3 diffuse;
uniform float opacity;
uniform sampler2D matcap;
varying vec3 vViewPosition;
#include <common>
#include <dithering_pars_fragment>
#include <color_pars_fragment>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <alphamap_pars_fragment>
#include <alphatest_pars_fragment>
#include <alphahash_pars_fragment>
#include <fog_pars_fragment>
#include <normal_pars_fragment>
#include <bumpmap_pars_fragment>
#include <normalmap_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( diffuse, opacity );
	#include <clipping_planes_fragment>
	#include <logdepthbuf_fragment>
	#include <map_fragment>
	#include <color_fragment>
	#include <alphamap_fragment>
	#include <alphatest_fragment>
	#include <alphahash_fragment>
	#include <normal_fragment_begin>
	#include <normal_fragment_maps>
	vec3 viewDir = normalize( vViewPosition );
	vec3 x = normalize( vec3( viewDir.z, 0.0, - viewDir.x ) );
	vec3 y = cross( viewDir, x );
	vec2 uv = vec2( dot( x, normal ), dot( y, normal ) ) * 0.495 + 0.5;
	#ifdef USE_MATCAP
		vec4 matcapColor = texture2D( matcap, uv );
	#else
		vec4 matcapColor = vec4( vec3( mix( 0.2, 0.8, uv.y ) ), 1.0 );
	#endif
	vec3 outgoingLight = diffuseColor.rgb * matcapColor.rgb;
	#include <opaque_fragment>
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
	#include <premultiplied_alpha_fragment>
	#include <dithering_fragment>
}`,Rm=`#define NORMAL
#if defined( FLAT_SHADED ) || defined( USE_BUMPMAP ) || defined( USE_NORMALMAP_TANGENTSPACE )
	varying vec3 vViewPosition;
#endif
#include <common>
#include <batching_pars_vertex>
#include <uv_pars_vertex>
#include <displacementmap_pars_vertex>
#include <normal_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
void main() {
	#include <uv_vertex>
	#include <batching_vertex>
	#include <beginnormal_vertex>
	#include <morphinstance_vertex>
	#include <morphnormal_vertex>
	#include <skinbase_vertex>
	#include <skinnormal_vertex>
	#include <defaultnormal_vertex>
	#include <normal_vertex>
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <skinning_vertex>
	#include <displacementmap_vertex>
	#include <project_vertex>
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
#if defined( FLAT_SHADED ) || defined( USE_BUMPMAP ) || defined( USE_NORMALMAP_TANGENTSPACE )
	vViewPosition = - mvPosition.xyz;
#endif
}`,Im=`#define NORMAL
uniform float opacity;
#if defined( FLAT_SHADED ) || defined( USE_BUMPMAP ) || defined( USE_NORMALMAP_TANGENTSPACE )
	varying vec3 vViewPosition;
#endif
#include <packing>
#include <uv_pars_fragment>
#include <normal_pars_fragment>
#include <bumpmap_pars_fragment>
#include <normalmap_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( 0.0, 0.0, 0.0, opacity );
	#include <clipping_planes_fragment>
	#include <logdepthbuf_fragment>
	#include <normal_fragment_begin>
	#include <normal_fragment_maps>
	gl_FragColor = vec4( packNormalToRGB( normal ), diffuseColor.a );
	#ifdef OPAQUE
		gl_FragColor.a = 1.0;
	#endif
}`,Lm=`#define PHONG
varying vec3 vViewPosition;
#include <common>
#include <batching_pars_vertex>
#include <uv_pars_vertex>
#include <displacementmap_pars_vertex>
#include <envmap_pars_vertex>
#include <color_pars_vertex>
#include <fog_pars_vertex>
#include <normal_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <shadowmap_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
void main() {
	#include <uv_vertex>
	#include <color_vertex>
	#include <morphcolor_vertex>
	#include <batching_vertex>
	#include <beginnormal_vertex>
	#include <morphinstance_vertex>
	#include <morphnormal_vertex>
	#include <skinbase_vertex>
	#include <skinnormal_vertex>
	#include <defaultnormal_vertex>
	#include <normal_vertex>
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <skinning_vertex>
	#include <displacementmap_vertex>
	#include <project_vertex>
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
	vViewPosition = - mvPosition.xyz;
	#include <worldpos_vertex>
	#include <envmap_vertex>
	#include <shadowmap_vertex>
	#include <fog_vertex>
}`,Pm=`#define PHONG
uniform vec3 diffuse;
uniform vec3 emissive;
uniform vec3 specular;
uniform float shininess;
uniform float opacity;
#include <common>
#include <packing>
#include <dithering_pars_fragment>
#include <color_pars_fragment>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <alphamap_pars_fragment>
#include <alphatest_pars_fragment>
#include <alphahash_pars_fragment>
#include <aomap_pars_fragment>
#include <lightmap_pars_fragment>
#include <emissivemap_pars_fragment>
#include <envmap_common_pars_fragment>
#include <envmap_pars_fragment>
#include <fog_pars_fragment>
#include <bsdfs>
#include <lights_pars_begin>
#include <normal_pars_fragment>
#include <lights_phong_pars_fragment>
#include <shadowmap_pars_fragment>
#include <bumpmap_pars_fragment>
#include <normalmap_pars_fragment>
#include <specularmap_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( diffuse, opacity );
	#include <clipping_planes_fragment>
	ReflectedLight reflectedLight = ReflectedLight( vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ) );
	vec3 totalEmissiveRadiance = emissive;
	#include <logdepthbuf_fragment>
	#include <map_fragment>
	#include <color_fragment>
	#include <alphamap_fragment>
	#include <alphatest_fragment>
	#include <alphahash_fragment>
	#include <specularmap_fragment>
	#include <normal_fragment_begin>
	#include <normal_fragment_maps>
	#include <emissivemap_fragment>
	#include <lights_phong_fragment>
	#include <lights_fragment_begin>
	#include <lights_fragment_maps>
	#include <lights_fragment_end>
	#include <aomap_fragment>
	vec3 outgoingLight = reflectedLight.directDiffuse + reflectedLight.indirectDiffuse + reflectedLight.directSpecular + reflectedLight.indirectSpecular + totalEmissiveRadiance;
	#include <envmap_fragment>
	#include <opaque_fragment>
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
	#include <premultiplied_alpha_fragment>
	#include <dithering_fragment>
}`,Dm=`#define STANDARD
varying vec3 vViewPosition;
#ifdef USE_TRANSMISSION
	varying vec3 vWorldPosition;
#endif
#include <common>
#include <batching_pars_vertex>
#include <uv_pars_vertex>
#include <displacementmap_pars_vertex>
#include <color_pars_vertex>
#include <fog_pars_vertex>
#include <normal_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <shadowmap_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
void main() {
	#include <uv_vertex>
	#include <color_vertex>
	#include <morphinstance_vertex>
	#include <morphcolor_vertex>
	#include <batching_vertex>
	#include <beginnormal_vertex>
	#include <morphnormal_vertex>
	#include <skinbase_vertex>
	#include <skinnormal_vertex>
	#include <defaultnormal_vertex>
	#include <normal_vertex>
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <skinning_vertex>
	#include <displacementmap_vertex>
	#include <project_vertex>
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
	vViewPosition = - mvPosition.xyz;
	#include <worldpos_vertex>
	#include <shadowmap_vertex>
	#include <fog_vertex>
#ifdef USE_TRANSMISSION
	vWorldPosition = worldPosition.xyz;
#endif
}`,Nm=`#define STANDARD
#ifdef PHYSICAL
	#define IOR
	#define USE_SPECULAR
#endif
uniform vec3 diffuse;
uniform vec3 emissive;
uniform float roughness;
uniform float metalness;
uniform float opacity;
#ifdef IOR
	uniform float ior;
#endif
#ifdef USE_SPECULAR
	uniform float specularIntensity;
	uniform vec3 specularColor;
	#ifdef USE_SPECULAR_COLORMAP
		uniform sampler2D specularColorMap;
	#endif
	#ifdef USE_SPECULAR_INTENSITYMAP
		uniform sampler2D specularIntensityMap;
	#endif
#endif
#ifdef USE_CLEARCOAT
	uniform float clearcoat;
	uniform float clearcoatRoughness;
#endif
#ifdef USE_DISPERSION
	uniform float dispersion;
#endif
#ifdef USE_IRIDESCENCE
	uniform float iridescence;
	uniform float iridescenceIOR;
	uniform float iridescenceThicknessMinimum;
	uniform float iridescenceThicknessMaximum;
#endif
#ifdef USE_SHEEN
	uniform vec3 sheenColor;
	uniform float sheenRoughness;
	#ifdef USE_SHEEN_COLORMAP
		uniform sampler2D sheenColorMap;
	#endif
	#ifdef USE_SHEEN_ROUGHNESSMAP
		uniform sampler2D sheenRoughnessMap;
	#endif
#endif
#ifdef USE_ANISOTROPY
	uniform vec2 anisotropyVector;
	#ifdef USE_ANISOTROPYMAP
		uniform sampler2D anisotropyMap;
	#endif
#endif
varying vec3 vViewPosition;
#include <common>
#include <packing>
#include <dithering_pars_fragment>
#include <color_pars_fragment>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <alphamap_pars_fragment>
#include <alphatest_pars_fragment>
#include <alphahash_pars_fragment>
#include <aomap_pars_fragment>
#include <lightmap_pars_fragment>
#include <emissivemap_pars_fragment>
#include <iridescence_fragment>
#include <cube_uv_reflection_fragment>
#include <envmap_common_pars_fragment>
#include <envmap_physical_pars_fragment>
#include <fog_pars_fragment>
#include <lights_pars_begin>
#include <normal_pars_fragment>
#include <lights_physical_pars_fragment>
#include <transmission_pars_fragment>
#include <shadowmap_pars_fragment>
#include <bumpmap_pars_fragment>
#include <normalmap_pars_fragment>
#include <clearcoat_pars_fragment>
#include <iridescence_pars_fragment>
#include <roughnessmap_pars_fragment>
#include <metalnessmap_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( diffuse, opacity );
	#include <clipping_planes_fragment>
	ReflectedLight reflectedLight = ReflectedLight( vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ) );
	vec3 totalEmissiveRadiance = emissive;
	#include <logdepthbuf_fragment>
	#include <map_fragment>
	#include <color_fragment>
	#include <alphamap_fragment>
	#include <alphatest_fragment>
	#include <alphahash_fragment>
	#include <roughnessmap_fragment>
	#include <metalnessmap_fragment>
	#include <normal_fragment_begin>
	#include <normal_fragment_maps>
	#include <clearcoat_normal_fragment_begin>
	#include <clearcoat_normal_fragment_maps>
	#include <emissivemap_fragment>
	#include <lights_physical_fragment>
	#include <lights_fragment_begin>
	#include <lights_fragment_maps>
	#include <lights_fragment_end>
	#include <aomap_fragment>
	vec3 totalDiffuse = reflectedLight.directDiffuse + reflectedLight.indirectDiffuse;
	vec3 totalSpecular = reflectedLight.directSpecular + reflectedLight.indirectSpecular;
	#include <transmission_fragment>
	vec3 outgoingLight = totalDiffuse + totalSpecular + totalEmissiveRadiance;
	#ifdef USE_SHEEN
		float sheenEnergyComp = 1.0 - 0.157 * max3( material.sheenColor );
		outgoingLight = outgoingLight * sheenEnergyComp + sheenSpecularDirect + sheenSpecularIndirect;
	#endif
	#ifdef USE_CLEARCOAT
		float dotNVcc = saturate( dot( geometryClearcoatNormal, geometryViewDir ) );
		vec3 Fcc = F_Schlick( material.clearcoatF0, material.clearcoatF90, dotNVcc );
		outgoingLight = outgoingLight * ( 1.0 - material.clearcoat * Fcc ) + ( clearcoatSpecularDirect + clearcoatSpecularIndirect ) * material.clearcoat;
	#endif
	#include <opaque_fragment>
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
	#include <premultiplied_alpha_fragment>
	#include <dithering_fragment>
}`,Um=`#define TOON
varying vec3 vViewPosition;
#include <common>
#include <batching_pars_vertex>
#include <uv_pars_vertex>
#include <displacementmap_pars_vertex>
#include <color_pars_vertex>
#include <fog_pars_vertex>
#include <normal_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <shadowmap_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
void main() {
	#include <uv_vertex>
	#include <color_vertex>
	#include <morphinstance_vertex>
	#include <morphcolor_vertex>
	#include <batching_vertex>
	#include <beginnormal_vertex>
	#include <morphnormal_vertex>
	#include <skinbase_vertex>
	#include <skinnormal_vertex>
	#include <defaultnormal_vertex>
	#include <normal_vertex>
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <skinning_vertex>
	#include <displacementmap_vertex>
	#include <project_vertex>
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
	vViewPosition = - mvPosition.xyz;
	#include <worldpos_vertex>
	#include <shadowmap_vertex>
	#include <fog_vertex>
}`,Fm=`#define TOON
uniform vec3 diffuse;
uniform vec3 emissive;
uniform float opacity;
#include <common>
#include <packing>
#include <dithering_pars_fragment>
#include <color_pars_fragment>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <alphamap_pars_fragment>
#include <alphatest_pars_fragment>
#include <alphahash_pars_fragment>
#include <aomap_pars_fragment>
#include <lightmap_pars_fragment>
#include <emissivemap_pars_fragment>
#include <gradientmap_pars_fragment>
#include <fog_pars_fragment>
#include <bsdfs>
#include <lights_pars_begin>
#include <normal_pars_fragment>
#include <lights_toon_pars_fragment>
#include <shadowmap_pars_fragment>
#include <bumpmap_pars_fragment>
#include <normalmap_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( diffuse, opacity );
	#include <clipping_planes_fragment>
	ReflectedLight reflectedLight = ReflectedLight( vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ) );
	vec3 totalEmissiveRadiance = emissive;
	#include <logdepthbuf_fragment>
	#include <map_fragment>
	#include <color_fragment>
	#include <alphamap_fragment>
	#include <alphatest_fragment>
	#include <alphahash_fragment>
	#include <normal_fragment_begin>
	#include <normal_fragment_maps>
	#include <emissivemap_fragment>
	#include <lights_toon_fragment>
	#include <lights_fragment_begin>
	#include <lights_fragment_maps>
	#include <lights_fragment_end>
	#include <aomap_fragment>
	vec3 outgoingLight = reflectedLight.directDiffuse + reflectedLight.indirectDiffuse + totalEmissiveRadiance;
	#include <opaque_fragment>
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
	#include <premultiplied_alpha_fragment>
	#include <dithering_fragment>
}`,Bm=`uniform float size;
uniform float scale;
#include <common>
#include <color_pars_vertex>
#include <fog_pars_vertex>
#include <morphtarget_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
#ifdef USE_POINTS_UV
	varying vec2 vUv;
	uniform mat3 uvTransform;
#endif
void main() {
	#ifdef USE_POINTS_UV
		vUv = ( uvTransform * vec3( uv, 1 ) ).xy;
	#endif
	#include <color_vertex>
	#include <morphinstance_vertex>
	#include <morphcolor_vertex>
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <project_vertex>
	gl_PointSize = size;
	#ifdef USE_SIZEATTENUATION
		bool isPerspective = isPerspectiveMatrix( projectionMatrix );
		if ( isPerspective ) gl_PointSize *= ( scale / - mvPosition.z );
	#endif
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
	#include <worldpos_vertex>
	#include <fog_vertex>
}`,Om=`uniform vec3 diffuse;
uniform float opacity;
#include <common>
#include <color_pars_fragment>
#include <map_particle_pars_fragment>
#include <alphatest_pars_fragment>
#include <alphahash_pars_fragment>
#include <fog_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( diffuse, opacity );
	#include <clipping_planes_fragment>
	vec3 outgoingLight = vec3( 0.0 );
	#include <logdepthbuf_fragment>
	#include <map_particle_fragment>
	#include <color_fragment>
	#include <alphatest_fragment>
	#include <alphahash_fragment>
	outgoingLight = diffuseColor.rgb;
	#include <opaque_fragment>
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
	#include <premultiplied_alpha_fragment>
}`,km=`#include <common>
#include <batching_pars_vertex>
#include <fog_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <shadowmap_pars_vertex>
void main() {
	#include <batching_vertex>
	#include <beginnormal_vertex>
	#include <morphinstance_vertex>
	#include <morphnormal_vertex>
	#include <skinbase_vertex>
	#include <skinnormal_vertex>
	#include <defaultnormal_vertex>
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <skinning_vertex>
	#include <project_vertex>
	#include <logdepthbuf_vertex>
	#include <worldpos_vertex>
	#include <shadowmap_vertex>
	#include <fog_vertex>
}`,zm=`uniform vec3 color;
uniform float opacity;
#include <common>
#include <packing>
#include <fog_pars_fragment>
#include <bsdfs>
#include <lights_pars_begin>
#include <logdepthbuf_pars_fragment>
#include <shadowmap_pars_fragment>
#include <shadowmask_pars_fragment>
void main() {
	#include <logdepthbuf_fragment>
	gl_FragColor = vec4( color, opacity * ( 1.0 - getShadowMask() ) );
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
}`,Gm=`uniform float rotation;
uniform vec2 center;
#include <common>
#include <uv_pars_vertex>
#include <fog_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
void main() {
	#include <uv_vertex>
	vec4 mvPosition = modelViewMatrix[ 3 ];
	vec2 scale = vec2( length( modelMatrix[ 0 ].xyz ), length( modelMatrix[ 1 ].xyz ) );
	#ifndef USE_SIZEATTENUATION
		bool isPerspective = isPerspectiveMatrix( projectionMatrix );
		if ( isPerspective ) scale *= - mvPosition.z;
	#endif
	vec2 alignedPosition = ( position.xy - ( center - vec2( 0.5 ) ) ) * scale;
	vec2 rotatedPosition;
	rotatedPosition.x = cos( rotation ) * alignedPosition.x - sin( rotation ) * alignedPosition.y;
	rotatedPosition.y = sin( rotation ) * alignedPosition.x + cos( rotation ) * alignedPosition.y;
	mvPosition.xy += rotatedPosition;
	gl_Position = projectionMatrix * mvPosition;
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
	#include <fog_vertex>
}`,Hm=`uniform vec3 diffuse;
uniform float opacity;
#include <common>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <alphamap_pars_fragment>
#include <alphatest_pars_fragment>
#include <alphahash_pars_fragment>
#include <fog_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( diffuse, opacity );
	#include <clipping_planes_fragment>
	vec3 outgoingLight = vec3( 0.0 );
	#include <logdepthbuf_fragment>
	#include <map_fragment>
	#include <alphamap_fragment>
	#include <alphatest_fragment>
	#include <alphahash_fragment>
	outgoingLight = diffuseColor.rgb;
	#include <opaque_fragment>
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
}`,Ze={alphahash_fragment:hf,alphahash_pars_fragment:uf,alphamap_fragment:df,alphamap_pars_fragment:ff,alphatest_fragment:pf,alphatest_pars_fragment:mf,aomap_fragment:gf,aomap_pars_fragment:vf,batching_pars_vertex:xf,batching_vertex:_f,begin_vertex:yf,beginnormal_vertex:Mf,bsdfs:wf,iridescence_fragment:Sf,bumpmap_pars_fragment:bf,clipping_planes_fragment:Tf,clipping_planes_pars_fragment:Af,clipping_planes_pars_vertex:Ef,clipping_planes_vertex:Cf,color_fragment:Rf,color_pars_fragment:If,color_pars_vertex:Lf,color_vertex:Pf,common:Df,cube_uv_reflection_fragment:Nf,defaultnormal_vertex:Uf,displacementmap_pars_vertex:Ff,displacementmap_vertex:Bf,emissivemap_fragment:Of,emissivemap_pars_fragment:kf,colorspace_fragment:zf,colorspace_pars_fragment:Gf,envmap_fragment:Hf,envmap_common_pars_fragment:Wf,envmap_pars_fragment:Vf,envmap_pars_vertex:Xf,envmap_physical_pars_fragment:ip,envmap_vertex:Yf,fog_vertex:Zf,fog_pars_vertex:qf,fog_fragment:Kf,fog_pars_fragment:jf,gradientmap_pars_fragment:Jf,lightmap_pars_fragment:Qf,lights_lambert_fragment:$f,lights_lambert_pars_fragment:ep,lights_pars_begin:tp,lights_toon_fragment:np,lights_toon_pars_fragment:sp,lights_phong_fragment:rp,lights_phong_pars_fragment:ap,lights_physical_fragment:op,lights_physical_pars_fragment:lp,lights_fragment_begin:cp,lights_fragment_maps:hp,lights_fragment_end:up,logdepthbuf_fragment:dp,logdepthbuf_pars_fragment:fp,logdepthbuf_pars_vertex:pp,logdepthbuf_vertex:mp,map_fragment:gp,map_pars_fragment:vp,map_particle_fragment:xp,map_particle_pars_fragment:_p,metalnessmap_fragment:yp,metalnessmap_pars_fragment:Mp,morphinstance_vertex:wp,morphcolor_vertex:Sp,morphnormal_vertex:bp,morphtarget_pars_vertex:Tp,morphtarget_vertex:Ap,normal_fragment_begin:Ep,normal_fragment_maps:Cp,normal_pars_fragment:Rp,normal_pars_vertex:Ip,normal_vertex:Lp,normalmap_pars_fragment:Pp,clearcoat_normal_fragment_begin:Dp,clearcoat_normal_fragment_maps:Np,clearcoat_pars_fragment:Up,iridescence_pars_fragment:Fp,opaque_fragment:Bp,packing:Op,premultiplied_alpha_fragment:kp,project_vertex:zp,dithering_fragment:Gp,dithering_pars_fragment:Hp,roughnessmap_fragment:Wp,roughnessmap_pars_fragment:Vp,shadowmap_pars_fragment:Xp,shadowmap_pars_vertex:Yp,shadowmap_vertex:Zp,shadowmask_pars_fragment:qp,skinbase_vertex:Kp,skinning_pars_vertex:jp,skinning_vertex:Jp,skinnormal_vertex:Qp,specularmap_fragment:$p,specularmap_pars_fragment:em,tonemapping_fragment:tm,tonemapping_pars_fragment:im,transmission_fragment:nm,transmission_pars_fragment:sm,uv_pars_fragment:rm,uv_pars_vertex:am,uv_vertex:om,worldpos_vertex:lm,background_vert:cm,background_frag:hm,backgroundCube_vert:um,backgroundCube_frag:dm,cube_vert:fm,cube_frag:pm,depth_vert:mm,depth_frag:gm,distanceRGBA_vert:vm,distanceRGBA_frag:xm,equirect_vert:_m,equirect_frag:ym,linedashed_vert:Mm,linedashed_frag:wm,meshbasic_vert:Sm,meshbasic_frag:bm,meshlambert_vert:Tm,meshlambert_frag:Am,meshmatcap_vert:Em,meshmatcap_frag:Cm,meshnormal_vert:Rm,meshnormal_frag:Im,meshphong_vert:Lm,meshphong_frag:Pm,meshphysical_vert:Dm,meshphysical_frag:Nm,meshtoon_vert:Um,meshtoon_frag:Fm,points_vert:Bm,points_frag:Om,shadow_vert:km,shadow_frag:zm,sprite_vert:Gm,sprite_frag:Hm},fe={common:{diffuse:{value:new ge(16777215)},opacity:{value:1},map:{value:null},mapTransform:{value:new We},alphaMap:{value:null},alphaMapTransform:{value:new We},alphaTest:{value:0}},specularmap:{specularMap:{value:null},specularMapTransform:{value:new We}},envmap:{envMap:{value:null},envMapRotation:{value:new We},flipEnvMap:{value:-1},reflectivity:{value:1},ior:{value:1.5},refractionRatio:{value:.98}},aomap:{aoMap:{value:null},aoMapIntensity:{value:1},aoMapTransform:{value:new We}},lightmap:{lightMap:{value:null},lightMapIntensity:{value:1},lightMapTransform:{value:new We}},bumpmap:{bumpMap:{value:null},bumpMapTransform:{value:new We},bumpScale:{value:1}},normalmap:{normalMap:{value:null},normalMapTransform:{value:new We},normalScale:{value:new Q(1,1)}},displacementmap:{displacementMap:{value:null},displacementMapTransform:{value:new We},displacementScale:{value:1},displacementBias:{value:0}},emissivemap:{emissiveMap:{value:null},emissiveMapTransform:{value:new We}},metalnessmap:{metalnessMap:{value:null},metalnessMapTransform:{value:new We}},roughnessmap:{roughnessMap:{value:null},roughnessMapTransform:{value:new We}},gradientmap:{gradientMap:{value:null}},fog:{fogDensity:{value:25e-5},fogNear:{value:1},fogFar:{value:2e3},fogColor:{value:new ge(16777215)}},lights:{ambientLightColor:{value:[]},lightProbe:{value:[]},directionalLights:{value:[],properties:{direction:{},color:{}}},directionalLightShadows:{value:[],properties:{shadowIntensity:1,shadowBias:{},shadowNormalBias:{},shadowRadius:{},shadowMapSize:{}}},directionalShadowMap:{value:[]},directionalShadowMatrix:{value:[]},spotLights:{value:[],properties:{color:{},position:{},direction:{},distance:{},coneCos:{},penumbraCos:{},decay:{}}},spotLightShadows:{value:[],properties:{shadowIntensity:1,shadowBias:{},shadowNormalBias:{},shadowRadius:{},shadowMapSize:{}}},spotLightMap:{value:[]},spotShadowMap:{value:[]},spotLightMatrix:{value:[]},pointLights:{value:[],properties:{color:{},position:{},decay:{},distance:{}}},pointLightShadows:{value:[],properties:{shadowIntensity:1,shadowBias:{},shadowNormalBias:{},shadowRadius:{},shadowMapSize:{},shadowCameraNear:{},shadowCameraFar:{}}},pointShadowMap:{value:[]},pointShadowMatrix:{value:[]},hemisphereLights:{value:[],properties:{direction:{},skyColor:{},groundColor:{}}},rectAreaLights:{value:[],properties:{color:{},position:{},width:{},height:{}}},ltc_1:{value:null},ltc_2:{value:null}},points:{diffuse:{value:new ge(16777215)},opacity:{value:1},size:{value:1},scale:{value:1},map:{value:null},alphaMap:{value:null},alphaMapTransform:{value:new We},alphaTest:{value:0},uvTransform:{value:new We}},sprite:{diffuse:{value:new ge(16777215)},opacity:{value:1},center:{value:new Q(.5,.5)},rotation:{value:0},map:{value:null},mapTransform:{value:new We},alphaMap:{value:null},alphaMapTransform:{value:new We},alphaTest:{value:0}}},xi={basic:{uniforms:Ot([fe.common,fe.specularmap,fe.envmap,fe.aomap,fe.lightmap,fe.fog]),vertexShader:Ze.meshbasic_vert,fragmentShader:Ze.meshbasic_frag},lambert:{uniforms:Ot([fe.common,fe.specularmap,fe.envmap,fe.aomap,fe.lightmap,fe.emissivemap,fe.bumpmap,fe.normalmap,fe.displacementmap,fe.fog,fe.lights,{emissive:{value:new ge(0)}}]),vertexShader:Ze.meshlambert_vert,fragmentShader:Ze.meshlambert_frag},phong:{uniforms:Ot([fe.common,fe.specularmap,fe.envmap,fe.aomap,fe.lightmap,fe.emissivemap,fe.bumpmap,fe.normalmap,fe.displacementmap,fe.fog,fe.lights,{emissive:{value:new ge(0)},specular:{value:new ge(1118481)},shininess:{value:30}}]),vertexShader:Ze.meshphong_vert,fragmentShader:Ze.meshphong_frag},standard:{uniforms:Ot([fe.common,fe.envmap,fe.aomap,fe.lightmap,fe.emissivemap,fe.bumpmap,fe.normalmap,fe.displacementmap,fe.roughnessmap,fe.metalnessmap,fe.fog,fe.lights,{emissive:{value:new ge(0)},roughness:{value:1},metalness:{value:0},envMapIntensity:{value:1}}]),vertexShader:Ze.meshphysical_vert,fragmentShader:Ze.meshphysical_frag},toon:{uniforms:Ot([fe.common,fe.aomap,fe.lightmap,fe.emissivemap,fe.bumpmap,fe.normalmap,fe.displacementmap,fe.gradientmap,fe.fog,fe.lights,{emissive:{value:new ge(0)}}]),vertexShader:Ze.meshtoon_vert,fragmentShader:Ze.meshtoon_frag},matcap:{uniforms:Ot([fe.common,fe.bumpmap,fe.normalmap,fe.displacementmap,fe.fog,{matcap:{value:null}}]),vertexShader:Ze.meshmatcap_vert,fragmentShader:Ze.meshmatcap_frag},points:{uniforms:Ot([fe.points,fe.fog]),vertexShader:Ze.points_vert,fragmentShader:Ze.points_frag},dashed:{uniforms:Ot([fe.common,fe.fog,{scale:{value:1},dashSize:{value:1},totalSize:{value:2}}]),vertexShader:Ze.linedashed_vert,fragmentShader:Ze.linedashed_frag},depth:{uniforms:Ot([fe.common,fe.displacementmap]),vertexShader:Ze.depth_vert,fragmentShader:Ze.depth_frag},normal:{uniforms:Ot([fe.common,fe.bumpmap,fe.normalmap,fe.displacementmap,{opacity:{value:1}}]),vertexShader:Ze.meshnormal_vert,fragmentShader:Ze.meshnormal_frag},sprite:{uniforms:Ot([fe.sprite,fe.fog]),vertexShader:Ze.sprite_vert,fragmentShader:Ze.sprite_frag},background:{uniforms:{uvTransform:{value:new We},t2D:{value:null},backgroundIntensity:{value:1}},vertexShader:Ze.background_vert,fragmentShader:Ze.background_frag},backgroundCube:{uniforms:{envMap:{value:null},flipEnvMap:{value:-1},backgroundBlurriness:{value:0},backgroundIntensity:{value:1},backgroundRotation:{value:new We}},vertexShader:Ze.backgroundCube_vert,fragmentShader:Ze.backgroundCube_frag},cube:{uniforms:{tCube:{value:null},tFlip:{value:-1},opacity:{value:1}},vertexShader:Ze.cube_vert,fragmentShader:Ze.cube_frag},equirect:{uniforms:{tEquirect:{value:null}},vertexShader:Ze.equirect_vert,fragmentShader:Ze.equirect_frag},distanceRGBA:{uniforms:Ot([fe.common,fe.displacementmap,{referencePosition:{value:new y},nearDistance:{value:1},farDistance:{value:1e3}}]),vertexShader:Ze.distanceRGBA_vert,fragmentShader:Ze.distanceRGBA_frag},shadow:{uniforms:Ot([fe.lights,fe.fog,{color:{value:new ge(0)},opacity:{value:1}}]),vertexShader:Ze.shadow_vert,fragmentShader:Ze.shadow_frag}};xi.physical={uniforms:Ot([xi.standard.uniforms,{clearcoat:{value:0},clearcoatMap:{value:null},clearcoatMapTransform:{value:new We},clearcoatNormalMap:{value:null},clearcoatNormalMapTransform:{value:new We},clearcoatNormalScale:{value:new Q(1,1)},clearcoatRoughness:{value:0},clearcoatRoughnessMap:{value:null},clearcoatRoughnessMapTransform:{value:new We},dispersion:{value:0},iridescence:{value:0},iridescenceMap:{value:null},iridescenceMapTransform:{value:new We},iridescenceIOR:{value:1.3},iridescenceThicknessMinimum:{value:100},iridescenceThicknessMaximum:{value:400},iridescenceThicknessMap:{value:null},iridescenceThicknessMapTransform:{value:new We},sheen:{value:0},sheenColor:{value:new ge(0)},sheenColorMap:{value:null},sheenColorMapTransform:{value:new We},sheenRoughness:{value:1},sheenRoughnessMap:{value:null},sheenRoughnessMapTransform:{value:new We},transmission:{value:0},transmissionMap:{value:null},transmissionMapTransform:{value:new We},transmissionSamplerSize:{value:new Q},transmissionSamplerMap:{value:null},thickness:{value:0},thicknessMap:{value:null},thicknessMapTransform:{value:new We},attenuationDistance:{value:0},attenuationColor:{value:new ge(0)},specularColor:{value:new ge(1,1,1)},specularColorMap:{value:null},specularColorMapTransform:{value:new We},specularIntensity:{value:1},specularIntensityMap:{value:null},specularIntensityMapTransform:{value:new We},anisotropyVector:{value:new Q},anisotropyMap:{value:null},anisotropyMapTransform:{value:new We}}]),vertexShader:Ze.meshphysical_vert,fragmentShader:Ze.meshphysical_frag};const mr={r:0,b:0,g:0},cn=new oi,Wm=new Oe;function Vm(r,e,t,i,n,s,a){const o=new ge(0);let l=s===!0?0:1,c,h,d=null,u=0,f=null;function g(w){let M=w.isScene===!0?w.background:null;return M&&M.isTexture&&(M=(w.backgroundBlurriness>0?t:e).get(M)),M}function v(w){let M=!1;const x=g(w);x===null?p(o,l):x&&x.isColor&&(p(x,1),M=!0);const R=r.xr.getEnvironmentBlendMode();R==="additive"?i.buffers.color.setClear(0,0,0,1,a):R==="alpha-blend"&&i.buffers.color.setClear(0,0,0,0,a),(r.autoClear||M)&&(i.buffers.depth.setTest(!0),i.buffers.depth.setMask(!0),i.buffers.color.setMask(!0),r.clear(r.autoClearColor,r.autoClearDepth,r.autoClearStencil))}function m(w,M){const x=g(M);x&&(x.isCubeTexture||x.mapping===Jr)?(h===void 0&&(h=new Fe(new Mn(1,1,1),new gt({name:"BackgroundCubeMaterial",uniforms:ss(xi.backgroundCube.uniforms),vertexShader:xi.backgroundCube.vertexShader,fragmentShader:xi.backgroundCube.fragmentShader,side:Ft,depthTest:!1,depthWrite:!1,fog:!1})),h.geometry.deleteAttribute("normal"),h.geometry.deleteAttribute("uv"),h.onBeforeRender=function(R,E,C){this.matrixWorld.copyPosition(C.matrixWorld)},Object.defineProperty(h.material,"envMap",{get:function(){return this.uniforms.envMap.value}}),n.update(h)),cn.copy(M.backgroundRotation),cn.x*=-1,cn.y*=-1,cn.z*=-1,x.isCubeTexture&&x.isRenderTargetTexture===!1&&(cn.y*=-1,cn.z*=-1),h.material.uniforms.envMap.value=x,h.material.uniforms.flipEnvMap.value=x.isCubeTexture&&x.isRenderTargetTexture===!1?-1:1,h.material.uniforms.backgroundBlurriness.value=M.backgroundBlurriness,h.material.uniforms.backgroundIntensity.value=M.backgroundIntensity,h.material.uniforms.backgroundRotation.value.setFromMatrix4(Wm.makeRotationFromEuler(cn)),h.material.toneMapped=je.getTransfer(x.colorSpace)!==at,(d!==x||u!==x.version||f!==r.toneMapping)&&(h.material.needsUpdate=!0,d=x,u=x.version,f=r.toneMapping),h.layers.enableAll(),w.unshift(h,h.geometry,h.material,0,0,null)):x&&x.isTexture&&(c===void 0&&(c=new Fe(new Nt(2,2),new gt({name:"BackgroundMaterial",uniforms:ss(xi.background.uniforms),vertexShader:xi.background.vertexShader,fragmentShader:xi.background.fragmentShader,side:ki,depthTest:!1,depthWrite:!1,fog:!1})),c.geometry.deleteAttribute("normal"),Object.defineProperty(c.material,"map",{get:function(){return this.uniforms.t2D.value}}),n.update(c)),c.material.uniforms.t2D.value=x,c.material.uniforms.backgroundIntensity.value=M.backgroundIntensity,c.material.toneMapped=je.getTransfer(x.colorSpace)!==at,x.matrixAutoUpdate===!0&&x.updateMatrix(),c.material.uniforms.uvTransform.value.copy(x.matrix),(d!==x||u!==x.version||f!==r.toneMapping)&&(c.material.needsUpdate=!0,d=x,u=x.version,f=r.toneMapping),c.layers.enableAll(),w.unshift(c,c.geometry,c.material,0,0,null))}function p(w,M){w.getRGB(mr,Zh(r)),i.buffers.color.setClear(mr.r,mr.g,mr.b,M,a)}return{getClearColor:function(){return o},setClearColor:function(w,M=1){o.set(w),l=M,p(o,l)},getClearAlpha:function(){return l},setClearAlpha:function(w){l=w,p(o,l)},render:v,addToRenderList:m}}function Xm(r,e){const t=r.getParameter(r.MAX_VERTEX_ATTRIBS),i={},n=u(null);let s=n,a=!1;function o(b,P,D,k,Y){let j=!1;const X=d(k,D,P);s!==X&&(s=X,c(s.object)),j=f(b,k,D,Y),j&&g(b,k,D,Y),Y!==null&&e.update(Y,r.ELEMENT_ARRAY_BUFFER),(j||a)&&(a=!1,x(b,P,D,k),Y!==null&&r.bindBuffer(r.ELEMENT_ARRAY_BUFFER,e.get(Y).buffer))}function l(){return r.createVertexArray()}function c(b){return r.bindVertexArray(b)}function h(b){return r.deleteVertexArray(b)}function d(b,P,D){const k=D.wireframe===!0;let Y=i[b.id];Y===void 0&&(Y={},i[b.id]=Y);let j=Y[P.id];j===void 0&&(j={},Y[P.id]=j);let X=j[k];return X===void 0&&(X=u(l()),j[k]=X),X}function u(b){const P=[],D=[],k=[];for(let Y=0;Y<t;Y++)P[Y]=0,D[Y]=0,k[Y]=0;return{geometry:null,program:null,wireframe:!1,newAttributes:P,enabledAttributes:D,attributeDivisors:k,object:b,attributes:{},index:null}}function f(b,P,D,k){const Y=s.attributes,j=P.attributes;let X=0;const ie=D.getAttributes();for(const V in ie)if(ie[V].location>=0){const xe=Y[V];let be=j[V];if(be===void 0&&(V==="instanceMatrix"&&b.instanceMatrix&&(be=b.instanceMatrix),V==="instanceColor"&&b.instanceColor&&(be=b.instanceColor)),xe===void 0||xe.attribute!==be||be&&xe.data!==be.data)return!0;X++}return s.attributesNum!==X||s.index!==k}function g(b,P,D,k){const Y={},j=P.attributes;let X=0;const ie=D.getAttributes();for(const V in ie)if(ie[V].location>=0){let xe=j[V];xe===void 0&&(V==="instanceMatrix"&&b.instanceMatrix&&(xe=b.instanceMatrix),V==="instanceColor"&&b.instanceColor&&(xe=b.instanceColor));const be={};be.attribute=xe,xe&&xe.data&&(be.data=xe.data),Y[V]=be,X++}s.attributes=Y,s.attributesNum=X,s.index=k}function v(){const b=s.newAttributes;for(let P=0,D=b.length;P<D;P++)b[P]=0}function m(b){p(b,0)}function p(b,P){const D=s.newAttributes,k=s.enabledAttributes,Y=s.attributeDivisors;D[b]=1,k[b]===0&&(r.enableVertexAttribArray(b),k[b]=1),Y[b]!==P&&(r.vertexAttribDivisor(b,P),Y[b]=P)}function w(){const b=s.newAttributes,P=s.enabledAttributes;for(let D=0,k=P.length;D<k;D++)P[D]!==b[D]&&(r.disableVertexAttribArray(D),P[D]=0)}function M(b,P,D,k,Y,j,X){X===!0?r.vertexAttribIPointer(b,P,D,Y,j):r.vertexAttribPointer(b,P,D,k,Y,j)}function x(b,P,D,k){v();const Y=k.attributes,j=D.getAttributes(),X=P.defaultAttributeValues;for(const ie in j){const V=j[ie];if(V.location>=0){let he=Y[ie];if(he===void 0&&(ie==="instanceMatrix"&&b.instanceMatrix&&(he=b.instanceMatrix),ie==="instanceColor"&&b.instanceColor&&(he=b.instanceColor)),he!==void 0){const xe=he.normalized,be=he.itemSize,He=e.get(he);if(He===void 0)continue;const Je=He.buffer,J=He.type,ae=He.bytesPerElement,Ce=J===r.INT||J===r.UNSIGNED_INT||he.gpuType===Jo;if(he.isInterleavedBufferAttribute){const me=he.data,Ne=me.stride,B=he.offset;if(me.isInstancedInterleavedBuffer){for(let G=0;G<V.locationSize;G++)p(V.location+G,me.meshPerAttribute);b.isInstancedMesh!==!0&&k._maxInstanceCount===void 0&&(k._maxInstanceCount=me.meshPerAttribute*me.count)}else for(let G=0;G<V.locationSize;G++)m(V.location+G);r.bindBuffer(r.ARRAY_BUFFER,Je);for(let G=0;G<V.locationSize;G++)M(V.location+G,be/V.locationSize,J,xe,Ne*ae,(B+be/V.locationSize*G)*ae,Ce)}else{if(he.isInstancedBufferAttribute){for(let me=0;me<V.locationSize;me++)p(V.location+me,he.meshPerAttribute);b.isInstancedMesh!==!0&&k._maxInstanceCount===void 0&&(k._maxInstanceCount=he.meshPerAttribute*he.count)}else for(let me=0;me<V.locationSize;me++)m(V.location+me);r.bindBuffer(r.ARRAY_BUFFER,Je);for(let me=0;me<V.locationSize;me++)M(V.location+me,be/V.locationSize,J,xe,be*ae,be/V.locationSize*me*ae,Ce)}}else if(X!==void 0){const xe=X[ie];if(xe!==void 0)switch(xe.length){case 2:r.vertexAttrib2fv(V.location,xe);break;case 3:r.vertexAttrib3fv(V.location,xe);break;case 4:r.vertexAttrib4fv(V.location,xe);break;default:r.vertexAttrib1fv(V.location,xe)}}}}w()}function R(){L();for(const b in i){const P=i[b];for(const D in P){const k=P[D];for(const Y in k)h(k[Y].object),delete k[Y];delete P[D]}delete i[b]}}function E(b){if(i[b.id]===void 0)return;const P=i[b.id];for(const D in P){const k=P[D];for(const Y in k)h(k[Y].object),delete k[Y];delete P[D]}delete i[b.id]}function C(b){for(const P in i){const D=i[P];if(D[b.id]===void 0)continue;const k=D[b.id];for(const Y in k)h(k[Y].object),delete k[Y];delete D[b.id]}}function L(){_(),a=!0,s!==n&&(s=n,c(s.object))}function _(){n.geometry=null,n.program=null,n.wireframe=!1}return{setup:o,reset:L,resetDefaultState:_,dispose:R,releaseStatesOfGeometry:E,releaseStatesOfProgram:C,initAttributes:v,enableAttribute:m,disableUnusedAttributes:w}}function Ym(r,e,t){let i;function n(c){i=c}function s(c,h){r.drawArrays(i,c,h),t.update(h,i,1)}function a(c,h,d){d!==0&&(r.drawArraysInstanced(i,c,h,d),t.update(h,i,d))}function o(c,h,d){if(d===0)return;e.get("WEBGL_multi_draw").multiDrawArraysWEBGL(i,c,0,h,0,d);let f=0;for(let g=0;g<d;g++)f+=h[g];t.update(f,i,1)}function l(c,h,d,u){if(d===0)return;const f=e.get("WEBGL_multi_draw");if(f===null)for(let g=0;g<c.length;g++)a(c[g],h[g],u[g]);else{f.multiDrawArraysInstancedWEBGL(i,c,0,h,0,u,0,d);let g=0;for(let v=0;v<d;v++)g+=h[v]*u[v];t.update(g,i,1)}}this.setMode=n,this.render=s,this.renderInstances=a,this.renderMultiDraw=o,this.renderMultiDrawInstances=l}function Zm(r,e,t,i){let n;function s(){if(n!==void 0)return n;if(e.has("EXT_texture_filter_anisotropic")===!0){const C=e.get("EXT_texture_filter_anisotropic");n=r.getParameter(C.MAX_TEXTURE_MAX_ANISOTROPY_EXT)}else n=0;return n}function a(C){return!(C!==si&&i.convert(C)!==r.getParameter(r.IMPLEMENTATION_COLOR_READ_FORMAT))}function o(C){const L=C===ri&&(e.has("EXT_color_buffer_half_float")||e.has("EXT_color_buffer_float"));return!(C!==zi&&i.convert(C)!==r.getParameter(r.IMPLEMENTATION_COLOR_READ_TYPE)&&C!==pi&&!L)}function l(C){if(C==="highp"){if(r.getShaderPrecisionFormat(r.VERTEX_SHADER,r.HIGH_FLOAT).precision>0&&r.getShaderPrecisionFormat(r.FRAGMENT_SHADER,r.HIGH_FLOAT).precision>0)return"highp";C="mediump"}return C==="mediump"&&r.getShaderPrecisionFormat(r.VERTEX_SHADER,r.MEDIUM_FLOAT).precision>0&&r.getShaderPrecisionFormat(r.FRAGMENT_SHADER,r.MEDIUM_FLOAT).precision>0?"mediump":"lowp"}let c=t.precision!==void 0?t.precision:"highp";const h=l(c);h!==c&&(console.warn("THREE.WebGLRenderer:",c,"not supported, using",h,"instead."),c=h);const d=t.logarithmicDepthBuffer===!0,u=t.reverseDepthBuffer===!0&&e.has("EXT_clip_control"),f=r.getParameter(r.MAX_TEXTURE_IMAGE_UNITS),g=r.getParameter(r.MAX_VERTEX_TEXTURE_IMAGE_UNITS),v=r.getParameter(r.MAX_TEXTURE_SIZE),m=r.getParameter(r.MAX_CUBE_MAP_TEXTURE_SIZE),p=r.getParameter(r.MAX_VERTEX_ATTRIBS),w=r.getParameter(r.MAX_VERTEX_UNIFORM_VECTORS),M=r.getParameter(r.MAX_VARYING_VECTORS),x=r.getParameter(r.MAX_FRAGMENT_UNIFORM_VECTORS),R=g>0,E=r.getParameter(r.MAX_SAMPLES);return{isWebGL2:!0,getMaxAnisotropy:s,getMaxPrecision:l,textureFormatReadable:a,textureTypeReadable:o,precision:c,logarithmicDepthBuffer:d,reverseDepthBuffer:u,maxTextures:f,maxVertexTextures:g,maxTextureSize:v,maxCubemapSize:m,maxAttributes:p,maxVertexUniforms:w,maxVaryings:M,maxFragmentUniforms:x,vertexTextures:R,maxSamples:E}}function qm(r){const e=this;let t=null,i=0,n=!1,s=!1;const a=new dn,o=new We,l={value:null,needsUpdate:!1};this.uniform=l,this.numPlanes=0,this.numIntersection=0,this.init=function(d,u){const f=d.length!==0||u||i!==0||n;return n=u,i=d.length,f},this.beginShadows=function(){s=!0,h(null)},this.endShadows=function(){s=!1},this.setGlobalState=function(d,u){t=h(d,u,0)},this.setState=function(d,u,f){const g=d.clippingPlanes,v=d.clipIntersection,m=d.clipShadows,p=r.get(d);if(!n||g===null||g.length===0||s&&!m)s?h(null):c();else{const w=s?0:i,M=w*4;let x=p.clippingState||null;l.value=x,x=h(g,u,M,f);for(let R=0;R!==M;++R)x[R]=t[R];p.clippingState=x,this.numIntersection=v?this.numPlanes:0,this.numPlanes+=w}};function c(){l.value!==t&&(l.value=t,l.needsUpdate=i>0),e.numPlanes=i,e.numIntersection=0}function h(d,u,f,g){const v=d!==null?d.length:0;let m=null;if(v!==0){if(m=l.value,g!==!0||m===null){const p=f+v*4,w=u.matrixWorldInverse;o.getNormalMatrix(w),(m===null||m.length<p)&&(m=new Float32Array(p));for(let M=0,x=f;M!==v;++M,x+=4)a.copy(d[M]).applyMatrix4(w,o),a.normal.toArray(m,x),m[x+3]=a.constant}l.value=m,l.needsUpdate=!0}return e.numPlanes=v,e.numIntersection=0,m}}function Km(r){let e=new WeakMap;function t(a,o){return o===so?a.mapping=$n:o===ro&&(a.mapping=es),a}function i(a){if(a&&a.isTexture){const o=a.mapping;if(o===so||o===ro)if(e.has(a)){const l=e.get(a).texture;return t(l,a.mapping)}else{const l=a.image;if(l&&l.height>0){const c=new af(l.height);return c.fromEquirectangularTexture(r,a),e.set(a,c),a.addEventListener("dispose",n),t(c.texture,a.mapping)}else return null}}return a}function n(a){const o=a.target;o.removeEventListener("dispose",n);const l=e.get(o);l!==void 0&&(e.delete(o),l.dispose())}function s(){e=new WeakMap}return{get:i,dispose:s}}class $r extends qh{constructor(e=-1,t=1,i=1,n=-1,s=.1,a=2e3){super(),this.isOrthographicCamera=!0,this.type="OrthographicCamera",this.zoom=1,this.view=null,this.left=e,this.right=t,this.top=i,this.bottom=n,this.near=s,this.far=a,this.updateProjectionMatrix()}copy(e,t){return super.copy(e,t),this.left=e.left,this.right=e.right,this.top=e.top,this.bottom=e.bottom,this.near=e.near,this.far=e.far,this.zoom=e.zoom,this.view=e.view===null?null:Object.assign({},e.view),this}setViewOffset(e,t,i,n,s,a){this.view===null&&(this.view={enabled:!0,fullWidth:1,fullHeight:1,offsetX:0,offsetY:0,width:1,height:1}),this.view.enabled=!0,this.view.fullWidth=e,this.view.fullHeight=t,this.view.offsetX=i,this.view.offsetY=n,this.view.width=s,this.view.height=a,this.updateProjectionMatrix()}clearViewOffset(){this.view!==null&&(this.view.enabled=!1),this.updateProjectionMatrix()}updateProjectionMatrix(){const e=(this.right-this.left)/(2*this.zoom),t=(this.top-this.bottom)/(2*this.zoom),i=(this.right+this.left)/2,n=(this.top+this.bottom)/2;let s=i-e,a=i+e,o=n+t,l=n-t;if(this.view!==null&&this.view.enabled){const c=(this.right-this.left)/this.view.fullWidth/this.zoom,h=(this.top-this.bottom)/this.view.fullHeight/this.zoom;s+=c*this.view.offsetX,a=s+c*this.view.width,o-=h*this.view.offsetY,l=o-h*this.view.height}this.projectionMatrix.makeOrthographic(s,a,o,l,this.near,this.far,this.coordinateSystem),this.projectionMatrixInverse.copy(this.projectionMatrix).invert()}toJSON(e){const t=super.toJSON(e);return t.object.zoom=this.zoom,t.object.left=this.left,t.object.right=this.right,t.object.top=this.top,t.object.bottom=this.bottom,t.object.near=this.near,t.object.far=this.far,this.view!==null&&(t.object.view=Object.assign({},this.view)),t}}const Xn=4,sc=[.125,.215,.35,.446,.526,.582],mn=20,Ra=new $r,rc=new ge;let Ia=null,La=0,Pa=0,Da=!1;const fn=(1+Math.sqrt(5))/2,Bn=1/fn,ac=[new y(-fn,Bn,0),new y(fn,Bn,0),new y(-Bn,0,fn),new y(Bn,0,fn),new y(0,fn,-Bn),new y(0,fn,Bn),new y(-1,1,-1),new y(1,1,-1),new y(-1,1,1),new y(1,1,1)];class Uo{constructor(e){this._renderer=e,this._pingPongRenderTarget=null,this._lodMax=0,this._cubeSize=0,this._lodPlanes=[],this._sizeLods=[],this._sigmas=[],this._blurMaterial=null,this._cubemapMaterial=null,this._equirectMaterial=null,this._compileMaterial(this._blurMaterial)}fromScene(e,t=0,i=.1,n=100){Ia=this._renderer.getRenderTarget(),La=this._renderer.getActiveCubeFace(),Pa=this._renderer.getActiveMipmapLevel(),Da=this._renderer.xr.enabled,this._renderer.xr.enabled=!1,this._setSize(256);const s=this._allocateTargets();return s.depthBuffer=!0,this._sceneToCubeUV(e,i,n,s),t>0&&this._blur(s,0,0,t),this._applyPMREM(s),this._cleanup(s),s}fromEquirectangular(e,t=null){return this._fromTexture(e,t)}fromCubemap(e,t=null){return this._fromTexture(e,t)}compileCubemapShader(){this._cubemapMaterial===null&&(this._cubemapMaterial=cc(),this._compileMaterial(this._cubemapMaterial))}compileEquirectangularShader(){this._equirectMaterial===null&&(this._equirectMaterial=lc(),this._compileMaterial(this._equirectMaterial))}dispose(){this._dispose(),this._cubemapMaterial!==null&&this._cubemapMaterial.dispose(),this._equirectMaterial!==null&&this._equirectMaterial.dispose()}_setSize(e){this._lodMax=Math.floor(Math.log2(e)),this._cubeSize=Math.pow(2,this._lodMax)}_dispose(){this._blurMaterial!==null&&this._blurMaterial.dispose(),this._pingPongRenderTarget!==null&&this._pingPongRenderTarget.dispose();for(let e=0;e<this._lodPlanes.length;e++)this._lodPlanes[e].dispose()}_cleanup(e){this._renderer.setRenderTarget(Ia,La,Pa),this._renderer.xr.enabled=Da,e.scissorTest=!1,gr(e,0,0,e.width,e.height)}_fromTexture(e,t){e.mapping===$n||e.mapping===es?this._setSize(e.image.length===0?16:e.image[0].width||e.image[0].image.width):this._setSize(e.image.width/4),Ia=this._renderer.getRenderTarget(),La=this._renderer.getActiveCubeFace(),Pa=this._renderer.getActiveMipmapLevel(),Da=this._renderer.xr.enabled,this._renderer.xr.enabled=!1;const i=t||this._allocateTargets();return this._textureToCubeUV(e,i),this._applyPMREM(i),this._cleanup(i),i}_allocateTargets(){const e=3*Math.max(this._cubeSize,112),t=4*this._cubeSize,i={magFilter:Yt,minFilter:Yt,generateMipmaps:!1,type:ri,format:si,colorSpace:Gt,depthBuffer:!1},n=oc(e,t,i);if(this._pingPongRenderTarget===null||this._pingPongRenderTarget.width!==e||this._pingPongRenderTarget.height!==t){this._pingPongRenderTarget!==null&&this._dispose(),this._pingPongRenderTarget=oc(e,t,i);const{_lodMax:s}=this;({sizeLods:this._sizeLods,lodPlanes:this._lodPlanes,sigmas:this._sigmas}=jm(s)),this._blurMaterial=Jm(s,e,t)}return n}_compileMaterial(e){const t=new Fe(this._lodPlanes[0],e);this._renderer.compile(t,Ra)}_sceneToCubeUV(e,t,i,n){const o=new kt(90,1,t,i),l=[1,-1,1,1,1,1],c=[1,1,1,-1,-1,-1],h=this._renderer,d=h.autoClear,u=h.toneMapping;h.getClearColor(rc),h.toneMapping=en,h.autoClear=!1;const f=new Ut({name:"PMREM.Background",side:Ft,depthWrite:!1,depthTest:!1}),g=new Fe(new Mn,f);let v=!1;const m=e.background;m?m.isColor&&(f.color.copy(m),e.background=null,v=!0):(f.color.copy(rc),v=!0);for(let p=0;p<6;p++){const w=p%3;w===0?(o.up.set(0,l[p],0),o.lookAt(c[p],0,0)):w===1?(o.up.set(0,0,l[p]),o.lookAt(0,c[p],0)):(o.up.set(0,l[p],0),o.lookAt(0,0,c[p]));const M=this._cubeSize;gr(n,w*M,p>2?M:0,M,M),h.setRenderTarget(n),v&&h.render(g,o),h.render(e,o)}g.geometry.dispose(),g.material.dispose(),h.toneMapping=u,h.autoClear=d,e.background=m}_textureToCubeUV(e,t){const i=this._renderer,n=e.mapping===$n||e.mapping===es;n?(this._cubemapMaterial===null&&(this._cubemapMaterial=cc()),this._cubemapMaterial.uniforms.flipEnvMap.value=e.isRenderTargetTexture===!1?-1:1):this._equirectMaterial===null&&(this._equirectMaterial=lc());const s=n?this._cubemapMaterial:this._equirectMaterial,a=new Fe(this._lodPlanes[0],s),o=s.uniforms;o.envMap.value=e;const l=this._cubeSize;gr(t,0,0,3*l,2*l),i.setRenderTarget(t),i.render(a,Ra)}_applyPMREM(e){const t=this._renderer,i=t.autoClear;t.autoClear=!1;const n=this._lodPlanes.length;for(let s=1;s<n;s++){const a=Math.sqrt(this._sigmas[s]*this._sigmas[s]-this._sigmas[s-1]*this._sigmas[s-1]),o=ac[(n-s-1)%ac.length];this._blur(e,s-1,s,a,o)}t.autoClear=i}_blur(e,t,i,n,s){const a=this._pingPongRenderTarget;this._halfBlur(e,a,t,i,n,"latitudinal",s),this._halfBlur(a,e,i,i,n,"longitudinal",s)}_halfBlur(e,t,i,n,s,a,o){const l=this._renderer,c=this._blurMaterial;a!=="latitudinal"&&a!=="longitudinal"&&console.error("blur direction must be either latitudinal or longitudinal!");const h=3,d=new Fe(this._lodPlanes[n],c),u=c.uniforms,f=this._sizeLods[i]-1,g=isFinite(s)?Math.PI/(2*f):2*Math.PI/(2*mn-1),v=s/g,m=isFinite(s)?1+Math.floor(h*v):mn;m>mn&&console.warn(`sigmaRadians, ${s}, is too large and will clip, as it requested ${m} samples when the maximum is set to ${mn}`);const p=[];let w=0;for(let C=0;C<mn;++C){const L=C/v,_=Math.exp(-L*L/2);p.push(_),C===0?w+=_:C<m&&(w+=2*_)}for(let C=0;C<p.length;C++)p[C]=p[C]/w;u.envMap.value=e.texture,u.samples.value=m,u.weights.value=p,u.latitudinal.value=a==="latitudinal",o&&(u.poleAxis.value=o);const{_lodMax:M}=this;u.dTheta.value=g,u.mipInt.value=M-i;const x=this._sizeLods[n],R=3*x*(n>M-Xn?n-M+Xn:0),E=4*(this._cubeSize-x);gr(t,R,E,3*x,2*x),l.setRenderTarget(t),l.render(d,Ra)}}function jm(r){const e=[],t=[],i=[];let n=r;const s=r-Xn+1+sc.length;for(let a=0;a<s;a++){const o=Math.pow(2,n);t.push(o);let l=1/o;a>r-Xn?l=sc[a-r+Xn-1]:a===0&&(l=0),i.push(l);const c=1/(o-2),h=-c,d=1+c,u=[h,h,d,h,d,d,h,h,d,d,h,d],f=6,g=6,v=3,m=2,p=1,w=new Float32Array(v*g*f),M=new Float32Array(m*g*f),x=new Float32Array(p*g*f);for(let E=0;E<f;E++){const C=E%3*2/3-1,L=E>2?0:-1,_=[C,L,0,C+2/3,L,0,C+2/3,L+1,0,C,L,0,C+2/3,L+1,0,C,L+1,0];w.set(_,v*g*E),M.set(u,m*g*E);const b=[E,E,E,E,E,E];x.set(b,p*g*E)}const R=new vt;R.setAttribute("position",new Mt(w,v)),R.setAttribute("uv",new Mt(M,m)),R.setAttribute("faceIndex",new Mt(x,p)),e.push(R),n>Xn&&n--}return{lodPlanes:e,sizeLods:t,sigmas:i}}function oc(r,e,t){const i=new Zt(r,e,t);return i.texture.mapping=Jr,i.texture.name="PMREM.cubeUv",i.scissorTest=!0,i}function gr(r,e,t,i,n){r.viewport.set(e,t,i,n),r.scissor.set(e,t,i,n)}function Jm(r,e,t){const i=new Float32Array(mn),n=new y(0,1,0);return new gt({name:"SphericalGaussianBlur",defines:{n:mn,CUBEUV_TEXEL_WIDTH:1/e,CUBEUV_TEXEL_HEIGHT:1/t,CUBEUV_MAX_MIP:`${r}.0`},uniforms:{envMap:{value:null},samples:{value:1},weights:{value:i},latitudinal:{value:!1},dTheta:{value:0},mipInt:{value:0},poleAxis:{value:n}},vertexShader:ll(),fragmentShader:`

			precision mediump float;
			precision mediump int;

			varying vec3 vOutputDirection;

			uniform sampler2D envMap;
			uniform int samples;
			uniform float weights[ n ];
			uniform bool latitudinal;
			uniform float dTheta;
			uniform float mipInt;
			uniform vec3 poleAxis;

			#define ENVMAP_TYPE_CUBE_UV
			#include <cube_uv_reflection_fragment>

			vec3 getSample( float theta, vec3 axis ) {

				float cosTheta = cos( theta );
				// Rodrigues' axis-angle rotation
				vec3 sampleDirection = vOutputDirection * cosTheta
					+ cross( axis, vOutputDirection ) * sin( theta )
					+ axis * dot( axis, vOutputDirection ) * ( 1.0 - cosTheta );

				return bilinearCubeUV( envMap, sampleDirection, mipInt );

			}

			void main() {

				vec3 axis = latitudinal ? poleAxis : cross( poleAxis, vOutputDirection );

				if ( all( equal( axis, vec3( 0.0 ) ) ) ) {

					axis = vec3( vOutputDirection.z, 0.0, - vOutputDirection.x );

				}

				axis = normalize( axis );

				gl_FragColor = vec4( 0.0, 0.0, 0.0, 1.0 );
				gl_FragColor.rgb += weights[ 0 ] * getSample( 0.0, axis );

				for ( int i = 1; i < n; i++ ) {

					if ( i >= samples ) {

						break;

					}

					float theta = dTheta * float( i );
					gl_FragColor.rgb += weights[ i ] * getSample( -1.0 * theta, axis );
					gl_FragColor.rgb += weights[ i ] * getSample( theta, axis );

				}

			}
		`,blending:Bi,depthTest:!1,depthWrite:!1})}function lc(){return new gt({name:"EquirectangularToCubeUV",uniforms:{envMap:{value:null}},vertexShader:ll(),fragmentShader:`

			precision mediump float;
			precision mediump int;

			varying vec3 vOutputDirection;

			uniform sampler2D envMap;

			#include <common>

			void main() {

				vec3 outputDirection = normalize( vOutputDirection );
				vec2 uv = equirectUv( outputDirection );

				gl_FragColor = vec4( texture2D ( envMap, uv ).rgb, 1.0 );

			}
		`,blending:Bi,depthTest:!1,depthWrite:!1})}function cc(){return new gt({name:"CubemapToCubeUV",uniforms:{envMap:{value:null},flipEnvMap:{value:-1}},vertexShader:ll(),fragmentShader:`

			precision mediump float;
			precision mediump int;

			uniform float flipEnvMap;

			varying vec3 vOutputDirection;

			uniform samplerCube envMap;

			void main() {

				gl_FragColor = textureCube( envMap, vec3( flipEnvMap * vOutputDirection.x, vOutputDirection.yz ) );

			}
		`,blending:Bi,depthTest:!1,depthWrite:!1})}function ll(){return`

		precision mediump float;
		precision mediump int;

		attribute float faceIndex;

		varying vec3 vOutputDirection;

		// RH coordinate system; PMREM face-indexing convention
		vec3 getDirection( vec2 uv, float face ) {

			uv = 2.0 * uv - 1.0;

			vec3 direction = vec3( uv, 1.0 );

			if ( face == 0.0 ) {

				direction = direction.zyx; // ( 1, v, u ) pos x

			} else if ( face == 1.0 ) {

				direction = direction.xzy;
				direction.xz *= -1.0; // ( -u, 1, -v ) pos y

			} else if ( face == 2.0 ) {

				direction.x *= -1.0; // ( -u, v, 1 ) pos z

			} else if ( face == 3.0 ) {

				direction = direction.zyx;
				direction.xz *= -1.0; // ( -1, v, -u ) neg x

			} else if ( face == 4.0 ) {

				direction = direction.xzy;
				direction.xy *= -1.0; // ( -u, -1, v ) neg y

			} else if ( face == 5.0 ) {

				direction.z *= -1.0; // ( u, v, -1 ) neg z

			}

			return direction;

		}

		void main() {

			vOutputDirection = getDirection( uv, faceIndex );
			gl_Position = vec4( position, 1.0 );

		}
	`}function Qm(r){let e=new WeakMap,t=null;function i(o){if(o&&o.isTexture){const l=o.mapping,c=l===so||l===ro,h=l===$n||l===es;if(c||h){let d=e.get(o);const u=d!==void 0?d.texture.pmremVersion:0;if(o.isRenderTargetTexture&&o.pmremVersion!==u)return t===null&&(t=new Uo(r)),d=c?t.fromEquirectangular(o,d):t.fromCubemap(o,d),d.texture.pmremVersion=o.pmremVersion,e.set(o,d),d.texture;if(d!==void 0)return d.texture;{const f=o.image;return c&&f&&f.height>0||h&&f&&n(f)?(t===null&&(t=new Uo(r)),d=c?t.fromEquirectangular(o):t.fromCubemap(o),d.texture.pmremVersion=o.pmremVersion,e.set(o,d),o.addEventListener("dispose",s),d.texture):null}}}return o}function n(o){let l=0;const c=6;for(let h=0;h<c;h++)o[h]!==void 0&&l++;return l===c}function s(o){const l=o.target;l.removeEventListener("dispose",s);const c=e.get(l);c!==void 0&&(e.delete(l),c.dispose())}function a(){e=new WeakMap,t!==null&&(t.dispose(),t=null)}return{get:i,dispose:a}}function $m(r){const e={};function t(i){if(e[i]!==void 0)return e[i];let n;switch(i){case"WEBGL_depth_texture":n=r.getExtension("WEBGL_depth_texture")||r.getExtension("MOZ_WEBGL_depth_texture")||r.getExtension("WEBKIT_WEBGL_depth_texture");break;case"EXT_texture_filter_anisotropic":n=r.getExtension("EXT_texture_filter_anisotropic")||r.getExtension("MOZ_EXT_texture_filter_anisotropic")||r.getExtension("WEBKIT_EXT_texture_filter_anisotropic");break;case"WEBGL_compressed_texture_s3tc":n=r.getExtension("WEBGL_compressed_texture_s3tc")||r.getExtension("MOZ_WEBGL_compressed_texture_s3tc")||r.getExtension("WEBKIT_WEBGL_compressed_texture_s3tc");break;case"WEBGL_compressed_texture_pvrtc":n=r.getExtension("WEBGL_compressed_texture_pvrtc")||r.getExtension("WEBKIT_WEBGL_compressed_texture_pvrtc");break;default:n=r.getExtension(i)}return e[i]=n,n}return{has:function(i){return t(i)!==null},init:function(){t("EXT_color_buffer_float"),t("WEBGL_clip_cull_distance"),t("OES_texture_float_linear"),t("EXT_color_buffer_half_float"),t("WEBGL_multisampled_render_to_texture"),t("WEBGL_render_shared_exponent")},get:function(i){const n=t(i);return n===null&&Is("THREE.WebGLRenderer: "+i+" extension not supported."),n}}}function eg(r,e,t,i){const n={},s=new WeakMap;function a(d){const u=d.target;u.index!==null&&e.remove(u.index);for(const g in u.attributes)e.remove(u.attributes[g]);for(const g in u.morphAttributes){const v=u.morphAttributes[g];for(let m=0,p=v.length;m<p;m++)e.remove(v[m])}u.removeEventListener("dispose",a),delete n[u.id];const f=s.get(u);f&&(e.remove(f),s.delete(u)),i.releaseStatesOfGeometry(u),u.isInstancedBufferGeometry===!0&&delete u._maxInstanceCount,t.memory.geometries--}function o(d,u){return n[u.id]===!0||(u.addEventListener("dispose",a),n[u.id]=!0,t.memory.geometries++),u}function l(d){const u=d.attributes;for(const g in u)e.update(u[g],r.ARRAY_BUFFER);const f=d.morphAttributes;for(const g in f){const v=f[g];for(let m=0,p=v.length;m<p;m++)e.update(v[m],r.ARRAY_BUFFER)}}function c(d){const u=[],f=d.index,g=d.attributes.position;let v=0;if(f!==null){const w=f.array;v=f.version;for(let M=0,x=w.length;M<x;M+=3){const R=w[M+0],E=w[M+1],C=w[M+2];u.push(R,E,E,C,C,R)}}else if(g!==void 0){const w=g.array;v=g.version;for(let M=0,x=w.length/3-1;M<x;M+=3){const R=M+0,E=M+1,C=M+2;u.push(R,E,E,C,C,R)}}else return;const m=new(Gh(u)?Yh:Xh)(u,1);m.version=v;const p=s.get(d);p&&e.remove(p),s.set(d,m)}function h(d){const u=s.get(d);if(u){const f=d.index;f!==null&&u.version<f.version&&c(d)}else c(d);return s.get(d)}return{get:o,update:l,getWireframeAttribute:h}}function tg(r,e,t){let i;function n(u){i=u}let s,a;function o(u){s=u.type,a=u.bytesPerElement}function l(u,f){r.drawElements(i,f,s,u*a),t.update(f,i,1)}function c(u,f,g){g!==0&&(r.drawElementsInstanced(i,f,s,u*a,g),t.update(f,i,g))}function h(u,f,g){if(g===0)return;e.get("WEBGL_multi_draw").multiDrawElementsWEBGL(i,f,0,s,u,0,g);let m=0;for(let p=0;p<g;p++)m+=f[p];t.update(m,i,1)}function d(u,f,g,v){if(g===0)return;const m=e.get("WEBGL_multi_draw");if(m===null)for(let p=0;p<u.length;p++)c(u[p]/a,f[p],v[p]);else{m.multiDrawElementsInstancedWEBGL(i,f,0,s,u,0,v,0,g);let p=0;for(let w=0;w<g;w++)p+=f[w]*v[w];t.update(p,i,1)}}this.setMode=n,this.setIndex=o,this.render=l,this.renderInstances=c,this.renderMultiDraw=h,this.renderMultiDrawInstances=d}function ig(r){const e={geometries:0,textures:0},t={frame:0,calls:0,triangles:0,points:0,lines:0};function i(s,a,o){switch(t.calls++,a){case r.TRIANGLES:t.triangles+=o*(s/3);break;case r.LINES:t.lines+=o*(s/2);break;case r.LINE_STRIP:t.lines+=o*(s-1);break;case r.LINE_LOOP:t.lines+=o*s;break;case r.POINTS:t.points+=o*s;break;default:console.error("THREE.WebGLInfo: Unknown draw mode:",a);break}}function n(){t.calls=0,t.triangles=0,t.points=0,t.lines=0}return{memory:e,render:t,programs:null,autoReset:!0,reset:n,update:i}}function ng(r,e,t){const i=new WeakMap,n=new tt;function s(a,o,l){const c=a.morphTargetInfluences,h=o.morphAttributes.position||o.morphAttributes.normal||o.morphAttributes.color,d=h!==void 0?h.length:0;let u=i.get(o);if(u===void 0||u.count!==d){let b=function(){L.dispose(),i.delete(o),o.removeEventListener("dispose",b)};var f=b;u!==void 0&&u.texture.dispose();const g=o.morphAttributes.position!==void 0,v=o.morphAttributes.normal!==void 0,m=o.morphAttributes.color!==void 0,p=o.morphAttributes.position||[],w=o.morphAttributes.normal||[],M=o.morphAttributes.color||[];let x=0;g===!0&&(x=1),v===!0&&(x=2),m===!0&&(x=3);let R=o.attributes.position.count*x,E=1;R>e.maxTextureSize&&(E=Math.ceil(R/e.maxTextureSize),R=e.maxTextureSize);const C=new Float32Array(R*E*4*d),L=new Wh(C,R,E,d);L.type=pi,L.needsUpdate=!0;const _=x*4;for(let P=0;P<d;P++){const D=p[P],k=w[P],Y=M[P],j=R*E*4*P;for(let X=0;X<D.count;X++){const ie=X*_;g===!0&&(n.fromBufferAttribute(D,X),C[j+ie+0]=n.x,C[j+ie+1]=n.y,C[j+ie+2]=n.z,C[j+ie+3]=0),v===!0&&(n.fromBufferAttribute(k,X),C[j+ie+4]=n.x,C[j+ie+5]=n.y,C[j+ie+6]=n.z,C[j+ie+7]=0),m===!0&&(n.fromBufferAttribute(Y,X),C[j+ie+8]=n.x,C[j+ie+9]=n.y,C[j+ie+10]=n.z,C[j+ie+11]=Y.itemSize===4?n.w:1)}}u={count:d,texture:L,size:new Q(R,E)},i.set(o,u),o.addEventListener("dispose",b)}if(a.isInstancedMesh===!0&&a.morphTexture!==null)l.getUniforms().setValue(r,"morphTexture",a.morphTexture,t);else{let g=0;for(let m=0;m<c.length;m++)g+=c[m];const v=o.morphTargetsRelative?1:1-g;l.getUniforms().setValue(r,"morphTargetBaseInfluence",v),l.getUniforms().setValue(r,"morphTargetInfluences",c)}l.getUniforms().setValue(r,"morphTargetsTexture",u.texture,t),l.getUniforms().setValue(r,"morphTargetsTextureSize",u.size)}return{update:s}}function sg(r,e,t,i){let n=new WeakMap;function s(l){const c=i.render.frame,h=l.geometry,d=e.get(l,h);if(n.get(d)!==c&&(e.update(d),n.set(d,c)),l.isInstancedMesh&&(l.hasEventListener("dispose",o)===!1&&l.addEventListener("dispose",o),n.get(l)!==c&&(t.update(l.instanceMatrix,r.ARRAY_BUFFER),l.instanceColor!==null&&t.update(l.instanceColor,r.ARRAY_BUFFER),n.set(l,c))),l.isSkinnedMesh){const u=l.skeleton;n.get(u)!==c&&(u.update(),n.set(u,c))}return d}function a(){n=new WeakMap}function o(l){const c=l.target;c.removeEventListener("dispose",o),t.remove(c.instanceMatrix),c.instanceColor!==null&&t.remove(c.instanceColor)}return{update:s,dispose:a}}class Jh extends wt{constructor(e,t,i,n,s,a,o,l,c,h=Kn){if(h!==Kn&&h!==is)throw new Error("DepthTexture format must be either THREE.DepthFormat or THREE.DepthStencilFormat");i===void 0&&h===Kn&&(i=xn),i===void 0&&h===is&&(i=ts),super(null,n,s,a,o,l,h,i,c),this.isDepthTexture=!0,this.image={width:e,height:t},this.magFilter=o!==void 0?o:Rt,this.minFilter=l!==void 0?l:Rt,this.flipY=!1,this.generateMipmaps=!1,this.compareFunction=null}copy(e){return super.copy(e),this.compareFunction=e.compareFunction,this}toJSON(e){const t=super.toJSON(e);return this.compareFunction!==null&&(t.compareFunction=this.compareFunction),t}}const Qh=new wt,hc=new Jh(1,1),$h=new Wh,eu=new Vd,tu=new Kh,uc=[],dc=[],fc=new Float32Array(16),pc=new Float32Array(9),mc=new Float32Array(4);function us(r,e,t){const i=r[0];if(i<=0||i>0)return r;const n=e*t;let s=uc[n];if(s===void 0&&(s=new Float32Array(n),uc[n]=s),e!==0){i.toArray(s,0);for(let a=1,o=0;a!==e;++a)o+=t,r[a].toArray(s,o)}return s}function At(r,e){if(r.length!==e.length)return!1;for(let t=0,i=r.length;t<i;t++)if(r[t]!==e[t])return!1;return!0}function Et(r,e){for(let t=0,i=e.length;t<i;t++)r[t]=e[t]}function ea(r,e){let t=dc[e];t===void 0&&(t=new Int32Array(e),dc[e]=t);for(let i=0;i!==e;++i)t[i]=r.allocateTextureUnit();return t}function rg(r,e){const t=this.cache;t[0]!==e&&(r.uniform1f(this.addr,e),t[0]=e)}function ag(r,e){const t=this.cache;if(e.x!==void 0)(t[0]!==e.x||t[1]!==e.y)&&(r.uniform2f(this.addr,e.x,e.y),t[0]=e.x,t[1]=e.y);else{if(At(t,e))return;r.uniform2fv(this.addr,e),Et(t,e)}}function og(r,e){const t=this.cache;if(e.x!==void 0)(t[0]!==e.x||t[1]!==e.y||t[2]!==e.z)&&(r.uniform3f(this.addr,e.x,e.y,e.z),t[0]=e.x,t[1]=e.y,t[2]=e.z);else if(e.r!==void 0)(t[0]!==e.r||t[1]!==e.g||t[2]!==e.b)&&(r.uniform3f(this.addr,e.r,e.g,e.b),t[0]=e.r,t[1]=e.g,t[2]=e.b);else{if(At(t,e))return;r.uniform3fv(this.addr,e),Et(t,e)}}function lg(r,e){const t=this.cache;if(e.x!==void 0)(t[0]!==e.x||t[1]!==e.y||t[2]!==e.z||t[3]!==e.w)&&(r.uniform4f(this.addr,e.x,e.y,e.z,e.w),t[0]=e.x,t[1]=e.y,t[2]=e.z,t[3]=e.w);else{if(At(t,e))return;r.uniform4fv(this.addr,e),Et(t,e)}}function cg(r,e){const t=this.cache,i=e.elements;if(i===void 0){if(At(t,e))return;r.uniformMatrix2fv(this.addr,!1,e),Et(t,e)}else{if(At(t,i))return;mc.set(i),r.uniformMatrix2fv(this.addr,!1,mc),Et(t,i)}}function hg(r,e){const t=this.cache,i=e.elements;if(i===void 0){if(At(t,e))return;r.uniformMatrix3fv(this.addr,!1,e),Et(t,e)}else{if(At(t,i))return;pc.set(i),r.uniformMatrix3fv(this.addr,!1,pc),Et(t,i)}}function ug(r,e){const t=this.cache,i=e.elements;if(i===void 0){if(At(t,e))return;r.uniformMatrix4fv(this.addr,!1,e),Et(t,e)}else{if(At(t,i))return;fc.set(i),r.uniformMatrix4fv(this.addr,!1,fc),Et(t,i)}}function dg(r,e){const t=this.cache;t[0]!==e&&(r.uniform1i(this.addr,e),t[0]=e)}function fg(r,e){const t=this.cache;if(e.x!==void 0)(t[0]!==e.x||t[1]!==e.y)&&(r.uniform2i(this.addr,e.x,e.y),t[0]=e.x,t[1]=e.y);else{if(At(t,e))return;r.uniform2iv(this.addr,e),Et(t,e)}}function pg(r,e){const t=this.cache;if(e.x!==void 0)(t[0]!==e.x||t[1]!==e.y||t[2]!==e.z)&&(r.uniform3i(this.addr,e.x,e.y,e.z),t[0]=e.x,t[1]=e.y,t[2]=e.z);else{if(At(t,e))return;r.uniform3iv(this.addr,e),Et(t,e)}}function mg(r,e){const t=this.cache;if(e.x!==void 0)(t[0]!==e.x||t[1]!==e.y||t[2]!==e.z||t[3]!==e.w)&&(r.uniform4i(this.addr,e.x,e.y,e.z,e.w),t[0]=e.x,t[1]=e.y,t[2]=e.z,t[3]=e.w);else{if(At(t,e))return;r.uniform4iv(this.addr,e),Et(t,e)}}function gg(r,e){const t=this.cache;t[0]!==e&&(r.uniform1ui(this.addr,e),t[0]=e)}function vg(r,e){const t=this.cache;if(e.x!==void 0)(t[0]!==e.x||t[1]!==e.y)&&(r.uniform2ui(this.addr,e.x,e.y),t[0]=e.x,t[1]=e.y);else{if(At(t,e))return;r.uniform2uiv(this.addr,e),Et(t,e)}}function xg(r,e){const t=this.cache;if(e.x!==void 0)(t[0]!==e.x||t[1]!==e.y||t[2]!==e.z)&&(r.uniform3ui(this.addr,e.x,e.y,e.z),t[0]=e.x,t[1]=e.y,t[2]=e.z);else{if(At(t,e))return;r.uniform3uiv(this.addr,e),Et(t,e)}}function _g(r,e){const t=this.cache;if(e.x!==void 0)(t[0]!==e.x||t[1]!==e.y||t[2]!==e.z||t[3]!==e.w)&&(r.uniform4ui(this.addr,e.x,e.y,e.z,e.w),t[0]=e.x,t[1]=e.y,t[2]=e.z,t[3]=e.w);else{if(At(t,e))return;r.uniform4uiv(this.addr,e),Et(t,e)}}function yg(r,e,t){const i=this.cache,n=t.allocateTextureUnit();i[0]!==n&&(r.uniform1i(this.addr,n),i[0]=n);let s;this.type===r.SAMPLER_2D_SHADOW?(hc.compareFunction=kh,s=hc):s=Qh,t.setTexture2D(e||s,n)}function Mg(r,e,t){const i=this.cache,n=t.allocateTextureUnit();i[0]!==n&&(r.uniform1i(this.addr,n),i[0]=n),t.setTexture3D(e||eu,n)}function wg(r,e,t){const i=this.cache,n=t.allocateTextureUnit();i[0]!==n&&(r.uniform1i(this.addr,n),i[0]=n),t.setTextureCube(e||tu,n)}function Sg(r,e,t){const i=this.cache,n=t.allocateTextureUnit();i[0]!==n&&(r.uniform1i(this.addr,n),i[0]=n),t.setTexture2DArray(e||$h,n)}function bg(r){switch(r){case 5126:return rg;case 35664:return ag;case 35665:return og;case 35666:return lg;case 35674:return cg;case 35675:return hg;case 35676:return ug;case 5124:case 35670:return dg;case 35667:case 35671:return fg;case 35668:case 35672:return pg;case 35669:case 35673:return mg;case 5125:return gg;case 36294:return vg;case 36295:return xg;case 36296:return _g;case 35678:case 36198:case 36298:case 36306:case 35682:return yg;case 35679:case 36299:case 36307:return Mg;case 35680:case 36300:case 36308:case 36293:return wg;case 36289:case 36303:case 36311:case 36292:return Sg}}function Tg(r,e){r.uniform1fv(this.addr,e)}function Ag(r,e){const t=us(e,this.size,2);r.uniform2fv(this.addr,t)}function Eg(r,e){const t=us(e,this.size,3);r.uniform3fv(this.addr,t)}function Cg(r,e){const t=us(e,this.size,4);r.uniform4fv(this.addr,t)}function Rg(r,e){const t=us(e,this.size,4);r.uniformMatrix2fv(this.addr,!1,t)}function Ig(r,e){const t=us(e,this.size,9);r.uniformMatrix3fv(this.addr,!1,t)}function Lg(r,e){const t=us(e,this.size,16);r.uniformMatrix4fv(this.addr,!1,t)}function Pg(r,e){r.uniform1iv(this.addr,e)}function Dg(r,e){r.uniform2iv(this.addr,e)}function Ng(r,e){r.uniform3iv(this.addr,e)}function Ug(r,e){r.uniform4iv(this.addr,e)}function Fg(r,e){r.uniform1uiv(this.addr,e)}function Bg(r,e){r.uniform2uiv(this.addr,e)}function Og(r,e){r.uniform3uiv(this.addr,e)}function kg(r,e){r.uniform4uiv(this.addr,e)}function zg(r,e,t){const i=this.cache,n=e.length,s=ea(t,n);At(i,s)||(r.uniform1iv(this.addr,s),Et(i,s));for(let a=0;a!==n;++a)t.setTexture2D(e[a]||Qh,s[a])}function Gg(r,e,t){const i=this.cache,n=e.length,s=ea(t,n);At(i,s)||(r.uniform1iv(this.addr,s),Et(i,s));for(let a=0;a!==n;++a)t.setTexture3D(e[a]||eu,s[a])}function Hg(r,e,t){const i=this.cache,n=e.length,s=ea(t,n);At(i,s)||(r.uniform1iv(this.addr,s),Et(i,s));for(let a=0;a!==n;++a)t.setTextureCube(e[a]||tu,s[a])}function Wg(r,e,t){const i=this.cache,n=e.length,s=ea(t,n);At(i,s)||(r.uniform1iv(this.addr,s),Et(i,s));for(let a=0;a!==n;++a)t.setTexture2DArray(e[a]||$h,s[a])}function Vg(r){switch(r){case 5126:return Tg;case 35664:return Ag;case 35665:return Eg;case 35666:return Cg;case 35674:return Rg;case 35675:return Ig;case 35676:return Lg;case 5124:case 35670:return Pg;case 35667:case 35671:return Dg;case 35668:case 35672:return Ng;case 35669:case 35673:return Ug;case 5125:return Fg;case 36294:return Bg;case 36295:return Og;case 36296:return kg;case 35678:case 36198:case 36298:case 36306:case 35682:return zg;case 35679:case 36299:case 36307:return Gg;case 35680:case 36300:case 36308:case 36293:return Hg;case 36289:case 36303:case 36311:case 36292:return Wg}}class Xg{constructor(e,t,i){this.id=e,this.addr=i,this.cache=[],this.type=t.type,this.setValue=bg(t.type)}}class Yg{constructor(e,t,i){this.id=e,this.addr=i,this.cache=[],this.type=t.type,this.size=t.size,this.setValue=Vg(t.type)}}class Zg{constructor(e){this.id=e,this.seq=[],this.map={}}setValue(e,t,i){const n=this.seq;for(let s=0,a=n.length;s!==a;++s){const o=n[s];o.setValue(e,t[o.id],i)}}}const Na=/(\w+)(\])?(\[|\.)?/g;function gc(r,e){r.seq.push(e),r.map[e.id]=e}function qg(r,e,t){const i=r.name,n=i.length;for(Na.lastIndex=0;;){const s=Na.exec(i),a=Na.lastIndex;let o=s[1];const l=s[2]==="]",c=s[3];if(l&&(o=o|0),c===void 0||c==="["&&a+2===n){gc(t,c===void 0?new Xg(o,r,e):new Yg(o,r,e));break}else{let d=t.map[o];d===void 0&&(d=new Zg(o),gc(t,d)),t=d}}}class Hr{constructor(e,t){this.seq=[],this.map={};const i=e.getProgramParameter(t,e.ACTIVE_UNIFORMS);for(let n=0;n<i;++n){const s=e.getActiveUniform(t,n),a=e.getUniformLocation(t,s.name);qg(s,a,this)}}setValue(e,t,i,n){const s=this.map[t];s!==void 0&&s.setValue(e,i,n)}setOptional(e,t,i){const n=t[i];n!==void 0&&this.setValue(e,i,n)}static upload(e,t,i,n){for(let s=0,a=t.length;s!==a;++s){const o=t[s],l=i[o.id];l.needsUpdate!==!1&&o.setValue(e,l.value,n)}}static seqWithValue(e,t){const i=[];for(let n=0,s=e.length;n!==s;++n){const a=e[n];a.id in t&&i.push(a)}return i}}function vc(r,e,t){const i=r.createShader(e);return r.shaderSource(i,t),r.compileShader(i),i}const Kg=37297;let jg=0;function Jg(r,e){const t=r.split(`
`),i=[],n=Math.max(e-6,0),s=Math.min(e+6,t.length);for(let a=n;a<s;a++){const o=a+1;i.push(`${o===e?">":" "} ${o}: ${t[a]}`)}return i.join(`
`)}const xc=new We;function Qg(r){je._getMatrix(xc,je.workingColorSpace,r);const e=`mat3( ${xc.elements.map(t=>t.toFixed(4))} )`;switch(je.getTransfer(r)){case Qr:return[e,"LinearTransferOETF"];case at:return[e,"sRGBTransferOETF"];default:return console.warn("THREE.WebGLProgram: Unsupported color space: ",r),[e,"LinearTransferOETF"]}}function _c(r,e,t){const i=r.getShaderParameter(e,r.COMPILE_STATUS),n=r.getShaderInfoLog(e).trim();if(i&&n==="")return"";const s=/ERROR: 0:(\d+)/.exec(n);if(s){const a=parseInt(s[1]);return t.toUpperCase()+`

`+n+`

`+Jg(r.getShaderSource(e),a)}else return n}function $g(r,e){const t=Qg(e);return[`vec4 ${r}( vec4 value ) {`,`	return ${t[1]}( vec4( value.rgb * ${t[0]}, value.a ) );`,"}"].join(`
`)}function e0(r,e){let t;switch(e){case yh:t="Linear";break;case Mh:t="Reinhard";break;case wh:t="Cineon";break;case jo:t="ACESFilmic";break;case Sh:t="AgX";break;case bh:t="Neutral";break;case sd:t="Custom";break;default:console.warn("THREE.WebGLProgram: Unsupported toneMapping:",e),t="Linear"}return"vec3 "+r+"( vec3 color ) { return "+t+"ToneMapping( color ); }"}const vr=new y;function t0(){je.getLuminanceCoefficients(vr);const r=vr.x.toFixed(4),e=vr.y.toFixed(4),t=vr.z.toFixed(4);return["float luminance( const in vec3 rgb ) {",`	const vec3 weights = vec3( ${r}, ${e}, ${t} );`,"	return dot( weights, rgb );","}"].join(`
`)}function i0(r){return[r.extensionClipCullDistance?"#extension GL_ANGLE_clip_cull_distance : require":"",r.extensionMultiDraw?"#extension GL_ANGLE_multi_draw : require":""].filter(Ls).join(`
`)}function n0(r){const e=[];for(const t in r){const i=r[t];i!==!1&&e.push("#define "+t+" "+i)}return e.join(`
`)}function s0(r,e){const t={},i=r.getProgramParameter(e,r.ACTIVE_ATTRIBUTES);for(let n=0;n<i;n++){const s=r.getActiveAttrib(e,n),a=s.name;let o=1;s.type===r.FLOAT_MAT2&&(o=2),s.type===r.FLOAT_MAT3&&(o=3),s.type===r.FLOAT_MAT4&&(o=4),t[a]={type:s.type,location:r.getAttribLocation(e,a),locationSize:o}}return t}function Ls(r){return r!==""}function yc(r,e){const t=e.numSpotLightShadows+e.numSpotLightMaps-e.numSpotLightShadowsWithMaps;return r.replace(/NUM_DIR_LIGHTS/g,e.numDirLights).replace(/NUM_SPOT_LIGHTS/g,e.numSpotLights).replace(/NUM_SPOT_LIGHT_MAPS/g,e.numSpotLightMaps).replace(/NUM_SPOT_LIGHT_COORDS/g,t).replace(/NUM_RECT_AREA_LIGHTS/g,e.numRectAreaLights).replace(/NUM_POINT_LIGHTS/g,e.numPointLights).replace(/NUM_HEMI_LIGHTS/g,e.numHemiLights).replace(/NUM_DIR_LIGHT_SHADOWS/g,e.numDirLightShadows).replace(/NUM_SPOT_LIGHT_SHADOWS_WITH_MAPS/g,e.numSpotLightShadowsWithMaps).replace(/NUM_SPOT_LIGHT_SHADOWS/g,e.numSpotLightShadows).replace(/NUM_POINT_LIGHT_SHADOWS/g,e.numPointLightShadows)}function Mc(r,e){return r.replace(/NUM_CLIPPING_PLANES/g,e.numClippingPlanes).replace(/UNION_CLIPPING_PLANES/g,e.numClippingPlanes-e.numClipIntersection)}const r0=/^[ \t]*#include +<([\w\d./]+)>/gm;function Fo(r){return r.replace(r0,o0)}const a0=new Map;function o0(r,e){let t=Ze[e];if(t===void 0){const i=a0.get(e);if(i!==void 0)t=Ze[i],console.warn('THREE.WebGLRenderer: Shader chunk "%s" has been deprecated. Use "%s" instead.',e,i);else throw new Error("Can not resolve #include <"+e+">")}return Fo(t)}const l0=/#pragma unroll_loop_start\s+for\s*\(\s*int\s+i\s*=\s*(\d+)\s*;\s*i\s*<\s*(\d+)\s*;\s*i\s*\+\+\s*\)\s*{([\s\S]+?)}\s+#pragma unroll_loop_end/g;function wc(r){return r.replace(l0,c0)}function c0(r,e,t,i){let n="";for(let s=parseInt(e);s<parseInt(t);s++)n+=i.replace(/\[\s*i\s*\]/g,"[ "+s+" ]").replace(/UNROLLED_LOOP_INDEX/g,s);return n}function Sc(r){let e=`precision ${r.precision} float;
	precision ${r.precision} int;
	precision ${r.precision} sampler2D;
	precision ${r.precision} samplerCube;
	precision ${r.precision} sampler3D;
	precision ${r.precision} sampler2DArray;
	precision ${r.precision} sampler2DShadow;
	precision ${r.precision} samplerCubeShadow;
	precision ${r.precision} sampler2DArrayShadow;
	precision ${r.precision} isampler2D;
	precision ${r.precision} isampler3D;
	precision ${r.precision} isamplerCube;
	precision ${r.precision} isampler2DArray;
	precision ${r.precision} usampler2D;
	precision ${r.precision} usampler3D;
	precision ${r.precision} usamplerCube;
	precision ${r.precision} usampler2DArray;
	`;return r.precision==="highp"?e+=`
#define HIGH_PRECISION`:r.precision==="mediump"?e+=`
#define MEDIUM_PRECISION`:r.precision==="lowp"&&(e+=`
#define LOW_PRECISION`),e}function h0(r){let e="SHADOWMAP_TYPE_BASIC";return r.shadowMapType===vh?e="SHADOWMAP_TYPE_PCF":r.shadowMapType===xh?e="SHADOWMAP_TYPE_PCF_SOFT":r.shadowMapType===Di&&(e="SHADOWMAP_TYPE_VSM"),e}function u0(r){let e="ENVMAP_TYPE_CUBE";if(r.envMap)switch(r.envMapMode){case $n:case es:e="ENVMAP_TYPE_CUBE";break;case Jr:e="ENVMAP_TYPE_CUBE_UV";break}return e}function d0(r){let e="ENVMAP_MODE_REFLECTION";if(r.envMap)switch(r.envMapMode){case es:e="ENVMAP_MODE_REFRACTION";break}return e}function f0(r){let e="ENVMAP_BLENDING_NONE";if(r.envMap)switch(r.combine){case _h:e="ENVMAP_BLENDING_MULTIPLY";break;case id:e="ENVMAP_BLENDING_MIX";break;case nd:e="ENVMAP_BLENDING_ADD";break}return e}function p0(r){const e=r.envMapCubeUVHeight;if(e===null)return null;const t=Math.log2(e)-2,i=1/e;return{texelWidth:1/(3*Math.max(Math.pow(2,t),112)),texelHeight:i,maxMip:t}}function m0(r,e,t,i){const n=r.getContext(),s=t.defines;let a=t.vertexShader,o=t.fragmentShader;const l=h0(t),c=u0(t),h=d0(t),d=f0(t),u=p0(t),f=i0(t),g=n0(s),v=n.createProgram();let m,p,w=t.glslVersion?"#version "+t.glslVersion+`
`:"";t.isRawShaderMaterial?(m=["#define SHADER_TYPE "+t.shaderType,"#define SHADER_NAME "+t.shaderName,g].filter(Ls).join(`
`),m.length>0&&(m+=`
`),p=["#define SHADER_TYPE "+t.shaderType,"#define SHADER_NAME "+t.shaderName,g].filter(Ls).join(`
`),p.length>0&&(p+=`
`)):(m=[Sc(t),"#define SHADER_TYPE "+t.shaderType,"#define SHADER_NAME "+t.shaderName,g,t.extensionClipCullDistance?"#define USE_CLIP_DISTANCE":"",t.batching?"#define USE_BATCHING":"",t.batchingColor?"#define USE_BATCHING_COLOR":"",t.instancing?"#define USE_INSTANCING":"",t.instancingColor?"#define USE_INSTANCING_COLOR":"",t.instancingMorph?"#define USE_INSTANCING_MORPH":"",t.useFog&&t.fog?"#define USE_FOG":"",t.useFog&&t.fogExp2?"#define FOG_EXP2":"",t.map?"#define USE_MAP":"",t.envMap?"#define USE_ENVMAP":"",t.envMap?"#define "+h:"",t.lightMap?"#define USE_LIGHTMAP":"",t.aoMap?"#define USE_AOMAP":"",t.bumpMap?"#define USE_BUMPMAP":"",t.normalMap?"#define USE_NORMALMAP":"",t.normalMapObjectSpace?"#define USE_NORMALMAP_OBJECTSPACE":"",t.normalMapTangentSpace?"#define USE_NORMALMAP_TANGENTSPACE":"",t.displacementMap?"#define USE_DISPLACEMENTMAP":"",t.emissiveMap?"#define USE_EMISSIVEMAP":"",t.anisotropy?"#define USE_ANISOTROPY":"",t.anisotropyMap?"#define USE_ANISOTROPYMAP":"",t.clearcoatMap?"#define USE_CLEARCOATMAP":"",t.clearcoatRoughnessMap?"#define USE_CLEARCOAT_ROUGHNESSMAP":"",t.clearcoatNormalMap?"#define USE_CLEARCOAT_NORMALMAP":"",t.iridescenceMap?"#define USE_IRIDESCENCEMAP":"",t.iridescenceThicknessMap?"#define USE_IRIDESCENCE_THICKNESSMAP":"",t.specularMap?"#define USE_SPECULARMAP":"",t.specularColorMap?"#define USE_SPECULAR_COLORMAP":"",t.specularIntensityMap?"#define USE_SPECULAR_INTENSITYMAP":"",t.roughnessMap?"#define USE_ROUGHNESSMAP":"",t.metalnessMap?"#define USE_METALNESSMAP":"",t.alphaMap?"#define USE_ALPHAMAP":"",t.alphaHash?"#define USE_ALPHAHASH":"",t.transmission?"#define USE_TRANSMISSION":"",t.transmissionMap?"#define USE_TRANSMISSIONMAP":"",t.thicknessMap?"#define USE_THICKNESSMAP":"",t.sheenColorMap?"#define USE_SHEEN_COLORMAP":"",t.sheenRoughnessMap?"#define USE_SHEEN_ROUGHNESSMAP":"",t.mapUv?"#define MAP_UV "+t.mapUv:"",t.alphaMapUv?"#define ALPHAMAP_UV "+t.alphaMapUv:"",t.lightMapUv?"#define LIGHTMAP_UV "+t.lightMapUv:"",t.aoMapUv?"#define AOMAP_UV "+t.aoMapUv:"",t.emissiveMapUv?"#define EMISSIVEMAP_UV "+t.emissiveMapUv:"",t.bumpMapUv?"#define BUMPMAP_UV "+t.bumpMapUv:"",t.normalMapUv?"#define NORMALMAP_UV "+t.normalMapUv:"",t.displacementMapUv?"#define DISPLACEMENTMAP_UV "+t.displacementMapUv:"",t.metalnessMapUv?"#define METALNESSMAP_UV "+t.metalnessMapUv:"",t.roughnessMapUv?"#define ROUGHNESSMAP_UV "+t.roughnessMapUv:"",t.anisotropyMapUv?"#define ANISOTROPYMAP_UV "+t.anisotropyMapUv:"",t.clearcoatMapUv?"#define CLEARCOATMAP_UV "+t.clearcoatMapUv:"",t.clearcoatNormalMapUv?"#define CLEARCOAT_NORMALMAP_UV "+t.clearcoatNormalMapUv:"",t.clearcoatRoughnessMapUv?"#define CLEARCOAT_ROUGHNESSMAP_UV "+t.clearcoatRoughnessMapUv:"",t.iridescenceMapUv?"#define IRIDESCENCEMAP_UV "+t.iridescenceMapUv:"",t.iridescenceThicknessMapUv?"#define IRIDESCENCE_THICKNESSMAP_UV "+t.iridescenceThicknessMapUv:"",t.sheenColorMapUv?"#define SHEEN_COLORMAP_UV "+t.sheenColorMapUv:"",t.sheenRoughnessMapUv?"#define SHEEN_ROUGHNESSMAP_UV "+t.sheenRoughnessMapUv:"",t.specularMapUv?"#define SPECULARMAP_UV "+t.specularMapUv:"",t.specularColorMapUv?"#define SPECULAR_COLORMAP_UV "+t.specularColorMapUv:"",t.specularIntensityMapUv?"#define SPECULAR_INTENSITYMAP_UV "+t.specularIntensityMapUv:"",t.transmissionMapUv?"#define TRANSMISSIONMAP_UV "+t.transmissionMapUv:"",t.thicknessMapUv?"#define THICKNESSMAP_UV "+t.thicknessMapUv:"",t.vertexTangents&&t.flatShading===!1?"#define USE_TANGENT":"",t.vertexColors?"#define USE_COLOR":"",t.vertexAlphas?"#define USE_COLOR_ALPHA":"",t.vertexUv1s?"#define USE_UV1":"",t.vertexUv2s?"#define USE_UV2":"",t.vertexUv3s?"#define USE_UV3":"",t.pointsUvs?"#define USE_POINTS_UV":"",t.flatShading?"#define FLAT_SHADED":"",t.skinning?"#define USE_SKINNING":"",t.morphTargets?"#define USE_MORPHTARGETS":"",t.morphNormals&&t.flatShading===!1?"#define USE_MORPHNORMALS":"",t.morphColors?"#define USE_MORPHCOLORS":"",t.morphTargetsCount>0?"#define MORPHTARGETS_TEXTURE_STRIDE "+t.morphTextureStride:"",t.morphTargetsCount>0?"#define MORPHTARGETS_COUNT "+t.morphTargetsCount:"",t.doubleSided?"#define DOUBLE_SIDED":"",t.flipSided?"#define FLIP_SIDED":"",t.shadowMapEnabled?"#define USE_SHADOWMAP":"",t.shadowMapEnabled?"#define "+l:"",t.sizeAttenuation?"#define USE_SIZEATTENUATION":"",t.numLightProbes>0?"#define USE_LIGHT_PROBES":"",t.logarithmicDepthBuffer?"#define USE_LOGDEPTHBUF":"",t.reverseDepthBuffer?"#define USE_REVERSEDEPTHBUF":"","uniform mat4 modelMatrix;","uniform mat4 modelViewMatrix;","uniform mat4 projectionMatrix;","uniform mat4 viewMatrix;","uniform mat3 normalMatrix;","uniform vec3 cameraPosition;","uniform bool isOrthographic;","#ifdef USE_INSTANCING","	attribute mat4 instanceMatrix;","#endif","#ifdef USE_INSTANCING_COLOR","	attribute vec3 instanceColor;","#endif","#ifdef USE_INSTANCING_MORPH","	uniform sampler2D morphTexture;","#endif","attribute vec3 position;","attribute vec3 normal;","attribute vec2 uv;","#ifdef USE_UV1","	attribute vec2 uv1;","#endif","#ifdef USE_UV2","	attribute vec2 uv2;","#endif","#ifdef USE_UV3","	attribute vec2 uv3;","#endif","#ifdef USE_TANGENT","	attribute vec4 tangent;","#endif","#if defined( USE_COLOR_ALPHA )","	attribute vec4 color;","#elif defined( USE_COLOR )","	attribute vec3 color;","#endif","#ifdef USE_SKINNING","	attribute vec4 skinIndex;","	attribute vec4 skinWeight;","#endif",`
`].filter(Ls).join(`
`),p=[Sc(t),"#define SHADER_TYPE "+t.shaderType,"#define SHADER_NAME "+t.shaderName,g,t.useFog&&t.fog?"#define USE_FOG":"",t.useFog&&t.fogExp2?"#define FOG_EXP2":"",t.alphaToCoverage?"#define ALPHA_TO_COVERAGE":"",t.map?"#define USE_MAP":"",t.matcap?"#define USE_MATCAP":"",t.envMap?"#define USE_ENVMAP":"",t.envMap?"#define "+c:"",t.envMap?"#define "+h:"",t.envMap?"#define "+d:"",u?"#define CUBEUV_TEXEL_WIDTH "+u.texelWidth:"",u?"#define CUBEUV_TEXEL_HEIGHT "+u.texelHeight:"",u?"#define CUBEUV_MAX_MIP "+u.maxMip+".0":"",t.lightMap?"#define USE_LIGHTMAP":"",t.aoMap?"#define USE_AOMAP":"",t.bumpMap?"#define USE_BUMPMAP":"",t.normalMap?"#define USE_NORMALMAP":"",t.normalMapObjectSpace?"#define USE_NORMALMAP_OBJECTSPACE":"",t.normalMapTangentSpace?"#define USE_NORMALMAP_TANGENTSPACE":"",t.emissiveMap?"#define USE_EMISSIVEMAP":"",t.anisotropy?"#define USE_ANISOTROPY":"",t.anisotropyMap?"#define USE_ANISOTROPYMAP":"",t.clearcoat?"#define USE_CLEARCOAT":"",t.clearcoatMap?"#define USE_CLEARCOATMAP":"",t.clearcoatRoughnessMap?"#define USE_CLEARCOAT_ROUGHNESSMAP":"",t.clearcoatNormalMap?"#define USE_CLEARCOAT_NORMALMAP":"",t.dispersion?"#define USE_DISPERSION":"",t.iridescence?"#define USE_IRIDESCENCE":"",t.iridescenceMap?"#define USE_IRIDESCENCEMAP":"",t.iridescenceThicknessMap?"#define USE_IRIDESCENCE_THICKNESSMAP":"",t.specularMap?"#define USE_SPECULARMAP":"",t.specularColorMap?"#define USE_SPECULAR_COLORMAP":"",t.specularIntensityMap?"#define USE_SPECULAR_INTENSITYMAP":"",t.roughnessMap?"#define USE_ROUGHNESSMAP":"",t.metalnessMap?"#define USE_METALNESSMAP":"",t.alphaMap?"#define USE_ALPHAMAP":"",t.alphaTest?"#define USE_ALPHATEST":"",t.alphaHash?"#define USE_ALPHAHASH":"",t.sheen?"#define USE_SHEEN":"",t.sheenColorMap?"#define USE_SHEEN_COLORMAP":"",t.sheenRoughnessMap?"#define USE_SHEEN_ROUGHNESSMAP":"",t.transmission?"#define USE_TRANSMISSION":"",t.transmissionMap?"#define USE_TRANSMISSIONMAP":"",t.thicknessMap?"#define USE_THICKNESSMAP":"",t.vertexTangents&&t.flatShading===!1?"#define USE_TANGENT":"",t.vertexColors||t.instancingColor||t.batchingColor?"#define USE_COLOR":"",t.vertexAlphas?"#define USE_COLOR_ALPHA":"",t.vertexUv1s?"#define USE_UV1":"",t.vertexUv2s?"#define USE_UV2":"",t.vertexUv3s?"#define USE_UV3":"",t.pointsUvs?"#define USE_POINTS_UV":"",t.gradientMap?"#define USE_GRADIENTMAP":"",t.flatShading?"#define FLAT_SHADED":"",t.doubleSided?"#define DOUBLE_SIDED":"",t.flipSided?"#define FLIP_SIDED":"",t.shadowMapEnabled?"#define USE_SHADOWMAP":"",t.shadowMapEnabled?"#define "+l:"",t.premultipliedAlpha?"#define PREMULTIPLIED_ALPHA":"",t.numLightProbes>0?"#define USE_LIGHT_PROBES":"",t.decodeVideoTexture?"#define DECODE_VIDEO_TEXTURE":"",t.decodeVideoTextureEmissive?"#define DECODE_VIDEO_TEXTURE_EMISSIVE":"",t.logarithmicDepthBuffer?"#define USE_LOGDEPTHBUF":"",t.reverseDepthBuffer?"#define USE_REVERSEDEPTHBUF":"","uniform mat4 viewMatrix;","uniform vec3 cameraPosition;","uniform bool isOrthographic;",t.toneMapping!==en?"#define TONE_MAPPING":"",t.toneMapping!==en?Ze.tonemapping_pars_fragment:"",t.toneMapping!==en?e0("toneMapping",t.toneMapping):"",t.dithering?"#define DITHERING":"",t.opaque?"#define OPAQUE":"",Ze.colorspace_pars_fragment,$g("linearToOutputTexel",t.outputColorSpace),t0(),t.useDepthPacking?"#define DEPTH_PACKING "+t.depthPacking:"",`
`].filter(Ls).join(`
`)),a=Fo(a),a=yc(a,t),a=Mc(a,t),o=Fo(o),o=yc(o,t),o=Mc(o,t),a=wc(a),o=wc(o),t.isRawShaderMaterial!==!0&&(w=`#version 300 es
`,m=[f,"#define attribute in","#define varying out","#define texture2D texture"].join(`
`)+`
`+m,p=["#define varying in",t.glslVersion===Fl?"":"layout(location = 0) out highp vec4 pc_fragColor;",t.glslVersion===Fl?"":"#define gl_FragColor pc_fragColor","#define gl_FragDepthEXT gl_FragDepth","#define texture2D texture","#define textureCube texture","#define texture2DProj textureProj","#define texture2DLodEXT textureLod","#define texture2DProjLodEXT textureProjLod","#define textureCubeLodEXT textureLod","#define texture2DGradEXT textureGrad","#define texture2DProjGradEXT textureProjGrad","#define textureCubeGradEXT textureGrad"].join(`
`)+`
`+p);const M=w+m+a,x=w+p+o,R=vc(n,n.VERTEX_SHADER,M),E=vc(n,n.FRAGMENT_SHADER,x);n.attachShader(v,R),n.attachShader(v,E),t.index0AttributeName!==void 0?n.bindAttribLocation(v,0,t.index0AttributeName):t.morphTargets===!0&&n.bindAttribLocation(v,0,"position"),n.linkProgram(v);function C(P){if(r.debug.checkShaderErrors){const D=n.getProgramInfoLog(v).trim(),k=n.getShaderInfoLog(R).trim(),Y=n.getShaderInfoLog(E).trim();let j=!0,X=!0;if(n.getProgramParameter(v,n.LINK_STATUS)===!1)if(j=!1,typeof r.debug.onShaderError=="function")r.debug.onShaderError(n,v,R,E);else{const ie=_c(n,R,"vertex"),V=_c(n,E,"fragment");console.error("THREE.WebGLProgram: Shader Error "+n.getError()+" - VALIDATE_STATUS "+n.getProgramParameter(v,n.VALIDATE_STATUS)+`

Material Name: `+P.name+`
Material Type: `+P.type+`

Program Info Log: `+D+`
`+ie+`
`+V)}else D!==""?console.warn("THREE.WebGLProgram: Program Info Log:",D):(k===""||Y==="")&&(X=!1);X&&(P.diagnostics={runnable:j,programLog:D,vertexShader:{log:k,prefix:m},fragmentShader:{log:Y,prefix:p}})}n.deleteShader(R),n.deleteShader(E),L=new Hr(n,v),_=s0(n,v)}let L;this.getUniforms=function(){return L===void 0&&C(this),L};let _;this.getAttributes=function(){return _===void 0&&C(this),_};let b=t.rendererExtensionParallelShaderCompile===!1;return this.isReady=function(){return b===!1&&(b=n.getProgramParameter(v,Kg)),b},this.destroy=function(){i.releaseStatesOfProgram(this),n.deleteProgram(v),this.program=void 0},this.type=t.shaderType,this.name=t.shaderName,this.id=jg++,this.cacheKey=e,this.usedTimes=1,this.program=v,this.vertexShader=R,this.fragmentShader=E,this}let g0=0;class v0{constructor(){this.shaderCache=new Map,this.materialCache=new Map}update(e){const t=e.vertexShader,i=e.fragmentShader,n=this._getShaderStage(t),s=this._getShaderStage(i),a=this._getShaderCacheForMaterial(e);return a.has(n)===!1&&(a.add(n),n.usedTimes++),a.has(s)===!1&&(a.add(s),s.usedTimes++),this}remove(e){const t=this.materialCache.get(e);for(const i of t)i.usedTimes--,i.usedTimes===0&&this.shaderCache.delete(i.code);return this.materialCache.delete(e),this}getVertexShaderID(e){return this._getShaderStage(e.vertexShader).id}getFragmentShaderID(e){return this._getShaderStage(e.fragmentShader).id}dispose(){this.shaderCache.clear(),this.materialCache.clear()}_getShaderCacheForMaterial(e){const t=this.materialCache;let i=t.get(e);return i===void 0&&(i=new Set,t.set(e,i)),i}_getShaderStage(e){const t=this.shaderCache;let i=t.get(e);return i===void 0&&(i=new x0(e),t.set(e,i)),i}}class x0{constructor(e){this.id=g0++,this.code=e,this.usedTimes=0}}function _0(r,e,t,i,n,s,a){const o=new al,l=new v0,c=new Set,h=[],d=n.logarithmicDepthBuffer,u=n.vertexTextures;let f=n.precision;const g={MeshDepthMaterial:"depth",MeshDistanceMaterial:"distanceRGBA",MeshNormalMaterial:"normal",MeshBasicMaterial:"basic",MeshLambertMaterial:"lambert",MeshPhongMaterial:"phong",MeshToonMaterial:"toon",MeshStandardMaterial:"physical",MeshPhysicalMaterial:"physical",MeshMatcapMaterial:"matcap",LineBasicMaterial:"basic",LineDashedMaterial:"dashed",PointsMaterial:"points",ShadowMaterial:"shadow",SpriteMaterial:"sprite"};function v(_){return c.add(_),_===0?"uv":`uv${_}`}function m(_,b,P,D,k){const Y=D.fog,j=k.geometry,X=_.isMeshStandardMaterial?D.environment:null,ie=(_.isMeshStandardMaterial?t:e).get(_.envMap||X),V=ie&&ie.mapping===Jr?ie.image.height:null,he=g[_.type];_.precision!==null&&(f=n.getMaxPrecision(_.precision),f!==_.precision&&console.warn("THREE.WebGLProgram.getParameters:",_.precision,"not supported, using",f,"instead."));const xe=j.morphAttributes.position||j.morphAttributes.normal||j.morphAttributes.color,be=xe!==void 0?xe.length:0;let He=0;j.morphAttributes.position!==void 0&&(He=1),j.morphAttributes.normal!==void 0&&(He=2),j.morphAttributes.color!==void 0&&(He=3);let Je,J,ae,Ce;if(he){const rt=xi[he];Je=rt.vertexShader,J=rt.fragmentShader}else Je=_.vertexShader,J=_.fragmentShader,l.update(_),ae=l.getVertexShaderID(_),Ce=l.getFragmentShaderID(_);const me=r.getRenderTarget(),Ne=r.state.buffers.depth.getReversed(),B=k.isInstancedMesh===!0,G=k.isBatchedMesh===!0,re=!!_.map,ne=!!_.matcap,ce=!!ie,I=!!_.aoMap,se=!!_.lightMap,$=!!_.bumpMap,we=!!_.normalMap,ue=!!_.displacementMap,ke=!!_.emissiveMap,pe=!!_.metalnessMap,A=!!_.roughnessMap,S=_.anisotropy>0,O=_.clearcoat>0,q=_.dispersion>0,te=_.iridescence>0,K=_.sheen>0,Te=_.transmission>0,de=S&&!!_.anisotropyMap,Se=O&&!!_.clearcoatMap,Ke=O&&!!_.clearcoatNormalMap,oe=O&&!!_.clearcoatRoughnessMap,Ae=te&&!!_.iridescenceMap,Be=te&&!!_.iridescenceThicknessMap,ze=K&&!!_.sheenColorMap,Ee=K&&!!_.sheenRoughnessMap,Qe=!!_.specularMap,Ye=!!_.specularColorMap,lt=!!_.specularIntensityMap,N=Te&&!!_.transmissionMap,ve=Te&&!!_.thicknessMap,Z=!!_.gradientMap,ee=!!_.alphaMap,Me=_.alphaTest>0,_e=!!_.alphaHash,Ve=!!_.extensions;let xt=en;_.toneMapped&&(me===null||me.isXRRenderTarget===!0)&&(xt=r.toneMapping);const It={shaderID:he,shaderType:_.type,shaderName:_.name,vertexShader:Je,fragmentShader:J,defines:_.defines,customVertexShaderID:ae,customFragmentShaderID:Ce,isRawShaderMaterial:_.isRawShaderMaterial===!0,glslVersion:_.glslVersion,precision:f,batching:G,batchingColor:G&&k._colorsTexture!==null,instancing:B,instancingColor:B&&k.instanceColor!==null,instancingMorph:B&&k.morphTexture!==null,supportsVertexTextures:u,outputColorSpace:me===null?r.outputColorSpace:me.isXRRenderTarget===!0?me.texture.colorSpace:Gt,alphaToCoverage:!!_.alphaToCoverage,map:re,matcap:ne,envMap:ce,envMapMode:ce&&ie.mapping,envMapCubeUVHeight:V,aoMap:I,lightMap:se,bumpMap:$,normalMap:we,displacementMap:u&&ue,emissiveMap:ke,normalMapObjectSpace:we&&_.normalMapType===dd,normalMapTangentSpace:we&&_.normalMapType===Oh,metalnessMap:pe,roughnessMap:A,anisotropy:S,anisotropyMap:de,clearcoat:O,clearcoatMap:Se,clearcoatNormalMap:Ke,clearcoatRoughnessMap:oe,dispersion:q,iridescence:te,iridescenceMap:Ae,iridescenceThicknessMap:Be,sheen:K,sheenColorMap:ze,sheenRoughnessMap:Ee,specularMap:Qe,specularColorMap:Ye,specularIntensityMap:lt,transmission:Te,transmissionMap:N,thicknessMap:ve,gradientMap:Z,opaque:_.transparent===!1&&_.blending===qn&&_.alphaToCoverage===!1,alphaMap:ee,alphaTest:Me,alphaHash:_e,combine:_.combine,mapUv:re&&v(_.map.channel),aoMapUv:I&&v(_.aoMap.channel),lightMapUv:se&&v(_.lightMap.channel),bumpMapUv:$&&v(_.bumpMap.channel),normalMapUv:we&&v(_.normalMap.channel),displacementMapUv:ue&&v(_.displacementMap.channel),emissiveMapUv:ke&&v(_.emissiveMap.channel),metalnessMapUv:pe&&v(_.metalnessMap.channel),roughnessMapUv:A&&v(_.roughnessMap.channel),anisotropyMapUv:de&&v(_.anisotropyMap.channel),clearcoatMapUv:Se&&v(_.clearcoatMap.channel),clearcoatNormalMapUv:Ke&&v(_.clearcoatNormalMap.channel),clearcoatRoughnessMapUv:oe&&v(_.clearcoatRoughnessMap.channel),iridescenceMapUv:Ae&&v(_.iridescenceMap.channel),iridescenceThicknessMapUv:Be&&v(_.iridescenceThicknessMap.channel),sheenColorMapUv:ze&&v(_.sheenColorMap.channel),sheenRoughnessMapUv:Ee&&v(_.sheenRoughnessMap.channel),specularMapUv:Qe&&v(_.specularMap.channel),specularColorMapUv:Ye&&v(_.specularColorMap.channel),specularIntensityMapUv:lt&&v(_.specularIntensityMap.channel),transmissionMapUv:N&&v(_.transmissionMap.channel),thicknessMapUv:ve&&v(_.thicknessMap.channel),alphaMapUv:ee&&v(_.alphaMap.channel),vertexTangents:!!j.attributes.tangent&&(we||S),vertexColors:_.vertexColors,vertexAlphas:_.vertexColors===!0&&!!j.attributes.color&&j.attributes.color.itemSize===4,pointsUvs:k.isPoints===!0&&!!j.attributes.uv&&(re||ee),fog:!!Y,useFog:_.fog===!0,fogExp2:!!Y&&Y.isFogExp2,flatShading:_.flatShading===!0,sizeAttenuation:_.sizeAttenuation===!0,logarithmicDepthBuffer:d,reverseDepthBuffer:Ne,skinning:k.isSkinnedMesh===!0,morphTargets:j.morphAttributes.position!==void 0,morphNormals:j.morphAttributes.normal!==void 0,morphColors:j.morphAttributes.color!==void 0,morphTargetsCount:be,morphTextureStride:He,numDirLights:b.directional.length,numPointLights:b.point.length,numSpotLights:b.spot.length,numSpotLightMaps:b.spotLightMap.length,numRectAreaLights:b.rectArea.length,numHemiLights:b.hemi.length,numDirLightShadows:b.directionalShadowMap.length,numPointLightShadows:b.pointShadowMap.length,numSpotLightShadows:b.spotShadowMap.length,numSpotLightShadowsWithMaps:b.numSpotLightShadowsWithMaps,numLightProbes:b.numLightProbes,numClippingPlanes:a.numPlanes,numClipIntersection:a.numIntersection,dithering:_.dithering,shadowMapEnabled:r.shadowMap.enabled&&P.length>0,shadowMapType:r.shadowMap.type,toneMapping:xt,decodeVideoTexture:re&&_.map.isVideoTexture===!0&&je.getTransfer(_.map.colorSpace)===at,decodeVideoTextureEmissive:ke&&_.emissiveMap.isVideoTexture===!0&&je.getTransfer(_.emissiveMap.colorSpace)===at,premultipliedAlpha:_.premultipliedAlpha,doubleSided:_.side===zt,flipSided:_.side===Ft,useDepthPacking:_.depthPacking>=0,depthPacking:_.depthPacking||0,index0AttributeName:_.index0AttributeName,extensionClipCullDistance:Ve&&_.extensions.clipCullDistance===!0&&i.has("WEBGL_clip_cull_distance"),extensionMultiDraw:(Ve&&_.extensions.multiDraw===!0||G)&&i.has("WEBGL_multi_draw"),rendererExtensionParallelShaderCompile:i.has("KHR_parallel_shader_compile"),customProgramCacheKey:_.customProgramCacheKey()};return It.vertexUv1s=c.has(1),It.vertexUv2s=c.has(2),It.vertexUv3s=c.has(3),c.clear(),It}function p(_){const b=[];if(_.shaderID?b.push(_.shaderID):(b.push(_.customVertexShaderID),b.push(_.customFragmentShaderID)),_.defines!==void 0)for(const P in _.defines)b.push(P),b.push(_.defines[P]);return _.isRawShaderMaterial===!1&&(w(b,_),M(b,_),b.push(r.outputColorSpace)),b.push(_.customProgramCacheKey),b.join()}function w(_,b){_.push(b.precision),_.push(b.outputColorSpace),_.push(b.envMapMode),_.push(b.envMapCubeUVHeight),_.push(b.mapUv),_.push(b.alphaMapUv),_.push(b.lightMapUv),_.push(b.aoMapUv),_.push(b.bumpMapUv),_.push(b.normalMapUv),_.push(b.displacementMapUv),_.push(b.emissiveMapUv),_.push(b.metalnessMapUv),_.push(b.roughnessMapUv),_.push(b.anisotropyMapUv),_.push(b.clearcoatMapUv),_.push(b.clearcoatNormalMapUv),_.push(b.clearcoatRoughnessMapUv),_.push(b.iridescenceMapUv),_.push(b.iridescenceThicknessMapUv),_.push(b.sheenColorMapUv),_.push(b.sheenRoughnessMapUv),_.push(b.specularMapUv),_.push(b.specularColorMapUv),_.push(b.specularIntensityMapUv),_.push(b.transmissionMapUv),_.push(b.thicknessMapUv),_.push(b.combine),_.push(b.fogExp2),_.push(b.sizeAttenuation),_.push(b.morphTargetsCount),_.push(b.morphAttributeCount),_.push(b.numDirLights),_.push(b.numPointLights),_.push(b.numSpotLights),_.push(b.numSpotLightMaps),_.push(b.numHemiLights),_.push(b.numRectAreaLights),_.push(b.numDirLightShadows),_.push(b.numPointLightShadows),_.push(b.numSpotLightShadows),_.push(b.numSpotLightShadowsWithMaps),_.push(b.numLightProbes),_.push(b.shadowMapType),_.push(b.toneMapping),_.push(b.numClippingPlanes),_.push(b.numClipIntersection),_.push(b.depthPacking)}function M(_,b){o.disableAll(),b.supportsVertexTextures&&o.enable(0),b.instancing&&o.enable(1),b.instancingColor&&o.enable(2),b.instancingMorph&&o.enable(3),b.matcap&&o.enable(4),b.envMap&&o.enable(5),b.normalMapObjectSpace&&o.enable(6),b.normalMapTangentSpace&&o.enable(7),b.clearcoat&&o.enable(8),b.iridescence&&o.enable(9),b.alphaTest&&o.enable(10),b.vertexColors&&o.enable(11),b.vertexAlphas&&o.enable(12),b.vertexUv1s&&o.enable(13),b.vertexUv2s&&o.enable(14),b.vertexUv3s&&o.enable(15),b.vertexTangents&&o.enable(16),b.anisotropy&&o.enable(17),b.alphaHash&&o.enable(18),b.batching&&o.enable(19),b.dispersion&&o.enable(20),b.batchingColor&&o.enable(21),_.push(o.mask),o.disableAll(),b.fog&&o.enable(0),b.useFog&&o.enable(1),b.flatShading&&o.enable(2),b.logarithmicDepthBuffer&&o.enable(3),b.reverseDepthBuffer&&o.enable(4),b.skinning&&o.enable(5),b.morphTargets&&o.enable(6),b.morphNormals&&o.enable(7),b.morphColors&&o.enable(8),b.premultipliedAlpha&&o.enable(9),b.shadowMapEnabled&&o.enable(10),b.doubleSided&&o.enable(11),b.flipSided&&o.enable(12),b.useDepthPacking&&o.enable(13),b.dithering&&o.enable(14),b.transmission&&o.enable(15),b.sheen&&o.enable(16),b.opaque&&o.enable(17),b.pointsUvs&&o.enable(18),b.decodeVideoTexture&&o.enable(19),b.decodeVideoTextureEmissive&&o.enable(20),b.alphaToCoverage&&o.enable(21),_.push(o.mask)}function x(_){const b=g[_.type];let P;if(b){const D=xi[b];P=yi.clone(D.uniforms)}else P=_.uniforms;return P}function R(_,b){let P;for(let D=0,k=h.length;D<k;D++){const Y=h[D];if(Y.cacheKey===b){P=Y,++P.usedTimes;break}}return P===void 0&&(P=new m0(r,b,_,s),h.push(P)),P}function E(_){if(--_.usedTimes===0){const b=h.indexOf(_);h[b]=h[h.length-1],h.pop(),_.destroy()}}function C(_){l.remove(_)}function L(){l.dispose()}return{getParameters:m,getProgramCacheKey:p,getUniforms:x,acquireProgram:R,releaseProgram:E,releaseShaderCache:C,programs:h,dispose:L}}function y0(){let r=new WeakMap;function e(a){return r.has(a)}function t(a){let o=r.get(a);return o===void 0&&(o={},r.set(a,o)),o}function i(a){r.delete(a)}function n(a,o,l){r.get(a)[o]=l}function s(){r=new WeakMap}return{has:e,get:t,remove:i,update:n,dispose:s}}function M0(r,e){return r.groupOrder!==e.groupOrder?r.groupOrder-e.groupOrder:r.renderOrder!==e.renderOrder?r.renderOrder-e.renderOrder:r.material.id!==e.material.id?r.material.id-e.material.id:r.z!==e.z?r.z-e.z:r.id-e.id}function bc(r,e){return r.groupOrder!==e.groupOrder?r.groupOrder-e.groupOrder:r.renderOrder!==e.renderOrder?r.renderOrder-e.renderOrder:r.z!==e.z?e.z-r.z:r.id-e.id}function Tc(){const r=[];let e=0;const t=[],i=[],n=[];function s(){e=0,t.length=0,i.length=0,n.length=0}function a(d,u,f,g,v,m){let p=r[e];return p===void 0?(p={id:d.id,object:d,geometry:u,material:f,groupOrder:g,renderOrder:d.renderOrder,z:v,group:m},r[e]=p):(p.id=d.id,p.object=d,p.geometry=u,p.material=f,p.groupOrder=g,p.renderOrder=d.renderOrder,p.z=v,p.group=m),e++,p}function o(d,u,f,g,v,m){const p=a(d,u,f,g,v,m);f.transmission>0?i.push(p):f.transparent===!0?n.push(p):t.push(p)}function l(d,u,f,g,v,m){const p=a(d,u,f,g,v,m);f.transmission>0?i.unshift(p):f.transparent===!0?n.unshift(p):t.unshift(p)}function c(d,u){t.length>1&&t.sort(d||M0),i.length>1&&i.sort(u||bc),n.length>1&&n.sort(u||bc)}function h(){for(let d=e,u=r.length;d<u;d++){const f=r[d];if(f.id===null)break;f.id=null,f.object=null,f.geometry=null,f.material=null,f.group=null}}return{opaque:t,transmissive:i,transparent:n,init:s,push:o,unshift:l,finish:h,sort:c}}function w0(){let r=new WeakMap;function e(i,n){const s=r.get(i);let a;return s===void 0?(a=new Tc,r.set(i,[a])):n>=s.length?(a=new Tc,s.push(a)):a=s[n],a}function t(){r=new WeakMap}return{get:e,dispose:t}}function S0(){const r={};return{get:function(e){if(r[e.id]!==void 0)return r[e.id];let t;switch(e.type){case"DirectionalLight":t={direction:new y,color:new ge};break;case"SpotLight":t={position:new y,direction:new y,color:new ge,distance:0,coneCos:0,penumbraCos:0,decay:0};break;case"PointLight":t={position:new y,color:new ge,distance:0,decay:0};break;case"HemisphereLight":t={direction:new y,skyColor:new ge,groundColor:new ge};break;case"RectAreaLight":t={color:new ge,position:new y,halfWidth:new y,halfHeight:new y};break}return r[e.id]=t,t}}}function b0(){const r={};return{get:function(e){if(r[e.id]!==void 0)return r[e.id];let t;switch(e.type){case"DirectionalLight":t={shadowIntensity:1,shadowBias:0,shadowNormalBias:0,shadowRadius:1,shadowMapSize:new Q};break;case"SpotLight":t={shadowIntensity:1,shadowBias:0,shadowNormalBias:0,shadowRadius:1,shadowMapSize:new Q};break;case"PointLight":t={shadowIntensity:1,shadowBias:0,shadowNormalBias:0,shadowRadius:1,shadowMapSize:new Q,shadowCameraNear:1,shadowCameraFar:1e3};break}return r[e.id]=t,t}}}let T0=0;function A0(r,e){return(e.castShadow?2:0)-(r.castShadow?2:0)+(e.map?1:0)-(r.map?1:0)}function E0(r){const e=new S0,t=b0(),i={version:0,hash:{directionalLength:-1,pointLength:-1,spotLength:-1,rectAreaLength:-1,hemiLength:-1,numDirectionalShadows:-1,numPointShadows:-1,numSpotShadows:-1,numSpotMaps:-1,numLightProbes:-1},ambient:[0,0,0],probe:[],directional:[],directionalShadow:[],directionalShadowMap:[],directionalShadowMatrix:[],spot:[],spotLightMap:[],spotShadow:[],spotShadowMap:[],spotLightMatrix:[],rectArea:[],rectAreaLTC1:null,rectAreaLTC2:null,point:[],pointShadow:[],pointShadowMap:[],pointShadowMatrix:[],hemi:[],numSpotLightShadowsWithMaps:0,numLightProbes:0};for(let c=0;c<9;c++)i.probe.push(new y);const n=new y,s=new Oe,a=new Oe;function o(c){let h=0,d=0,u=0;for(let _=0;_<9;_++)i.probe[_].set(0,0,0);let f=0,g=0,v=0,m=0,p=0,w=0,M=0,x=0,R=0,E=0,C=0;c.sort(A0);for(let _=0,b=c.length;_<b;_++){const P=c[_],D=P.color,k=P.intensity,Y=P.distance,j=P.shadow&&P.shadow.map?P.shadow.map.texture:null;if(P.isAmbientLight)h+=D.r*k,d+=D.g*k,u+=D.b*k;else if(P.isLightProbe){for(let X=0;X<9;X++)i.probe[X].addScaledVector(P.sh.coefficients[X],k);C++}else if(P.isDirectionalLight){const X=e.get(P);if(X.color.copy(P.color).multiplyScalar(P.intensity),P.castShadow){const ie=P.shadow,V=t.get(P);V.shadowIntensity=ie.intensity,V.shadowBias=ie.bias,V.shadowNormalBias=ie.normalBias,V.shadowRadius=ie.radius,V.shadowMapSize=ie.mapSize,i.directionalShadow[f]=V,i.directionalShadowMap[f]=j,i.directionalShadowMatrix[f]=P.shadow.matrix,w++}i.directional[f]=X,f++}else if(P.isSpotLight){const X=e.get(P);X.position.setFromMatrixPosition(P.matrixWorld),X.color.copy(D).multiplyScalar(k),X.distance=Y,X.coneCos=Math.cos(P.angle),X.penumbraCos=Math.cos(P.angle*(1-P.penumbra)),X.decay=P.decay,i.spot[v]=X;const ie=P.shadow;if(P.map&&(i.spotLightMap[R]=P.map,R++,ie.updateMatrices(P),P.castShadow&&E++),i.spotLightMatrix[v]=ie.matrix,P.castShadow){const V=t.get(P);V.shadowIntensity=ie.intensity,V.shadowBias=ie.bias,V.shadowNormalBias=ie.normalBias,V.shadowRadius=ie.radius,V.shadowMapSize=ie.mapSize,i.spotShadow[v]=V,i.spotShadowMap[v]=j,x++}v++}else if(P.isRectAreaLight){const X=e.get(P);X.color.copy(D).multiplyScalar(k),X.halfWidth.set(P.width*.5,0,0),X.halfHeight.set(0,P.height*.5,0),i.rectArea[m]=X,m++}else if(P.isPointLight){const X=e.get(P);if(X.color.copy(P.color).multiplyScalar(P.intensity),X.distance=P.distance,X.decay=P.decay,P.castShadow){const ie=P.shadow,V=t.get(P);V.shadowIntensity=ie.intensity,V.shadowBias=ie.bias,V.shadowNormalBias=ie.normalBias,V.shadowRadius=ie.radius,V.shadowMapSize=ie.mapSize,V.shadowCameraNear=ie.camera.near,V.shadowCameraFar=ie.camera.far,i.pointShadow[g]=V,i.pointShadowMap[g]=j,i.pointShadowMatrix[g]=P.shadow.matrix,M++}i.point[g]=X,g++}else if(P.isHemisphereLight){const X=e.get(P);X.skyColor.copy(P.color).multiplyScalar(k),X.groundColor.copy(P.groundColor).multiplyScalar(k),i.hemi[p]=X,p++}}m>0&&(r.has("OES_texture_float_linear")===!0?(i.rectAreaLTC1=fe.LTC_FLOAT_1,i.rectAreaLTC2=fe.LTC_FLOAT_2):(i.rectAreaLTC1=fe.LTC_HALF_1,i.rectAreaLTC2=fe.LTC_HALF_2)),i.ambient[0]=h,i.ambient[1]=d,i.ambient[2]=u;const L=i.hash;(L.directionalLength!==f||L.pointLength!==g||L.spotLength!==v||L.rectAreaLength!==m||L.hemiLength!==p||L.numDirectionalShadows!==w||L.numPointShadows!==M||L.numSpotShadows!==x||L.numSpotMaps!==R||L.numLightProbes!==C)&&(i.directional.length=f,i.spot.length=v,i.rectArea.length=m,i.point.length=g,i.hemi.length=p,i.directionalShadow.length=w,i.directionalShadowMap.length=w,i.pointShadow.length=M,i.pointShadowMap.length=M,i.spotShadow.length=x,i.spotShadowMap.length=x,i.directionalShadowMatrix.length=w,i.pointShadowMatrix.length=M,i.spotLightMatrix.length=x+R-E,i.spotLightMap.length=R,i.numSpotLightShadowsWithMaps=E,i.numLightProbes=C,L.directionalLength=f,L.pointLength=g,L.spotLength=v,L.rectAreaLength=m,L.hemiLength=p,L.numDirectionalShadows=w,L.numPointShadows=M,L.numSpotShadows=x,L.numSpotMaps=R,L.numLightProbes=C,i.version=T0++)}function l(c,h){let d=0,u=0,f=0,g=0,v=0;const m=h.matrixWorldInverse;for(let p=0,w=c.length;p<w;p++){const M=c[p];if(M.isDirectionalLight){const x=i.directional[d];x.direction.setFromMatrixPosition(M.matrixWorld),n.setFromMatrixPosition(M.target.matrixWorld),x.direction.sub(n),x.direction.transformDirection(m),d++}else if(M.isSpotLight){const x=i.spot[f];x.position.setFromMatrixPosition(M.matrixWorld),x.position.applyMatrix4(m),x.direction.setFromMatrixPosition(M.matrixWorld),n.setFromMatrixPosition(M.target.matrixWorld),x.direction.sub(n),x.direction.transformDirection(m),f++}else if(M.isRectAreaLight){const x=i.rectArea[g];x.position.setFromMatrixPosition(M.matrixWorld),x.position.applyMatrix4(m),a.identity(),s.copy(M.matrixWorld),s.premultiply(m),a.extractRotation(s),x.halfWidth.set(M.width*.5,0,0),x.halfHeight.set(0,M.height*.5,0),x.halfWidth.applyMatrix4(a),x.halfHeight.applyMatrix4(a),g++}else if(M.isPointLight){const x=i.point[u];x.position.setFromMatrixPosition(M.matrixWorld),x.position.applyMatrix4(m),u++}else if(M.isHemisphereLight){const x=i.hemi[v];x.direction.setFromMatrixPosition(M.matrixWorld),x.direction.transformDirection(m),v++}}}return{setup:o,setupView:l,state:i}}function Ac(r){const e=new E0(r),t=[],i=[];function n(h){c.camera=h,t.length=0,i.length=0}function s(h){t.push(h)}function a(h){i.push(h)}function o(){e.setup(t)}function l(h){e.setupView(t,h)}const c={lightsArray:t,shadowsArray:i,camera:null,lights:e,transmissionRenderTarget:{}};return{init:n,state:c,setupLights:o,setupLightsView:l,pushLight:s,pushShadow:a}}function C0(r){let e=new WeakMap;function t(n,s=0){const a=e.get(n);let o;return a===void 0?(o=new Ac(r),e.set(n,[o])):s>=a.length?(o=new Ac(r),a.push(o)):o=a[s],o}function i(){e=new WeakMap}return{get:t,dispose:i}}class R0 extends mi{static get type(){return"MeshDepthMaterial"}constructor(e){super(),this.isMeshDepthMaterial=!0,this.depthPacking=hd,this.map=null,this.alphaMap=null,this.displacementMap=null,this.displacementScale=1,this.displacementBias=0,this.wireframe=!1,this.wireframeLinewidth=1,this.setValues(e)}copy(e){return super.copy(e),this.depthPacking=e.depthPacking,this.map=e.map,this.alphaMap=e.alphaMap,this.displacementMap=e.displacementMap,this.displacementScale=e.displacementScale,this.displacementBias=e.displacementBias,this.wireframe=e.wireframe,this.wireframeLinewidth=e.wireframeLinewidth,this}}class I0 extends mi{static get type(){return"MeshDistanceMaterial"}constructor(e){super(),this.isMeshDistanceMaterial=!0,this.map=null,this.alphaMap=null,this.displacementMap=null,this.displacementScale=1,this.displacementBias=0,this.setValues(e)}copy(e){return super.copy(e),this.map=e.map,this.alphaMap=e.alphaMap,this.displacementMap=e.displacementMap,this.displacementScale=e.displacementScale,this.displacementBias=e.displacementBias,this}}const L0=`void main() {
	gl_Position = vec4( position, 1.0 );
}`,P0=`uniform sampler2D shadow_pass;
uniform vec2 resolution;
uniform float radius;
#include <packing>
void main() {
	const float samples = float( VSM_SAMPLES );
	float mean = 0.0;
	float squared_mean = 0.0;
	float uvStride = samples <= 1.0 ? 0.0 : 2.0 / ( samples - 1.0 );
	float uvStart = samples <= 1.0 ? 0.0 : - 1.0;
	for ( float i = 0.0; i < samples; i ++ ) {
		float uvOffset = uvStart + i * uvStride;
		#ifdef HORIZONTAL_PASS
			vec2 distribution = unpackRGBATo2Half( texture2D( shadow_pass, ( gl_FragCoord.xy + vec2( uvOffset, 0.0 ) * radius ) / resolution ) );
			mean += distribution.x;
			squared_mean += distribution.y * distribution.y + distribution.x * distribution.x;
		#else
			float depth = unpackRGBAToDepth( texture2D( shadow_pass, ( gl_FragCoord.xy + vec2( 0.0, uvOffset ) * radius ) / resolution ) );
			mean += depth;
			squared_mean += depth * depth;
		#endif
	}
	mean = mean / samples;
	squared_mean = squared_mean / samples;
	float std_dev = sqrt( squared_mean - mean * mean );
	gl_FragColor = pack2HalfToRGBA( vec2( mean, std_dev ) );
}`;function D0(r,e,t){let i=new ol;const n=new Q,s=new Q,a=new tt,o=new R0({depthPacking:ud}),l=new I0,c={},h=t.maxTextureSize,d={[ki]:Ft,[Ft]:ki,[zt]:zt},u=new gt({defines:{VSM_SAMPLES:8},uniforms:{shadow_pass:{value:null},resolution:{value:new Q},radius:{value:4}},vertexShader:L0,fragmentShader:P0}),f=u.clone();f.defines.HORIZONTAL_PASS=1;const g=new vt;g.setAttribute("position",new Mt(new Float32Array([-1,-1,.5,3,-1,.5,-1,3,.5]),3));const v=new Fe(g,u),m=this;this.enabled=!1,this.autoUpdate=!0,this.needsUpdate=!1,this.type=vh;let p=this.type;this.render=function(E,C,L){if(m.enabled===!1||m.autoUpdate===!1&&m.needsUpdate===!1||E.length===0)return;const _=r.getRenderTarget(),b=r.getActiveCubeFace(),P=r.getActiveMipmapLevel(),D=r.state;D.setBlending(Bi),D.buffers.color.setClear(1,1,1,1),D.buffers.depth.setTest(!0),D.setScissorTest(!1);const k=p!==Di&&this.type===Di,Y=p===Di&&this.type!==Di;for(let j=0,X=E.length;j<X;j++){const ie=E[j],V=ie.shadow;if(V===void 0){console.warn("THREE.WebGLShadowMap:",ie,"has no shadow.");continue}if(V.autoUpdate===!1&&V.needsUpdate===!1)continue;n.copy(V.mapSize);const he=V.getFrameExtents();if(n.multiply(he),s.copy(V.mapSize),(n.x>h||n.y>h)&&(n.x>h&&(s.x=Math.floor(h/he.x),n.x=s.x*he.x,V.mapSize.x=s.x),n.y>h&&(s.y=Math.floor(h/he.y),n.y=s.y*he.y,V.mapSize.y=s.y)),V.map===null||k===!0||Y===!0){const be=this.type!==Di?{minFilter:Rt,magFilter:Rt}:{};V.map!==null&&V.map.dispose(),V.map=new Zt(n.x,n.y,be),V.map.texture.name=ie.name+".shadowMap",V.camera.updateProjectionMatrix()}r.setRenderTarget(V.map),r.clear();const xe=V.getViewportCount();for(let be=0;be<xe;be++){const He=V.getViewport(be);a.set(s.x*He.x,s.y*He.y,s.x*He.z,s.y*He.w),D.viewport(a),V.updateMatrices(ie,be),i=V.getFrustum(),x(C,L,V.camera,ie,this.type)}V.isPointLightShadow!==!0&&this.type===Di&&w(V,L),V.needsUpdate=!1}p=this.type,m.needsUpdate=!1,r.setRenderTarget(_,b,P)};function w(E,C){const L=e.update(v);u.defines.VSM_SAMPLES!==E.blurSamples&&(u.defines.VSM_SAMPLES=E.blurSamples,f.defines.VSM_SAMPLES=E.blurSamples,u.needsUpdate=!0,f.needsUpdate=!0),E.mapPass===null&&(E.mapPass=new Zt(n.x,n.y)),u.uniforms.shadow_pass.value=E.map.texture,u.uniforms.resolution.value=E.mapSize,u.uniforms.radius.value=E.radius,r.setRenderTarget(E.mapPass),r.clear(),r.renderBufferDirect(C,null,L,u,v,null),f.uniforms.shadow_pass.value=E.mapPass.texture,f.uniforms.resolution.value=E.mapSize,f.uniforms.radius.value=E.radius,r.setRenderTarget(E.map),r.clear(),r.renderBufferDirect(C,null,L,f,v,null)}function M(E,C,L,_){let b=null;const P=L.isPointLight===!0?E.customDistanceMaterial:E.customDepthMaterial;if(P!==void 0)b=P;else if(b=L.isPointLight===!0?l:o,r.localClippingEnabled&&C.clipShadows===!0&&Array.isArray(C.clippingPlanes)&&C.clippingPlanes.length!==0||C.displacementMap&&C.displacementScale!==0||C.alphaMap&&C.alphaTest>0||C.map&&C.alphaTest>0){const D=b.uuid,k=C.uuid;let Y=c[D];Y===void 0&&(Y={},c[D]=Y);let j=Y[k];j===void 0&&(j=b.clone(),Y[k]=j,C.addEventListener("dispose",R)),b=j}if(b.visible=C.visible,b.wireframe=C.wireframe,_===Di?b.side=C.shadowSide!==null?C.shadowSide:C.side:b.side=C.shadowSide!==null?C.shadowSide:d[C.side],b.alphaMap=C.alphaMap,b.alphaTest=C.alphaTest,b.map=C.map,b.clipShadows=C.clipShadows,b.clippingPlanes=C.clippingPlanes,b.clipIntersection=C.clipIntersection,b.displacementMap=C.displacementMap,b.displacementScale=C.displacementScale,b.displacementBias=C.displacementBias,b.wireframeLinewidth=C.wireframeLinewidth,b.linewidth=C.linewidth,L.isPointLight===!0&&b.isMeshDistanceMaterial===!0){const D=r.properties.get(b);D.light=L}return b}function x(E,C,L,_,b){if(E.visible===!1)return;if(E.layers.test(C.layers)&&(E.isMesh||E.isLine||E.isPoints)&&(E.castShadow||E.receiveShadow&&b===Di)&&(!E.frustumCulled||i.intersectsObject(E))){E.modelViewMatrix.multiplyMatrices(L.matrixWorldInverse,E.matrixWorld);const k=e.update(E),Y=E.material;if(Array.isArray(Y)){const j=k.groups;for(let X=0,ie=j.length;X<ie;X++){const V=j[X],he=Y[V.materialIndex];if(he&&he.visible){const xe=M(E,he,_,b);E.onBeforeShadow(r,E,C,L,k,xe,V),r.renderBufferDirect(L,null,k,xe,E,V),E.onAfterShadow(r,E,C,L,k,xe,V)}}}else if(Y.visible){const j=M(E,Y,_,b);E.onBeforeShadow(r,E,C,L,k,j,null),r.renderBufferDirect(L,null,k,j,E,null),E.onAfterShadow(r,E,C,L,k,j,null)}}const D=E.children;for(let k=0,Y=D.length;k<Y;k++)x(D[k],C,L,_,b)}function R(E){E.target.removeEventListener("dispose",R);for(const L in c){const _=c[L],b=E.target.uuid;b in _&&(_[b].dispose(),delete _[b])}}}const N0={[Ja]:Qa,[$a]:io,[eo]:no,[vn]:to,[Qa]:Ja,[io]:$a,[no]:eo,[to]:vn};function U0(r,e){function t(){let N=!1;const ve=new tt;let Z=null;const ee=new tt(0,0,0,0);return{setMask:function(Me){Z!==Me&&!N&&(r.colorMask(Me,Me,Me,Me),Z=Me)},setLocked:function(Me){N=Me},setClear:function(Me,_e,Ve,xt,It){It===!0&&(Me*=xt,_e*=xt,Ve*=xt),ve.set(Me,_e,Ve,xt),ee.equals(ve)===!1&&(r.clearColor(Me,_e,Ve,xt),ee.copy(ve))},reset:function(){N=!1,Z=null,ee.set(-1,0,0,0)}}}function i(){let N=!1,ve=!1,Z=null,ee=null,Me=null;return{setReversed:function(_e){if(ve!==_e){const Ve=e.get("EXT_clip_control");ve?Ve.clipControlEXT(Ve.LOWER_LEFT_EXT,Ve.ZERO_TO_ONE_EXT):Ve.clipControlEXT(Ve.LOWER_LEFT_EXT,Ve.NEGATIVE_ONE_TO_ONE_EXT);const xt=Me;Me=null,this.setClear(xt)}ve=_e},getReversed:function(){return ve},setTest:function(_e){_e?me(r.DEPTH_TEST):Ne(r.DEPTH_TEST)},setMask:function(_e){Z!==_e&&!N&&(r.depthMask(_e),Z=_e)},setFunc:function(_e){if(ve&&(_e=N0[_e]),ee!==_e){switch(_e){case Ja:r.depthFunc(r.NEVER);break;case Qa:r.depthFunc(r.ALWAYS);break;case $a:r.depthFunc(r.LESS);break;case vn:r.depthFunc(r.LEQUAL);break;case eo:r.depthFunc(r.EQUAL);break;case to:r.depthFunc(r.GEQUAL);break;case io:r.depthFunc(r.GREATER);break;case no:r.depthFunc(r.NOTEQUAL);break;default:r.depthFunc(r.LEQUAL)}ee=_e}},setLocked:function(_e){N=_e},setClear:function(_e){Me!==_e&&(ve&&(_e=1-_e),r.clearDepth(_e),Me=_e)},reset:function(){N=!1,Z=null,ee=null,Me=null,ve=!1}}}function n(){let N=!1,ve=null,Z=null,ee=null,Me=null,_e=null,Ve=null,xt=null,It=null;return{setTest:function(rt){N||(rt?me(r.STENCIL_TEST):Ne(r.STENCIL_TEST))},setMask:function(rt){ve!==rt&&!N&&(r.stencilMask(rt),ve=rt)},setFunc:function(rt,li,Ti){(Z!==rt||ee!==li||Me!==Ti)&&(r.stencilFunc(rt,li,Ti),Z=rt,ee=li,Me=Ti)},setOp:function(rt,li,Ti){(_e!==rt||Ve!==li||xt!==Ti)&&(r.stencilOp(rt,li,Ti),_e=rt,Ve=li,xt=Ti)},setLocked:function(rt){N=rt},setClear:function(rt){It!==rt&&(r.clearStencil(rt),It=rt)},reset:function(){N=!1,ve=null,Z=null,ee=null,Me=null,_e=null,Ve=null,xt=null,It=null}}}const s=new t,a=new i,o=new n,l=new WeakMap,c=new WeakMap;let h={},d={},u=new WeakMap,f=[],g=null,v=!1,m=null,p=null,w=null,M=null,x=null,R=null,E=null,C=new ge(0,0,0),L=0,_=!1,b=null,P=null,D=null,k=null,Y=null;const j=r.getParameter(r.MAX_COMBINED_TEXTURE_IMAGE_UNITS);let X=!1,ie=0;const V=r.getParameter(r.VERSION);V.indexOf("WebGL")!==-1?(ie=parseFloat(/^WebGL (\d)/.exec(V)[1]),X=ie>=1):V.indexOf("OpenGL ES")!==-1&&(ie=parseFloat(/^OpenGL ES (\d)/.exec(V)[1]),X=ie>=2);let he=null,xe={};const be=r.getParameter(r.SCISSOR_BOX),He=r.getParameter(r.VIEWPORT),Je=new tt().fromArray(be),J=new tt().fromArray(He);function ae(N,ve,Z,ee){const Me=new Uint8Array(4),_e=r.createTexture();r.bindTexture(N,_e),r.texParameteri(N,r.TEXTURE_MIN_FILTER,r.NEAREST),r.texParameteri(N,r.TEXTURE_MAG_FILTER,r.NEAREST);for(let Ve=0;Ve<Z;Ve++)N===r.TEXTURE_3D||N===r.TEXTURE_2D_ARRAY?r.texImage3D(ve,0,r.RGBA,1,1,ee,0,r.RGBA,r.UNSIGNED_BYTE,Me):r.texImage2D(ve+Ve,0,r.RGBA,1,1,0,r.RGBA,r.UNSIGNED_BYTE,Me);return _e}const Ce={};Ce[r.TEXTURE_2D]=ae(r.TEXTURE_2D,r.TEXTURE_2D,1),Ce[r.TEXTURE_CUBE_MAP]=ae(r.TEXTURE_CUBE_MAP,r.TEXTURE_CUBE_MAP_POSITIVE_X,6),Ce[r.TEXTURE_2D_ARRAY]=ae(r.TEXTURE_2D_ARRAY,r.TEXTURE_2D_ARRAY,1,1),Ce[r.TEXTURE_3D]=ae(r.TEXTURE_3D,r.TEXTURE_3D,1,1),s.setClear(0,0,0,1),a.setClear(1),o.setClear(0),me(r.DEPTH_TEST),a.setFunc(vn),$(!1),we(Ll),me(r.CULL_FACE),I(Bi);function me(N){h[N]!==!0&&(r.enable(N),h[N]=!0)}function Ne(N){h[N]!==!1&&(r.disable(N),h[N]=!1)}function B(N,ve){return d[N]!==ve?(r.bindFramebuffer(N,ve),d[N]=ve,N===r.DRAW_FRAMEBUFFER&&(d[r.FRAMEBUFFER]=ve),N===r.FRAMEBUFFER&&(d[r.DRAW_FRAMEBUFFER]=ve),!0):!1}function G(N,ve){let Z=f,ee=!1;if(N){Z=u.get(ve),Z===void 0&&(Z=[],u.set(ve,Z));const Me=N.textures;if(Z.length!==Me.length||Z[0]!==r.COLOR_ATTACHMENT0){for(let _e=0,Ve=Me.length;_e<Ve;_e++)Z[_e]=r.COLOR_ATTACHMENT0+_e;Z.length=Me.length,ee=!0}}else Z[0]!==r.BACK&&(Z[0]=r.BACK,ee=!0);ee&&r.drawBuffers(Z)}function re(N){return g!==N?(r.useProgram(N),g=N,!0):!1}const ne={[pn]:r.FUNC_ADD,[ku]:r.FUNC_SUBTRACT,[zu]:r.FUNC_REVERSE_SUBTRACT};ne[Gu]=r.MIN,ne[Hu]=r.MAX;const ce={[Wu]:r.ZERO,[Vu]:r.ONE,[Xu]:r.SRC_COLOR,[Ka]:r.SRC_ALPHA,[Ju]:r.SRC_ALPHA_SATURATE,[Ku]:r.DST_COLOR,[Zu]:r.DST_ALPHA,[Yu]:r.ONE_MINUS_SRC_COLOR,[ja]:r.ONE_MINUS_SRC_ALPHA,[ju]:r.ONE_MINUS_DST_COLOR,[qu]:r.ONE_MINUS_DST_ALPHA,[Qu]:r.CONSTANT_COLOR,[$u]:r.ONE_MINUS_CONSTANT_COLOR,[ed]:r.CONSTANT_ALPHA,[td]:r.ONE_MINUS_CONSTANT_ALPHA};function I(N,ve,Z,ee,Me,_e,Ve,xt,It,rt){if(N===Bi){v===!0&&(Ne(r.BLEND),v=!1);return}if(v===!1&&(me(r.BLEND),v=!0),N!==Ou){if(N!==m||rt!==_){if((p!==pn||x!==pn)&&(r.blendEquation(r.FUNC_ADD),p=pn,x=pn),rt)switch(N){case qn:r.blendFuncSeparate(r.ONE,r.ONE_MINUS_SRC_ALPHA,r.ONE,r.ONE_MINUS_SRC_ALPHA);break;case Qn:r.blendFunc(r.ONE,r.ONE);break;case Pl:r.blendFuncSeparate(r.ZERO,r.ONE_MINUS_SRC_COLOR,r.ZERO,r.ONE);break;case Dl:r.blendFuncSeparate(r.ZERO,r.SRC_COLOR,r.ZERO,r.SRC_ALPHA);break;default:console.error("THREE.WebGLState: Invalid blending: ",N);break}else switch(N){case qn:r.blendFuncSeparate(r.SRC_ALPHA,r.ONE_MINUS_SRC_ALPHA,r.ONE,r.ONE_MINUS_SRC_ALPHA);break;case Qn:r.blendFunc(r.SRC_ALPHA,r.ONE);break;case Pl:r.blendFuncSeparate(r.ZERO,r.ONE_MINUS_SRC_COLOR,r.ZERO,r.ONE);break;case Dl:r.blendFunc(r.ZERO,r.SRC_COLOR);break;default:console.error("THREE.WebGLState: Invalid blending: ",N);break}w=null,M=null,R=null,E=null,C.set(0,0,0),L=0,m=N,_=rt}return}Me=Me||ve,_e=_e||Z,Ve=Ve||ee,(ve!==p||Me!==x)&&(r.blendEquationSeparate(ne[ve],ne[Me]),p=ve,x=Me),(Z!==w||ee!==M||_e!==R||Ve!==E)&&(r.blendFuncSeparate(ce[Z],ce[ee],ce[_e],ce[Ve]),w=Z,M=ee,R=_e,E=Ve),(xt.equals(C)===!1||It!==L)&&(r.blendColor(xt.r,xt.g,xt.b,It),C.copy(xt),L=It),m=N,_=!1}function se(N,ve){N.side===zt?Ne(r.CULL_FACE):me(r.CULL_FACE);let Z=N.side===Ft;ve&&(Z=!Z),$(Z),N.blending===qn&&N.transparent===!1?I(Bi):I(N.blending,N.blendEquation,N.blendSrc,N.blendDst,N.blendEquationAlpha,N.blendSrcAlpha,N.blendDstAlpha,N.blendColor,N.blendAlpha,N.premultipliedAlpha),a.setFunc(N.depthFunc),a.setTest(N.depthTest),a.setMask(N.depthWrite),s.setMask(N.colorWrite);const ee=N.stencilWrite;o.setTest(ee),ee&&(o.setMask(N.stencilWriteMask),o.setFunc(N.stencilFunc,N.stencilRef,N.stencilFuncMask),o.setOp(N.stencilFail,N.stencilZFail,N.stencilZPass)),ke(N.polygonOffset,N.polygonOffsetFactor,N.polygonOffsetUnits),N.alphaToCoverage===!0?me(r.SAMPLE_ALPHA_TO_COVERAGE):Ne(r.SAMPLE_ALPHA_TO_COVERAGE)}function $(N){b!==N&&(N?r.frontFace(r.CW):r.frontFace(r.CCW),b=N)}function we(N){N!==Fu?(me(r.CULL_FACE),N!==P&&(N===Ll?r.cullFace(r.BACK):N===Bu?r.cullFace(r.FRONT):r.cullFace(r.FRONT_AND_BACK))):Ne(r.CULL_FACE),P=N}function ue(N){N!==D&&(X&&r.lineWidth(N),D=N)}function ke(N,ve,Z){N?(me(r.POLYGON_OFFSET_FILL),(k!==ve||Y!==Z)&&(r.polygonOffset(ve,Z),k=ve,Y=Z)):Ne(r.POLYGON_OFFSET_FILL)}function pe(N){N?me(r.SCISSOR_TEST):Ne(r.SCISSOR_TEST)}function A(N){N===void 0&&(N=r.TEXTURE0+j-1),he!==N&&(r.activeTexture(N),he=N)}function S(N,ve,Z){Z===void 0&&(he===null?Z=r.TEXTURE0+j-1:Z=he);let ee=xe[Z];ee===void 0&&(ee={type:void 0,texture:void 0},xe[Z]=ee),(ee.type!==N||ee.texture!==ve)&&(he!==Z&&(r.activeTexture(Z),he=Z),r.bindTexture(N,ve||Ce[N]),ee.type=N,ee.texture=ve)}function O(){const N=xe[he];N!==void 0&&N.type!==void 0&&(r.bindTexture(N.type,null),N.type=void 0,N.texture=void 0)}function q(){try{r.compressedTexImage2D.apply(r,arguments)}catch(N){console.error("THREE.WebGLState:",N)}}function te(){try{r.compressedTexImage3D.apply(r,arguments)}catch(N){console.error("THREE.WebGLState:",N)}}function K(){try{r.texSubImage2D.apply(r,arguments)}catch(N){console.error("THREE.WebGLState:",N)}}function Te(){try{r.texSubImage3D.apply(r,arguments)}catch(N){console.error("THREE.WebGLState:",N)}}function de(){try{r.compressedTexSubImage2D.apply(r,arguments)}catch(N){console.error("THREE.WebGLState:",N)}}function Se(){try{r.compressedTexSubImage3D.apply(r,arguments)}catch(N){console.error("THREE.WebGLState:",N)}}function Ke(){try{r.texStorage2D.apply(r,arguments)}catch(N){console.error("THREE.WebGLState:",N)}}function oe(){try{r.texStorage3D.apply(r,arguments)}catch(N){console.error("THREE.WebGLState:",N)}}function Ae(){try{r.texImage2D.apply(r,arguments)}catch(N){console.error("THREE.WebGLState:",N)}}function Be(){try{r.texImage3D.apply(r,arguments)}catch(N){console.error("THREE.WebGLState:",N)}}function ze(N){Je.equals(N)===!1&&(r.scissor(N.x,N.y,N.z,N.w),Je.copy(N))}function Ee(N){J.equals(N)===!1&&(r.viewport(N.x,N.y,N.z,N.w),J.copy(N))}function Qe(N,ve){let Z=c.get(ve);Z===void 0&&(Z=new WeakMap,c.set(ve,Z));let ee=Z.get(N);ee===void 0&&(ee=r.getUniformBlockIndex(ve,N.name),Z.set(N,ee))}function Ye(N,ve){const ee=c.get(ve).get(N);l.get(ve)!==ee&&(r.uniformBlockBinding(ve,ee,N.__bindingPointIndex),l.set(ve,ee))}function lt(){r.disable(r.BLEND),r.disable(r.CULL_FACE),r.disable(r.DEPTH_TEST),r.disable(r.POLYGON_OFFSET_FILL),r.disable(r.SCISSOR_TEST),r.disable(r.STENCIL_TEST),r.disable(r.SAMPLE_ALPHA_TO_COVERAGE),r.blendEquation(r.FUNC_ADD),r.blendFunc(r.ONE,r.ZERO),r.blendFuncSeparate(r.ONE,r.ZERO,r.ONE,r.ZERO),r.blendColor(0,0,0,0),r.colorMask(!0,!0,!0,!0),r.clearColor(0,0,0,0),r.depthMask(!0),r.depthFunc(r.LESS),a.setReversed(!1),r.clearDepth(1),r.stencilMask(4294967295),r.stencilFunc(r.ALWAYS,0,4294967295),r.stencilOp(r.KEEP,r.KEEP,r.KEEP),r.clearStencil(0),r.cullFace(r.BACK),r.frontFace(r.CCW),r.polygonOffset(0,0),r.activeTexture(r.TEXTURE0),r.bindFramebuffer(r.FRAMEBUFFER,null),r.bindFramebuffer(r.DRAW_FRAMEBUFFER,null),r.bindFramebuffer(r.READ_FRAMEBUFFER,null),r.useProgram(null),r.lineWidth(1),r.scissor(0,0,r.canvas.width,r.canvas.height),r.viewport(0,0,r.canvas.width,r.canvas.height),h={},he=null,xe={},d={},u=new WeakMap,f=[],g=null,v=!1,m=null,p=null,w=null,M=null,x=null,R=null,E=null,C=new ge(0,0,0),L=0,_=!1,b=null,P=null,D=null,k=null,Y=null,Je.set(0,0,r.canvas.width,r.canvas.height),J.set(0,0,r.canvas.width,r.canvas.height),s.reset(),a.reset(),o.reset()}return{buffers:{color:s,depth:a,stencil:o},enable:me,disable:Ne,bindFramebuffer:B,drawBuffers:G,useProgram:re,setBlending:I,setMaterial:se,setFlipSided:$,setCullFace:we,setLineWidth:ue,setPolygonOffset:ke,setScissorTest:pe,activeTexture:A,bindTexture:S,unbindTexture:O,compressedTexImage2D:q,compressedTexImage3D:te,texImage2D:Ae,texImage3D:Be,updateUBOMapping:Qe,uniformBlockBinding:Ye,texStorage2D:Ke,texStorage3D:oe,texSubImage2D:K,texSubImage3D:Te,compressedTexSubImage2D:de,compressedTexSubImage3D:Se,scissor:ze,viewport:Ee,reset:lt}}function Ec(r,e,t,i){const n=F0(i);switch(t){case Ih:return r*e;case Ph:return r*e;case Dh:return r*e*2;case el:return r*e/n.components*n.byteLength;case tl:return r*e/n.components*n.byteLength;case Nh:return r*e*2/n.components*n.byteLength;case il:return r*e*2/n.components*n.byteLength;case Lh:return r*e*3/n.components*n.byteLength;case si:return r*e*4/n.components*n.byteLength;case nl:return r*e*4/n.components*n.byteLength;case Br:case Or:return Math.floor((r+3)/4)*Math.floor((e+3)/4)*8;case kr:case zr:return Math.floor((r+3)/4)*Math.floor((e+3)/4)*16;case oo:case co:return Math.max(r,16)*Math.max(e,8)/4;case ao:case lo:return Math.max(r,8)*Math.max(e,8)/2;case ho:case uo:return Math.floor((r+3)/4)*Math.floor((e+3)/4)*8;case fo:return Math.floor((r+3)/4)*Math.floor((e+3)/4)*16;case po:return Math.floor((r+3)/4)*Math.floor((e+3)/4)*16;case mo:return Math.floor((r+4)/5)*Math.floor((e+3)/4)*16;case go:return Math.floor((r+4)/5)*Math.floor((e+4)/5)*16;case vo:return Math.floor((r+5)/6)*Math.floor((e+4)/5)*16;case xo:return Math.floor((r+5)/6)*Math.floor((e+5)/6)*16;case _o:return Math.floor((r+7)/8)*Math.floor((e+4)/5)*16;case yo:return Math.floor((r+7)/8)*Math.floor((e+5)/6)*16;case Mo:return Math.floor((r+7)/8)*Math.floor((e+7)/8)*16;case wo:return Math.floor((r+9)/10)*Math.floor((e+4)/5)*16;case So:return Math.floor((r+9)/10)*Math.floor((e+5)/6)*16;case bo:return Math.floor((r+9)/10)*Math.floor((e+7)/8)*16;case To:return Math.floor((r+9)/10)*Math.floor((e+9)/10)*16;case Ao:return Math.floor((r+11)/12)*Math.floor((e+9)/10)*16;case Eo:return Math.floor((r+11)/12)*Math.floor((e+11)/12)*16;case Gr:case Co:case Ro:return Math.ceil(r/4)*Math.ceil(e/4)*16;case Uh:case Io:return Math.ceil(r/4)*Math.ceil(e/4)*8;case Lo:case Po:return Math.ceil(r/4)*Math.ceil(e/4)*16}throw new Error(`Unable to determine texture byte length for ${t} format.`)}function F0(r){switch(r){case zi:case Eh:return{byteLength:1,components:1};case zs:case Ch:case ri:return{byteLength:2,components:1};case Qo:case $o:return{byteLength:2,components:4};case xn:case Jo:case pi:return{byteLength:4,components:1};case Rh:return{byteLength:4,components:3}}throw new Error(`Unknown texture type ${r}.`)}function B0(r,e,t,i,n,s,a){const o=e.has("WEBGL_multisampled_render_to_texture")?e.get("WEBGL_multisampled_render_to_texture"):null,l=typeof navigator>"u"?!1:/OculusBrowser/g.test(navigator.userAgent),c=new Q,h=new WeakMap;let d;const u=new WeakMap;let f=!1;try{f=typeof OffscreenCanvas<"u"&&new OffscreenCanvas(1,1).getContext("2d")!==null}catch{}function g(A,S){return f?new OffscreenCanvas(A,S):Ws("canvas")}function v(A,S,O){let q=1;const te=pe(A);if((te.width>O||te.height>O)&&(q=O/Math.max(te.width,te.height)),q<1)if(typeof HTMLImageElement<"u"&&A instanceof HTMLImageElement||typeof HTMLCanvasElement<"u"&&A instanceof HTMLCanvasElement||typeof ImageBitmap<"u"&&A instanceof ImageBitmap||typeof VideoFrame<"u"&&A instanceof VideoFrame){const K=Math.floor(q*te.width),Te=Math.floor(q*te.height);d===void 0&&(d=g(K,Te));const de=S?g(K,Te):d;return de.width=K,de.height=Te,de.getContext("2d").drawImage(A,0,0,K,Te),console.warn("THREE.WebGLRenderer: Texture has been resized from ("+te.width+"x"+te.height+") to ("+K+"x"+Te+")."),de}else return"data"in A&&console.warn("THREE.WebGLRenderer: Image in DataTexture is too big ("+te.width+"x"+te.height+")."),A;return A}function m(A){return A.generateMipmaps}function p(A){r.generateMipmap(A)}function w(A){return A.isWebGLCubeRenderTarget?r.TEXTURE_CUBE_MAP:A.isWebGL3DRenderTarget?r.TEXTURE_3D:A.isWebGLArrayRenderTarget||A.isCompressedArrayTexture?r.TEXTURE_2D_ARRAY:r.TEXTURE_2D}function M(A,S,O,q,te=!1){if(A!==null){if(r[A]!==void 0)return r[A];console.warn("THREE.WebGLRenderer: Attempt to use non-existing WebGL internal format '"+A+"'")}let K=S;if(S===r.RED&&(O===r.FLOAT&&(K=r.R32F),O===r.HALF_FLOAT&&(K=r.R16F),O===r.UNSIGNED_BYTE&&(K=r.R8)),S===r.RED_INTEGER&&(O===r.UNSIGNED_BYTE&&(K=r.R8UI),O===r.UNSIGNED_SHORT&&(K=r.R16UI),O===r.UNSIGNED_INT&&(K=r.R32UI),O===r.BYTE&&(K=r.R8I),O===r.SHORT&&(K=r.R16I),O===r.INT&&(K=r.R32I)),S===r.RG&&(O===r.FLOAT&&(K=r.RG32F),O===r.HALF_FLOAT&&(K=r.RG16F),O===r.UNSIGNED_BYTE&&(K=r.RG8)),S===r.RG_INTEGER&&(O===r.UNSIGNED_BYTE&&(K=r.RG8UI),O===r.UNSIGNED_SHORT&&(K=r.RG16UI),O===r.UNSIGNED_INT&&(K=r.RG32UI),O===r.BYTE&&(K=r.RG8I),O===r.SHORT&&(K=r.RG16I),O===r.INT&&(K=r.RG32I)),S===r.RGB_INTEGER&&(O===r.UNSIGNED_BYTE&&(K=r.RGB8UI),O===r.UNSIGNED_SHORT&&(K=r.RGB16UI),O===r.UNSIGNED_INT&&(K=r.RGB32UI),O===r.BYTE&&(K=r.RGB8I),O===r.SHORT&&(K=r.RGB16I),O===r.INT&&(K=r.RGB32I)),S===r.RGBA_INTEGER&&(O===r.UNSIGNED_BYTE&&(K=r.RGBA8UI),O===r.UNSIGNED_SHORT&&(K=r.RGBA16UI),O===r.UNSIGNED_INT&&(K=r.RGBA32UI),O===r.BYTE&&(K=r.RGBA8I),O===r.SHORT&&(K=r.RGBA16I),O===r.INT&&(K=r.RGBA32I)),S===r.RGB&&O===r.UNSIGNED_INT_5_9_9_9_REV&&(K=r.RGB9_E5),S===r.RGBA){const Te=te?Qr:je.getTransfer(q);O===r.FLOAT&&(K=r.RGBA32F),O===r.HALF_FLOAT&&(K=r.RGBA16F),O===r.UNSIGNED_BYTE&&(K=Te===at?r.SRGB8_ALPHA8:r.RGBA8),O===r.UNSIGNED_SHORT_4_4_4_4&&(K=r.RGBA4),O===r.UNSIGNED_SHORT_5_5_5_1&&(K=r.RGB5_A1)}return(K===r.R16F||K===r.R32F||K===r.RG16F||K===r.RG32F||K===r.RGBA16F||K===r.RGBA32F)&&e.get("EXT_color_buffer_float"),K}function x(A,S){let O;return A?S===null||S===xn||S===ts?O=r.DEPTH24_STENCIL8:S===pi?O=r.DEPTH32F_STENCIL8:S===zs&&(O=r.DEPTH24_STENCIL8,console.warn("DepthTexture: 16 bit depth attachment is not supported with stencil. Using 24-bit attachment.")):S===null||S===xn||S===ts?O=r.DEPTH_COMPONENT24:S===pi?O=r.DEPTH_COMPONENT32F:S===zs&&(O=r.DEPTH_COMPONENT16),O}function R(A,S){return m(A)===!0||A.isFramebufferTexture&&A.minFilter!==Rt&&A.minFilter!==Yt?Math.log2(Math.max(S.width,S.height))+1:A.mipmaps!==void 0&&A.mipmaps.length>0?A.mipmaps.length:A.isCompressedTexture&&Array.isArray(A.image)?S.mipmaps.length:1}function E(A){const S=A.target;S.removeEventListener("dispose",E),L(S),S.isVideoTexture&&h.delete(S)}function C(A){const S=A.target;S.removeEventListener("dispose",C),b(S)}function L(A){const S=i.get(A);if(S.__webglInit===void 0)return;const O=A.source,q=u.get(O);if(q){const te=q[S.__cacheKey];te.usedTimes--,te.usedTimes===0&&_(A),Object.keys(q).length===0&&u.delete(O)}i.remove(A)}function _(A){const S=i.get(A);r.deleteTexture(S.__webglTexture);const O=A.source,q=u.get(O);delete q[S.__cacheKey],a.memory.textures--}function b(A){const S=i.get(A);if(A.depthTexture&&(A.depthTexture.dispose(),i.remove(A.depthTexture)),A.isWebGLCubeRenderTarget)for(let q=0;q<6;q++){if(Array.isArray(S.__webglFramebuffer[q]))for(let te=0;te<S.__webglFramebuffer[q].length;te++)r.deleteFramebuffer(S.__webglFramebuffer[q][te]);else r.deleteFramebuffer(S.__webglFramebuffer[q]);S.__webglDepthbuffer&&r.deleteRenderbuffer(S.__webglDepthbuffer[q])}else{if(Array.isArray(S.__webglFramebuffer))for(let q=0;q<S.__webglFramebuffer.length;q++)r.deleteFramebuffer(S.__webglFramebuffer[q]);else r.deleteFramebuffer(S.__webglFramebuffer);if(S.__webglDepthbuffer&&r.deleteRenderbuffer(S.__webglDepthbuffer),S.__webglMultisampledFramebuffer&&r.deleteFramebuffer(S.__webglMultisampledFramebuffer),S.__webglColorRenderbuffer)for(let q=0;q<S.__webglColorRenderbuffer.length;q++)S.__webglColorRenderbuffer[q]&&r.deleteRenderbuffer(S.__webglColorRenderbuffer[q]);S.__webglDepthRenderbuffer&&r.deleteRenderbuffer(S.__webglDepthRenderbuffer)}const O=A.textures;for(let q=0,te=O.length;q<te;q++){const K=i.get(O[q]);K.__webglTexture&&(r.deleteTexture(K.__webglTexture),a.memory.textures--),i.remove(O[q])}i.remove(A)}let P=0;function D(){P=0}function k(){const A=P;return A>=n.maxTextures&&console.warn("THREE.WebGLTextures: Trying to use "+A+" texture units while this GPU supports only "+n.maxTextures),P+=1,A}function Y(A){const S=[];return S.push(A.wrapS),S.push(A.wrapT),S.push(A.wrapR||0),S.push(A.magFilter),S.push(A.minFilter),S.push(A.anisotropy),S.push(A.internalFormat),S.push(A.format),S.push(A.type),S.push(A.generateMipmaps),S.push(A.premultiplyAlpha),S.push(A.flipY),S.push(A.unpackAlignment),S.push(A.colorSpace),S.join()}function j(A,S){const O=i.get(A);if(A.isVideoTexture&&ue(A),A.isRenderTargetTexture===!1&&A.version>0&&O.__version!==A.version){const q=A.image;if(q===null)console.warn("THREE.WebGLRenderer: Texture marked for update but no image data found.");else if(q.complete===!1)console.warn("THREE.WebGLRenderer: Texture marked for update but image is incomplete");else{J(O,A,S);return}}t.bindTexture(r.TEXTURE_2D,O.__webglTexture,r.TEXTURE0+S)}function X(A,S){const O=i.get(A);if(A.version>0&&O.__version!==A.version){J(O,A,S);return}t.bindTexture(r.TEXTURE_2D_ARRAY,O.__webglTexture,r.TEXTURE0+S)}function ie(A,S){const O=i.get(A);if(A.version>0&&O.__version!==A.version){J(O,A,S);return}t.bindTexture(r.TEXTURE_3D,O.__webglTexture,r.TEXTURE0+S)}function V(A,S){const O=i.get(A);if(A.version>0&&O.__version!==A.version){ae(O,A,S);return}t.bindTexture(r.TEXTURE_CUBE_MAP,O.__webglTexture,r.TEXTURE0+S)}const he={[tn]:r.REPEAT,[Vt]:r.CLAMP_TO_EDGE,[Vr]:r.MIRRORED_REPEAT},xe={[Rt]:r.NEAREST,[Ah]:r.NEAREST_MIPMAP_NEAREST,[Rs]:r.NEAREST_MIPMAP_LINEAR,[Yt]:r.LINEAR,[Fr]:r.LINEAR_MIPMAP_NEAREST,[Ui]:r.LINEAR_MIPMAP_LINEAR},be={[fd]:r.NEVER,[_d]:r.ALWAYS,[pd]:r.LESS,[kh]:r.LEQUAL,[md]:r.EQUAL,[xd]:r.GEQUAL,[gd]:r.GREATER,[vd]:r.NOTEQUAL};function He(A,S){if(S.type===pi&&e.has("OES_texture_float_linear")===!1&&(S.magFilter===Yt||S.magFilter===Fr||S.magFilter===Rs||S.magFilter===Ui||S.minFilter===Yt||S.minFilter===Fr||S.minFilter===Rs||S.minFilter===Ui)&&console.warn("THREE.WebGLRenderer: Unable to use linear filtering with floating point textures. OES_texture_float_linear not supported on this device."),r.texParameteri(A,r.TEXTURE_WRAP_S,he[S.wrapS]),r.texParameteri(A,r.TEXTURE_WRAP_T,he[S.wrapT]),(A===r.TEXTURE_3D||A===r.TEXTURE_2D_ARRAY)&&r.texParameteri(A,r.TEXTURE_WRAP_R,he[S.wrapR]),r.texParameteri(A,r.TEXTURE_MAG_FILTER,xe[S.magFilter]),r.texParameteri(A,r.TEXTURE_MIN_FILTER,xe[S.minFilter]),S.compareFunction&&(r.texParameteri(A,r.TEXTURE_COMPARE_MODE,r.COMPARE_REF_TO_TEXTURE),r.texParameteri(A,r.TEXTURE_COMPARE_FUNC,be[S.compareFunction])),e.has("EXT_texture_filter_anisotropic")===!0){if(S.magFilter===Rt||S.minFilter!==Rs&&S.minFilter!==Ui||S.type===pi&&e.has("OES_texture_float_linear")===!1)return;if(S.anisotropy>1||i.get(S).__currentAnisotropy){const O=e.get("EXT_texture_filter_anisotropic");r.texParameterf(A,O.TEXTURE_MAX_ANISOTROPY_EXT,Math.min(S.anisotropy,n.getMaxAnisotropy())),i.get(S).__currentAnisotropy=S.anisotropy}}}function Je(A,S){let O=!1;A.__webglInit===void 0&&(A.__webglInit=!0,S.addEventListener("dispose",E));const q=S.source;let te=u.get(q);te===void 0&&(te={},u.set(q,te));const K=Y(S);if(K!==A.__cacheKey){te[K]===void 0&&(te[K]={texture:r.createTexture(),usedTimes:0},a.memory.textures++,O=!0),te[K].usedTimes++;const Te=te[A.__cacheKey];Te!==void 0&&(te[A.__cacheKey].usedTimes--,Te.usedTimes===0&&_(S)),A.__cacheKey=K,A.__webglTexture=te[K].texture}return O}function J(A,S,O){let q=r.TEXTURE_2D;(S.isDataArrayTexture||S.isCompressedArrayTexture)&&(q=r.TEXTURE_2D_ARRAY),S.isData3DTexture&&(q=r.TEXTURE_3D);const te=Je(A,S),K=S.source;t.bindTexture(q,A.__webglTexture,r.TEXTURE0+O);const Te=i.get(K);if(K.version!==Te.__version||te===!0){t.activeTexture(r.TEXTURE0+O);const de=je.getPrimaries(je.workingColorSpace),Se=S.colorSpace===Ji?null:je.getPrimaries(S.colorSpace),Ke=S.colorSpace===Ji||de===Se?r.NONE:r.BROWSER_DEFAULT_WEBGL;r.pixelStorei(r.UNPACK_FLIP_Y_WEBGL,S.flipY),r.pixelStorei(r.UNPACK_PREMULTIPLY_ALPHA_WEBGL,S.premultiplyAlpha),r.pixelStorei(r.UNPACK_ALIGNMENT,S.unpackAlignment),r.pixelStorei(r.UNPACK_COLORSPACE_CONVERSION_WEBGL,Ke);let oe=v(S.image,!1,n.maxTextureSize);oe=ke(S,oe);const Ae=s.convert(S.format,S.colorSpace),Be=s.convert(S.type);let ze=M(S.internalFormat,Ae,Be,S.colorSpace,S.isVideoTexture);He(q,S);let Ee;const Qe=S.mipmaps,Ye=S.isVideoTexture!==!0,lt=Te.__version===void 0||te===!0,N=K.dataReady,ve=R(S,oe);if(S.isDepthTexture)ze=x(S.format===is,S.type),lt&&(Ye?t.texStorage2D(r.TEXTURE_2D,1,ze,oe.width,oe.height):t.texImage2D(r.TEXTURE_2D,0,ze,oe.width,oe.height,0,Ae,Be,null));else if(S.isDataTexture)if(Qe.length>0){Ye&&lt&&t.texStorage2D(r.TEXTURE_2D,ve,ze,Qe[0].width,Qe[0].height);for(let Z=0,ee=Qe.length;Z<ee;Z++)Ee=Qe[Z],Ye?N&&t.texSubImage2D(r.TEXTURE_2D,Z,0,0,Ee.width,Ee.height,Ae,Be,Ee.data):t.texImage2D(r.TEXTURE_2D,Z,ze,Ee.width,Ee.height,0,Ae,Be,Ee.data);S.generateMipmaps=!1}else Ye?(lt&&t.texStorage2D(r.TEXTURE_2D,ve,ze,oe.width,oe.height),N&&t.texSubImage2D(r.TEXTURE_2D,0,0,0,oe.width,oe.height,Ae,Be,oe.data)):t.texImage2D(r.TEXTURE_2D,0,ze,oe.width,oe.height,0,Ae,Be,oe.data);else if(S.isCompressedTexture)if(S.isCompressedArrayTexture){Ye&&lt&&t.texStorage3D(r.TEXTURE_2D_ARRAY,ve,ze,Qe[0].width,Qe[0].height,oe.depth);for(let Z=0,ee=Qe.length;Z<ee;Z++)if(Ee=Qe[Z],S.format!==si)if(Ae!==null)if(Ye){if(N)if(S.layerUpdates.size>0){const Me=Ec(Ee.width,Ee.height,S.format,S.type);for(const _e of S.layerUpdates){const Ve=Ee.data.subarray(_e*Me/Ee.data.BYTES_PER_ELEMENT,(_e+1)*Me/Ee.data.BYTES_PER_ELEMENT);t.compressedTexSubImage3D(r.TEXTURE_2D_ARRAY,Z,0,0,_e,Ee.width,Ee.height,1,Ae,Ve)}S.clearLayerUpdates()}else t.compressedTexSubImage3D(r.TEXTURE_2D_ARRAY,Z,0,0,0,Ee.width,Ee.height,oe.depth,Ae,Ee.data)}else t.compressedTexImage3D(r.TEXTURE_2D_ARRAY,Z,ze,Ee.width,Ee.height,oe.depth,0,Ee.data,0,0);else console.warn("THREE.WebGLRenderer: Attempt to load unsupported compressed texture format in .uploadTexture()");else Ye?N&&t.texSubImage3D(r.TEXTURE_2D_ARRAY,Z,0,0,0,Ee.width,Ee.height,oe.depth,Ae,Be,Ee.data):t.texImage3D(r.TEXTURE_2D_ARRAY,Z,ze,Ee.width,Ee.height,oe.depth,0,Ae,Be,Ee.data)}else{Ye&&lt&&t.texStorage2D(r.TEXTURE_2D,ve,ze,Qe[0].width,Qe[0].height);for(let Z=0,ee=Qe.length;Z<ee;Z++)Ee=Qe[Z],S.format!==si?Ae!==null?Ye?N&&t.compressedTexSubImage2D(r.TEXTURE_2D,Z,0,0,Ee.width,Ee.height,Ae,Ee.data):t.compressedTexImage2D(r.TEXTURE_2D,Z,ze,Ee.width,Ee.height,0,Ee.data):console.warn("THREE.WebGLRenderer: Attempt to load unsupported compressed texture format in .uploadTexture()"):Ye?N&&t.texSubImage2D(r.TEXTURE_2D,Z,0,0,Ee.width,Ee.height,Ae,Be,Ee.data):t.texImage2D(r.TEXTURE_2D,Z,ze,Ee.width,Ee.height,0,Ae,Be,Ee.data)}else if(S.isDataArrayTexture)if(Ye){if(lt&&t.texStorage3D(r.TEXTURE_2D_ARRAY,ve,ze,oe.width,oe.height,oe.depth),N)if(S.layerUpdates.size>0){const Z=Ec(oe.width,oe.height,S.format,S.type);for(const ee of S.layerUpdates){const Me=oe.data.subarray(ee*Z/oe.data.BYTES_PER_ELEMENT,(ee+1)*Z/oe.data.BYTES_PER_ELEMENT);t.texSubImage3D(r.TEXTURE_2D_ARRAY,0,0,0,ee,oe.width,oe.height,1,Ae,Be,Me)}S.clearLayerUpdates()}else t.texSubImage3D(r.TEXTURE_2D_ARRAY,0,0,0,0,oe.width,oe.height,oe.depth,Ae,Be,oe.data)}else t.texImage3D(r.TEXTURE_2D_ARRAY,0,ze,oe.width,oe.height,oe.depth,0,Ae,Be,oe.data);else if(S.isData3DTexture)Ye?(lt&&t.texStorage3D(r.TEXTURE_3D,ve,ze,oe.width,oe.height,oe.depth),N&&t.texSubImage3D(r.TEXTURE_3D,0,0,0,0,oe.width,oe.height,oe.depth,Ae,Be,oe.data)):t.texImage3D(r.TEXTURE_3D,0,ze,oe.width,oe.height,oe.depth,0,Ae,Be,oe.data);else if(S.isFramebufferTexture){if(lt)if(Ye)t.texStorage2D(r.TEXTURE_2D,ve,ze,oe.width,oe.height);else{let Z=oe.width,ee=oe.height;for(let Me=0;Me<ve;Me++)t.texImage2D(r.TEXTURE_2D,Me,ze,Z,ee,0,Ae,Be,null),Z>>=1,ee>>=1}}else if(Qe.length>0){if(Ye&&lt){const Z=pe(Qe[0]);t.texStorage2D(r.TEXTURE_2D,ve,ze,Z.width,Z.height)}for(let Z=0,ee=Qe.length;Z<ee;Z++)Ee=Qe[Z],Ye?N&&t.texSubImage2D(r.TEXTURE_2D,Z,0,0,Ae,Be,Ee):t.texImage2D(r.TEXTURE_2D,Z,ze,Ae,Be,Ee);S.generateMipmaps=!1}else if(Ye){if(lt){const Z=pe(oe);t.texStorage2D(r.TEXTURE_2D,ve,ze,Z.width,Z.height)}N&&t.texSubImage2D(r.TEXTURE_2D,0,0,0,Ae,Be,oe)}else t.texImage2D(r.TEXTURE_2D,0,ze,Ae,Be,oe);m(S)&&p(q),Te.__version=K.version,S.onUpdate&&S.onUpdate(S)}A.__version=S.version}function ae(A,S,O){if(S.image.length!==6)return;const q=Je(A,S),te=S.source;t.bindTexture(r.TEXTURE_CUBE_MAP,A.__webglTexture,r.TEXTURE0+O);const K=i.get(te);if(te.version!==K.__version||q===!0){t.activeTexture(r.TEXTURE0+O);const Te=je.getPrimaries(je.workingColorSpace),de=S.colorSpace===Ji?null:je.getPrimaries(S.colorSpace),Se=S.colorSpace===Ji||Te===de?r.NONE:r.BROWSER_DEFAULT_WEBGL;r.pixelStorei(r.UNPACK_FLIP_Y_WEBGL,S.flipY),r.pixelStorei(r.UNPACK_PREMULTIPLY_ALPHA_WEBGL,S.premultiplyAlpha),r.pixelStorei(r.UNPACK_ALIGNMENT,S.unpackAlignment),r.pixelStorei(r.UNPACK_COLORSPACE_CONVERSION_WEBGL,Se);const Ke=S.isCompressedTexture||S.image[0].isCompressedTexture,oe=S.image[0]&&S.image[0].isDataTexture,Ae=[];for(let ee=0;ee<6;ee++)!Ke&&!oe?Ae[ee]=v(S.image[ee],!0,n.maxCubemapSize):Ae[ee]=oe?S.image[ee].image:S.image[ee],Ae[ee]=ke(S,Ae[ee]);const Be=Ae[0],ze=s.convert(S.format,S.colorSpace),Ee=s.convert(S.type),Qe=M(S.internalFormat,ze,Ee,S.colorSpace),Ye=S.isVideoTexture!==!0,lt=K.__version===void 0||q===!0,N=te.dataReady;let ve=R(S,Be);He(r.TEXTURE_CUBE_MAP,S);let Z;if(Ke){Ye&&lt&&t.texStorage2D(r.TEXTURE_CUBE_MAP,ve,Qe,Be.width,Be.height);for(let ee=0;ee<6;ee++){Z=Ae[ee].mipmaps;for(let Me=0;Me<Z.length;Me++){const _e=Z[Me];S.format!==si?ze!==null?Ye?N&&t.compressedTexSubImage2D(r.TEXTURE_CUBE_MAP_POSITIVE_X+ee,Me,0,0,_e.width,_e.height,ze,_e.data):t.compressedTexImage2D(r.TEXTURE_CUBE_MAP_POSITIVE_X+ee,Me,Qe,_e.width,_e.height,0,_e.data):console.warn("THREE.WebGLRenderer: Attempt to load unsupported compressed texture format in .setTextureCube()"):Ye?N&&t.texSubImage2D(r.TEXTURE_CUBE_MAP_POSITIVE_X+ee,Me,0,0,_e.width,_e.height,ze,Ee,_e.data):t.texImage2D(r.TEXTURE_CUBE_MAP_POSITIVE_X+ee,Me,Qe,_e.width,_e.height,0,ze,Ee,_e.data)}}}else{if(Z=S.mipmaps,Ye&&lt){Z.length>0&&ve++;const ee=pe(Ae[0]);t.texStorage2D(r.TEXTURE_CUBE_MAP,ve,Qe,ee.width,ee.height)}for(let ee=0;ee<6;ee++)if(oe){Ye?N&&t.texSubImage2D(r.TEXTURE_CUBE_MAP_POSITIVE_X+ee,0,0,0,Ae[ee].width,Ae[ee].height,ze,Ee,Ae[ee].data):t.texImage2D(r.TEXTURE_CUBE_MAP_POSITIVE_X+ee,0,Qe,Ae[ee].width,Ae[ee].height,0,ze,Ee,Ae[ee].data);for(let Me=0;Me<Z.length;Me++){const Ve=Z[Me].image[ee].image;Ye?N&&t.texSubImage2D(r.TEXTURE_CUBE_MAP_POSITIVE_X+ee,Me+1,0,0,Ve.width,Ve.height,ze,Ee,Ve.data):t.texImage2D(r.TEXTURE_CUBE_MAP_POSITIVE_X+ee,Me+1,Qe,Ve.width,Ve.height,0,ze,Ee,Ve.data)}}else{Ye?N&&t.texSubImage2D(r.TEXTURE_CUBE_MAP_POSITIVE_X+ee,0,0,0,ze,Ee,Ae[ee]):t.texImage2D(r.TEXTURE_CUBE_MAP_POSITIVE_X+ee,0,Qe,ze,Ee,Ae[ee]);for(let Me=0;Me<Z.length;Me++){const _e=Z[Me];Ye?N&&t.texSubImage2D(r.TEXTURE_CUBE_MAP_POSITIVE_X+ee,Me+1,0,0,ze,Ee,_e.image[ee]):t.texImage2D(r.TEXTURE_CUBE_MAP_POSITIVE_X+ee,Me+1,Qe,ze,Ee,_e.image[ee])}}}m(S)&&p(r.TEXTURE_CUBE_MAP),K.__version=te.version,S.onUpdate&&S.onUpdate(S)}A.__version=S.version}function Ce(A,S,O,q,te,K){const Te=s.convert(O.format,O.colorSpace),de=s.convert(O.type),Se=M(O.internalFormat,Te,de,O.colorSpace),Ke=i.get(S),oe=i.get(O);if(oe.__renderTarget=S,!Ke.__hasExternalTextures){const Ae=Math.max(1,S.width>>K),Be=Math.max(1,S.height>>K);te===r.TEXTURE_3D||te===r.TEXTURE_2D_ARRAY?t.texImage3D(te,K,Se,Ae,Be,S.depth,0,Te,de,null):t.texImage2D(te,K,Se,Ae,Be,0,Te,de,null)}t.bindFramebuffer(r.FRAMEBUFFER,A),we(S)?o.framebufferTexture2DMultisampleEXT(r.FRAMEBUFFER,q,te,oe.__webglTexture,0,$(S)):(te===r.TEXTURE_2D||te>=r.TEXTURE_CUBE_MAP_POSITIVE_X&&te<=r.TEXTURE_CUBE_MAP_NEGATIVE_Z)&&r.framebufferTexture2D(r.FRAMEBUFFER,q,te,oe.__webglTexture,K),t.bindFramebuffer(r.FRAMEBUFFER,null)}function me(A,S,O){if(r.bindRenderbuffer(r.RENDERBUFFER,A),S.depthBuffer){const q=S.depthTexture,te=q&&q.isDepthTexture?q.type:null,K=x(S.stencilBuffer,te),Te=S.stencilBuffer?r.DEPTH_STENCIL_ATTACHMENT:r.DEPTH_ATTACHMENT,de=$(S);we(S)?o.renderbufferStorageMultisampleEXT(r.RENDERBUFFER,de,K,S.width,S.height):O?r.renderbufferStorageMultisample(r.RENDERBUFFER,de,K,S.width,S.height):r.renderbufferStorage(r.RENDERBUFFER,K,S.width,S.height),r.framebufferRenderbuffer(r.FRAMEBUFFER,Te,r.RENDERBUFFER,A)}else{const q=S.textures;for(let te=0;te<q.length;te++){const K=q[te],Te=s.convert(K.format,K.colorSpace),de=s.convert(K.type),Se=M(K.internalFormat,Te,de,K.colorSpace),Ke=$(S);O&&we(S)===!1?r.renderbufferStorageMultisample(r.RENDERBUFFER,Ke,Se,S.width,S.height):we(S)?o.renderbufferStorageMultisampleEXT(r.RENDERBUFFER,Ke,Se,S.width,S.height):r.renderbufferStorage(r.RENDERBUFFER,Se,S.width,S.height)}}r.bindRenderbuffer(r.RENDERBUFFER,null)}function Ne(A,S){if(S&&S.isWebGLCubeRenderTarget)throw new Error("Depth Texture with cube render targets is not supported");if(t.bindFramebuffer(r.FRAMEBUFFER,A),!(S.depthTexture&&S.depthTexture.isDepthTexture))throw new Error("renderTarget.depthTexture must be an instance of THREE.DepthTexture");const q=i.get(S.depthTexture);q.__renderTarget=S,(!q.__webglTexture||S.depthTexture.image.width!==S.width||S.depthTexture.image.height!==S.height)&&(S.depthTexture.image.width=S.width,S.depthTexture.image.height=S.height,S.depthTexture.needsUpdate=!0),j(S.depthTexture,0);const te=q.__webglTexture,K=$(S);if(S.depthTexture.format===Kn)we(S)?o.framebufferTexture2DMultisampleEXT(r.FRAMEBUFFER,r.DEPTH_ATTACHMENT,r.TEXTURE_2D,te,0,K):r.framebufferTexture2D(r.FRAMEBUFFER,r.DEPTH_ATTACHMENT,r.TEXTURE_2D,te,0);else if(S.depthTexture.format===is)we(S)?o.framebufferTexture2DMultisampleEXT(r.FRAMEBUFFER,r.DEPTH_STENCIL_ATTACHMENT,r.TEXTURE_2D,te,0,K):r.framebufferTexture2D(r.FRAMEBUFFER,r.DEPTH_STENCIL_ATTACHMENT,r.TEXTURE_2D,te,0);else throw new Error("Unknown depthTexture format")}function B(A){const S=i.get(A),O=A.isWebGLCubeRenderTarget===!0;if(S.__boundDepthTexture!==A.depthTexture){const q=A.depthTexture;if(S.__depthDisposeCallback&&S.__depthDisposeCallback(),q){const te=()=>{delete S.__boundDepthTexture,delete S.__depthDisposeCallback,q.removeEventListener("dispose",te)};q.addEventListener("dispose",te),S.__depthDisposeCallback=te}S.__boundDepthTexture=q}if(A.depthTexture&&!S.__autoAllocateDepthBuffer){if(O)throw new Error("target.depthTexture not supported in Cube render targets");Ne(S.__webglFramebuffer,A)}else if(O){S.__webglDepthbuffer=[];for(let q=0;q<6;q++)if(t.bindFramebuffer(r.FRAMEBUFFER,S.__webglFramebuffer[q]),S.__webglDepthbuffer[q]===void 0)S.__webglDepthbuffer[q]=r.createRenderbuffer(),me(S.__webglDepthbuffer[q],A,!1);else{const te=A.stencilBuffer?r.DEPTH_STENCIL_ATTACHMENT:r.DEPTH_ATTACHMENT,K=S.__webglDepthbuffer[q];r.bindRenderbuffer(r.RENDERBUFFER,K),r.framebufferRenderbuffer(r.FRAMEBUFFER,te,r.RENDERBUFFER,K)}}else if(t.bindFramebuffer(r.FRAMEBUFFER,S.__webglFramebuffer),S.__webglDepthbuffer===void 0)S.__webglDepthbuffer=r.createRenderbuffer(),me(S.__webglDepthbuffer,A,!1);else{const q=A.stencilBuffer?r.DEPTH_STENCIL_ATTACHMENT:r.DEPTH_ATTACHMENT,te=S.__webglDepthbuffer;r.bindRenderbuffer(r.RENDERBUFFER,te),r.framebufferRenderbuffer(r.FRAMEBUFFER,q,r.RENDERBUFFER,te)}t.bindFramebuffer(r.FRAMEBUFFER,null)}function G(A,S,O){const q=i.get(A);S!==void 0&&Ce(q.__webglFramebuffer,A,A.texture,r.COLOR_ATTACHMENT0,r.TEXTURE_2D,0),O!==void 0&&B(A)}function re(A){const S=A.texture,O=i.get(A),q=i.get(S);A.addEventListener("dispose",C);const te=A.textures,K=A.isWebGLCubeRenderTarget===!0,Te=te.length>1;if(Te||(q.__webglTexture===void 0&&(q.__webglTexture=r.createTexture()),q.__version=S.version,a.memory.textures++),K){O.__webglFramebuffer=[];for(let de=0;de<6;de++)if(S.mipmaps&&S.mipmaps.length>0){O.__webglFramebuffer[de]=[];for(let Se=0;Se<S.mipmaps.length;Se++)O.__webglFramebuffer[de][Se]=r.createFramebuffer()}else O.__webglFramebuffer[de]=r.createFramebuffer()}else{if(S.mipmaps&&S.mipmaps.length>0){O.__webglFramebuffer=[];for(let de=0;de<S.mipmaps.length;de++)O.__webglFramebuffer[de]=r.createFramebuffer()}else O.__webglFramebuffer=r.createFramebuffer();if(Te)for(let de=0,Se=te.length;de<Se;de++){const Ke=i.get(te[de]);Ke.__webglTexture===void 0&&(Ke.__webglTexture=r.createTexture(),a.memory.textures++)}if(A.samples>0&&we(A)===!1){O.__webglMultisampledFramebuffer=r.createFramebuffer(),O.__webglColorRenderbuffer=[],t.bindFramebuffer(r.FRAMEBUFFER,O.__webglMultisampledFramebuffer);for(let de=0;de<te.length;de++){const Se=te[de];O.__webglColorRenderbuffer[de]=r.createRenderbuffer(),r.bindRenderbuffer(r.RENDERBUFFER,O.__webglColorRenderbuffer[de]);const Ke=s.convert(Se.format,Se.colorSpace),oe=s.convert(Se.type),Ae=M(Se.internalFormat,Ke,oe,Se.colorSpace,A.isXRRenderTarget===!0),Be=$(A);r.renderbufferStorageMultisample(r.RENDERBUFFER,Be,Ae,A.width,A.height),r.framebufferRenderbuffer(r.FRAMEBUFFER,r.COLOR_ATTACHMENT0+de,r.RENDERBUFFER,O.__webglColorRenderbuffer[de])}r.bindRenderbuffer(r.RENDERBUFFER,null),A.depthBuffer&&(O.__webglDepthRenderbuffer=r.createRenderbuffer(),me(O.__webglDepthRenderbuffer,A,!0)),t.bindFramebuffer(r.FRAMEBUFFER,null)}}if(K){t.bindTexture(r.TEXTURE_CUBE_MAP,q.__webglTexture),He(r.TEXTURE_CUBE_MAP,S);for(let de=0;de<6;de++)if(S.mipmaps&&S.mipmaps.length>0)for(let Se=0;Se<S.mipmaps.length;Se++)Ce(O.__webglFramebuffer[de][Se],A,S,r.COLOR_ATTACHMENT0,r.TEXTURE_CUBE_MAP_POSITIVE_X+de,Se);else Ce(O.__webglFramebuffer[de],A,S,r.COLOR_ATTACHMENT0,r.TEXTURE_CUBE_MAP_POSITIVE_X+de,0);m(S)&&p(r.TEXTURE_CUBE_MAP),t.unbindTexture()}else if(Te){for(let de=0,Se=te.length;de<Se;de++){const Ke=te[de],oe=i.get(Ke);t.bindTexture(r.TEXTURE_2D,oe.__webglTexture),He(r.TEXTURE_2D,Ke),Ce(O.__webglFramebuffer,A,Ke,r.COLOR_ATTACHMENT0+de,r.TEXTURE_2D,0),m(Ke)&&p(r.TEXTURE_2D)}t.unbindTexture()}else{let de=r.TEXTURE_2D;if((A.isWebGL3DRenderTarget||A.isWebGLArrayRenderTarget)&&(de=A.isWebGL3DRenderTarget?r.TEXTURE_3D:r.TEXTURE_2D_ARRAY),t.bindTexture(de,q.__webglTexture),He(de,S),S.mipmaps&&S.mipmaps.length>0)for(let Se=0;Se<S.mipmaps.length;Se++)Ce(O.__webglFramebuffer[Se],A,S,r.COLOR_ATTACHMENT0,de,Se);else Ce(O.__webglFramebuffer,A,S,r.COLOR_ATTACHMENT0,de,0);m(S)&&p(de),t.unbindTexture()}A.depthBuffer&&B(A)}function ne(A){const S=A.textures;for(let O=0,q=S.length;O<q;O++){const te=S[O];if(m(te)){const K=w(A),Te=i.get(te).__webglTexture;t.bindTexture(K,Te),p(K),t.unbindTexture()}}}const ce=[],I=[];function se(A){if(A.samples>0){if(we(A)===!1){const S=A.textures,O=A.width,q=A.height;let te=r.COLOR_BUFFER_BIT;const K=A.stencilBuffer?r.DEPTH_STENCIL_ATTACHMENT:r.DEPTH_ATTACHMENT,Te=i.get(A),de=S.length>1;if(de)for(let Se=0;Se<S.length;Se++)t.bindFramebuffer(r.FRAMEBUFFER,Te.__webglMultisampledFramebuffer),r.framebufferRenderbuffer(r.FRAMEBUFFER,r.COLOR_ATTACHMENT0+Se,r.RENDERBUFFER,null),t.bindFramebuffer(r.FRAMEBUFFER,Te.__webglFramebuffer),r.framebufferTexture2D(r.DRAW_FRAMEBUFFER,r.COLOR_ATTACHMENT0+Se,r.TEXTURE_2D,null,0);t.bindFramebuffer(r.READ_FRAMEBUFFER,Te.__webglMultisampledFramebuffer),t.bindFramebuffer(r.DRAW_FRAMEBUFFER,Te.__webglFramebuffer);for(let Se=0;Se<S.length;Se++){if(A.resolveDepthBuffer&&(A.depthBuffer&&(te|=r.DEPTH_BUFFER_BIT),A.stencilBuffer&&A.resolveStencilBuffer&&(te|=r.STENCIL_BUFFER_BIT)),de){r.framebufferRenderbuffer(r.READ_FRAMEBUFFER,r.COLOR_ATTACHMENT0,r.RENDERBUFFER,Te.__webglColorRenderbuffer[Se]);const Ke=i.get(S[Se]).__webglTexture;r.framebufferTexture2D(r.DRAW_FRAMEBUFFER,r.COLOR_ATTACHMENT0,r.TEXTURE_2D,Ke,0)}r.blitFramebuffer(0,0,O,q,0,0,O,q,te,r.NEAREST),l===!0&&(ce.length=0,I.length=0,ce.push(r.COLOR_ATTACHMENT0+Se),A.depthBuffer&&A.resolveDepthBuffer===!1&&(ce.push(K),I.push(K),r.invalidateFramebuffer(r.DRAW_FRAMEBUFFER,I)),r.invalidateFramebuffer(r.READ_FRAMEBUFFER,ce))}if(t.bindFramebuffer(r.READ_FRAMEBUFFER,null),t.bindFramebuffer(r.DRAW_FRAMEBUFFER,null),de)for(let Se=0;Se<S.length;Se++){t.bindFramebuffer(r.FRAMEBUFFER,Te.__webglMultisampledFramebuffer),r.framebufferRenderbuffer(r.FRAMEBUFFER,r.COLOR_ATTACHMENT0+Se,r.RENDERBUFFER,Te.__webglColorRenderbuffer[Se]);const Ke=i.get(S[Se]).__webglTexture;t.bindFramebuffer(r.FRAMEBUFFER,Te.__webglFramebuffer),r.framebufferTexture2D(r.DRAW_FRAMEBUFFER,r.COLOR_ATTACHMENT0+Se,r.TEXTURE_2D,Ke,0)}t.bindFramebuffer(r.DRAW_FRAMEBUFFER,Te.__webglMultisampledFramebuffer)}else if(A.depthBuffer&&A.resolveDepthBuffer===!1&&l){const S=A.stencilBuffer?r.DEPTH_STENCIL_ATTACHMENT:r.DEPTH_ATTACHMENT;r.invalidateFramebuffer(r.DRAW_FRAMEBUFFER,[S])}}}function $(A){return Math.min(n.maxSamples,A.samples)}function we(A){const S=i.get(A);return A.samples>0&&e.has("WEBGL_multisampled_render_to_texture")===!0&&S.__useRenderToTexture!==!1}function ue(A){const S=a.render.frame;h.get(A)!==S&&(h.set(A,S),A.update())}function ke(A,S){const O=A.colorSpace,q=A.format,te=A.type;return A.isCompressedTexture===!0||A.isVideoTexture===!0||O!==Gt&&O!==Ji&&(je.getTransfer(O)===at?(q!==si||te!==zi)&&console.warn("THREE.WebGLTextures: sRGB encoded textures have to use RGBAFormat and UnsignedByteType."):console.error("THREE.WebGLTextures: Unsupported texture color space:",O)),S}function pe(A){return typeof HTMLImageElement<"u"&&A instanceof HTMLImageElement?(c.width=A.naturalWidth||A.width,c.height=A.naturalHeight||A.height):typeof VideoFrame<"u"&&A instanceof VideoFrame?(c.width=A.displayWidth,c.height=A.displayHeight):(c.width=A.width,c.height=A.height),c}this.allocateTextureUnit=k,this.resetTextureUnits=D,this.setTexture2D=j,this.setTexture2DArray=X,this.setTexture3D=ie,this.setTextureCube=V,this.rebindTextures=G,this.setupRenderTarget=re,this.updateRenderTargetMipmap=ne,this.updateMultisampleRenderTarget=se,this.setupDepthRenderbuffer=B,this.setupFrameBufferTexture=Ce,this.useMultisampledRTT=we}function O0(r,e){function t(i,n=Ji){let s;const a=je.getTransfer(n);if(i===zi)return r.UNSIGNED_BYTE;if(i===Qo)return r.UNSIGNED_SHORT_4_4_4_4;if(i===$o)return r.UNSIGNED_SHORT_5_5_5_1;if(i===Rh)return r.UNSIGNED_INT_5_9_9_9_REV;if(i===Eh)return r.BYTE;if(i===Ch)return r.SHORT;if(i===zs)return r.UNSIGNED_SHORT;if(i===Jo)return r.INT;if(i===xn)return r.UNSIGNED_INT;if(i===pi)return r.FLOAT;if(i===ri)return r.HALF_FLOAT;if(i===Ih)return r.ALPHA;if(i===Lh)return r.RGB;if(i===si)return r.RGBA;if(i===Ph)return r.LUMINANCE;if(i===Dh)return r.LUMINANCE_ALPHA;if(i===Kn)return r.DEPTH_COMPONENT;if(i===is)return r.DEPTH_STENCIL;if(i===el)return r.RED;if(i===tl)return r.RED_INTEGER;if(i===Nh)return r.RG;if(i===il)return r.RG_INTEGER;if(i===nl)return r.RGBA_INTEGER;if(i===Br||i===Or||i===kr||i===zr)if(a===at)if(s=e.get("WEBGL_compressed_texture_s3tc_srgb"),s!==null){if(i===Br)return s.COMPRESSED_SRGB_S3TC_DXT1_EXT;if(i===Or)return s.COMPRESSED_SRGB_ALPHA_S3TC_DXT1_EXT;if(i===kr)return s.COMPRESSED_SRGB_ALPHA_S3TC_DXT3_EXT;if(i===zr)return s.COMPRESSED_SRGB_ALPHA_S3TC_DXT5_EXT}else return null;else if(s=e.get("WEBGL_compressed_texture_s3tc"),s!==null){if(i===Br)return s.COMPRESSED_RGB_S3TC_DXT1_EXT;if(i===Or)return s.COMPRESSED_RGBA_S3TC_DXT1_EXT;if(i===kr)return s.COMPRESSED_RGBA_S3TC_DXT3_EXT;if(i===zr)return s.COMPRESSED_RGBA_S3TC_DXT5_EXT}else return null;if(i===ao||i===oo||i===lo||i===co)if(s=e.get("WEBGL_compressed_texture_pvrtc"),s!==null){if(i===ao)return s.COMPRESSED_RGB_PVRTC_4BPPV1_IMG;if(i===oo)return s.COMPRESSED_RGB_PVRTC_2BPPV1_IMG;if(i===lo)return s.COMPRESSED_RGBA_PVRTC_4BPPV1_IMG;if(i===co)return s.COMPRESSED_RGBA_PVRTC_2BPPV1_IMG}else return null;if(i===ho||i===uo||i===fo)if(s=e.get("WEBGL_compressed_texture_etc"),s!==null){if(i===ho||i===uo)return a===at?s.COMPRESSED_SRGB8_ETC2:s.COMPRESSED_RGB8_ETC2;if(i===fo)return a===at?s.COMPRESSED_SRGB8_ALPHA8_ETC2_EAC:s.COMPRESSED_RGBA8_ETC2_EAC}else return null;if(i===po||i===mo||i===go||i===vo||i===xo||i===_o||i===yo||i===Mo||i===wo||i===So||i===bo||i===To||i===Ao||i===Eo)if(s=e.get("WEBGL_compressed_texture_astc"),s!==null){if(i===po)return a===at?s.COMPRESSED_SRGB8_ALPHA8_ASTC_4x4_KHR:s.COMPRESSED_RGBA_ASTC_4x4_KHR;if(i===mo)return a===at?s.COMPRESSED_SRGB8_ALPHA8_ASTC_5x4_KHR:s.COMPRESSED_RGBA_ASTC_5x4_KHR;if(i===go)return a===at?s.COMPRESSED_SRGB8_ALPHA8_ASTC_5x5_KHR:s.COMPRESSED_RGBA_ASTC_5x5_KHR;if(i===vo)return a===at?s.COMPRESSED_SRGB8_ALPHA8_ASTC_6x5_KHR:s.COMPRESSED_RGBA_ASTC_6x5_KHR;if(i===xo)return a===at?s.COMPRESSED_SRGB8_ALPHA8_ASTC_6x6_KHR:s.COMPRESSED_RGBA_ASTC_6x6_KHR;if(i===_o)return a===at?s.COMPRESSED_SRGB8_ALPHA8_ASTC_8x5_KHR:s.COMPRESSED_RGBA_ASTC_8x5_KHR;if(i===yo)return a===at?s.COMPRESSED_SRGB8_ALPHA8_ASTC_8x6_KHR:s.COMPRESSED_RGBA_ASTC_8x6_KHR;if(i===Mo)return a===at?s.COMPRESSED_SRGB8_ALPHA8_ASTC_8x8_KHR:s.COMPRESSED_RGBA_ASTC_8x8_KHR;if(i===wo)return a===at?s.COMPRESSED_SRGB8_ALPHA8_ASTC_10x5_KHR:s.COMPRESSED_RGBA_ASTC_10x5_KHR;if(i===So)return a===at?s.COMPRESSED_SRGB8_ALPHA8_ASTC_10x6_KHR:s.COMPRESSED_RGBA_ASTC_10x6_KHR;if(i===bo)return a===at?s.COMPRESSED_SRGB8_ALPHA8_ASTC_10x8_KHR:s.COMPRESSED_RGBA_ASTC_10x8_KHR;if(i===To)return a===at?s.COMPRESSED_SRGB8_ALPHA8_ASTC_10x10_KHR:s.COMPRESSED_RGBA_ASTC_10x10_KHR;if(i===Ao)return a===at?s.COMPRESSED_SRGB8_ALPHA8_ASTC_12x10_KHR:s.COMPRESSED_RGBA_ASTC_12x10_KHR;if(i===Eo)return a===at?s.COMPRESSED_SRGB8_ALPHA8_ASTC_12x12_KHR:s.COMPRESSED_RGBA_ASTC_12x12_KHR}else return null;if(i===Gr||i===Co||i===Ro)if(s=e.get("EXT_texture_compression_bptc"),s!==null){if(i===Gr)return a===at?s.COMPRESSED_SRGB_ALPHA_BPTC_UNORM_EXT:s.COMPRESSED_RGBA_BPTC_UNORM_EXT;if(i===Co)return s.COMPRESSED_RGB_BPTC_SIGNED_FLOAT_EXT;if(i===Ro)return s.COMPRESSED_RGB_BPTC_UNSIGNED_FLOAT_EXT}else return null;if(i===Uh||i===Io||i===Lo||i===Po)if(s=e.get("EXT_texture_compression_rgtc"),s!==null){if(i===Gr)return s.COMPRESSED_RED_RGTC1_EXT;if(i===Io)return s.COMPRESSED_SIGNED_RED_RGTC1_EXT;if(i===Lo)return s.COMPRESSED_RED_GREEN_RGTC2_EXT;if(i===Po)return s.COMPRESSED_SIGNED_RED_GREEN_RGTC2_EXT}else return null;return i===ts?r.UNSIGNED_INT_24_8:r[i]!==void 0?r[i]:null}return{convert:t}}class k0 extends kt{constructor(e=[]){super(),this.isArrayCamera=!0,this.cameras=e}}class bt extends ft{constructor(){super(),this.isGroup=!0,this.type="Group"}}const z0={type:"move"};class Ua{constructor(){this._targetRay=null,this._grip=null,this._hand=null}getHandSpace(){return this._hand===null&&(this._hand=new bt,this._hand.matrixAutoUpdate=!1,this._hand.visible=!1,this._hand.joints={},this._hand.inputState={pinching:!1}),this._hand}getTargetRaySpace(){return this._targetRay===null&&(this._targetRay=new bt,this._targetRay.matrixAutoUpdate=!1,this._targetRay.visible=!1,this._targetRay.hasLinearVelocity=!1,this._targetRay.linearVelocity=new y,this._targetRay.hasAngularVelocity=!1,this._targetRay.angularVelocity=new y),this._targetRay}getGripSpace(){return this._grip===null&&(this._grip=new bt,this._grip.matrixAutoUpdate=!1,this._grip.visible=!1,this._grip.hasLinearVelocity=!1,this._grip.linearVelocity=new y,this._grip.hasAngularVelocity=!1,this._grip.angularVelocity=new y),this._grip}dispatchEvent(e){return this._targetRay!==null&&this._targetRay.dispatchEvent(e),this._grip!==null&&this._grip.dispatchEvent(e),this._hand!==null&&this._hand.dispatchEvent(e),this}connect(e){if(e&&e.hand){const t=this._hand;if(t)for(const i of e.hand.values())this._getHandJoint(t,i)}return this.dispatchEvent({type:"connected",data:e}),this}disconnect(e){return this.dispatchEvent({type:"disconnected",data:e}),this._targetRay!==null&&(this._targetRay.visible=!1),this._grip!==null&&(this._grip.visible=!1),this._hand!==null&&(this._hand.visible=!1),this}update(e,t,i){let n=null,s=null,a=null;const o=this._targetRay,l=this._grip,c=this._hand;if(e&&t.session.visibilityState!=="visible-blurred"){if(c&&e.hand){a=!0;for(const v of e.hand.values()){const m=t.getJointPose(v,i),p=this._getHandJoint(c,v);m!==null&&(p.matrix.fromArray(m.transform.matrix),p.matrix.decompose(p.position,p.rotation,p.scale),p.matrixWorldNeedsUpdate=!0,p.jointRadius=m.radius),p.visible=m!==null}const h=c.joints["index-finger-tip"],d=c.joints["thumb-tip"],u=h.position.distanceTo(d.position),f=.02,g=.005;c.inputState.pinching&&u>f+g?(c.inputState.pinching=!1,this.dispatchEvent({type:"pinchend",handedness:e.handedness,target:this})):!c.inputState.pinching&&u<=f-g&&(c.inputState.pinching=!0,this.dispatchEvent({type:"pinchstart",handedness:e.handedness,target:this}))}else l!==null&&e.gripSpace&&(s=t.getPose(e.gripSpace,i),s!==null&&(l.matrix.fromArray(s.transform.matrix),l.matrix.decompose(l.position,l.rotation,l.scale),l.matrixWorldNeedsUpdate=!0,s.linearVelocity?(l.hasLinearVelocity=!0,l.linearVelocity.copy(s.linearVelocity)):l.hasLinearVelocity=!1,s.angularVelocity?(l.hasAngularVelocity=!0,l.angularVelocity.copy(s.angularVelocity)):l.hasAngularVelocity=!1));o!==null&&(n=t.getPose(e.targetRaySpace,i),n===null&&s!==null&&(n=s),n!==null&&(o.matrix.fromArray(n.transform.matrix),o.matrix.decompose(o.position,o.rotation,o.scale),o.matrixWorldNeedsUpdate=!0,n.linearVelocity?(o.hasLinearVelocity=!0,o.linearVelocity.copy(n.linearVelocity)):o.hasLinearVelocity=!1,n.angularVelocity?(o.hasAngularVelocity=!0,o.angularVelocity.copy(n.angularVelocity)):o.hasAngularVelocity=!1,this.dispatchEvent(z0)))}return o!==null&&(o.visible=n!==null),l!==null&&(l.visible=s!==null),c!==null&&(c.visible=a!==null),this}_getHandJoint(e,t){if(e.joints[t.jointName]===void 0){const i=new bt;i.matrixAutoUpdate=!1,i.visible=!1,e.joints[t.jointName]=i,e.add(i)}return e.joints[t.jointName]}}const G0=`
void main() {

	gl_Position = vec4( position, 1.0 );

}`,H0=`
uniform sampler2DArray depthColor;
uniform float depthWidth;
uniform float depthHeight;

void main() {

	vec2 coord = vec2( gl_FragCoord.x / depthWidth, gl_FragCoord.y / depthHeight );

	if ( coord.x >= 1.0 ) {

		gl_FragDepth = texture( depthColor, vec3( coord.x - 1.0, coord.y, 1 ) ).r;

	} else {

		gl_FragDepth = texture( depthColor, vec3( coord.x, coord.y, 0 ) ).r;

	}

}`;class W0{constructor(){this.texture=null,this.mesh=null,this.depthNear=0,this.depthFar=0}init(e,t,i){if(this.texture===null){const n=new wt,s=e.properties.get(n);s.__webglTexture=t.texture,(t.depthNear!=i.depthNear||t.depthFar!=i.depthFar)&&(this.depthNear=t.depthNear,this.depthFar=t.depthFar),this.texture=n}}getMesh(e){if(this.texture!==null&&this.mesh===null){const t=e.cameras[0].viewport,i=new gt({vertexShader:G0,fragmentShader:H0,uniforms:{depthColor:{value:this.texture},depthWidth:{value:t.z},depthHeight:{value:t.w}}});this.mesh=new Fe(new Nt(20,20),i)}return this.mesh}reset(){this.texture=null,this.mesh=null}getDepthTexture(){return this.texture}}class V0 extends yn{constructor(e,t){super();const i=this;let n=null,s=1,a=null,o="local-floor",l=1,c=null,h=null,d=null,u=null,f=null,g=null;const v=new W0,m=t.getContextAttributes();let p=null,w=null;const M=[],x=[],R=new Q;let E=null;const C=new kt;C.viewport=new tt;const L=new kt;L.viewport=new tt;const _=[C,L],b=new k0;let P=null,D=null;this.cameraAutoUpdate=!0,this.enabled=!1,this.isPresenting=!1,this.getController=function(J){let ae=M[J];return ae===void 0&&(ae=new Ua,M[J]=ae),ae.getTargetRaySpace()},this.getControllerGrip=function(J){let ae=M[J];return ae===void 0&&(ae=new Ua,M[J]=ae),ae.getGripSpace()},this.getHand=function(J){let ae=M[J];return ae===void 0&&(ae=new Ua,M[J]=ae),ae.getHandSpace()};function k(J){const ae=x.indexOf(J.inputSource);if(ae===-1)return;const Ce=M[ae];Ce!==void 0&&(Ce.update(J.inputSource,J.frame,c||a),Ce.dispatchEvent({type:J.type,data:J.inputSource}))}function Y(){n.removeEventListener("select",k),n.removeEventListener("selectstart",k),n.removeEventListener("selectend",k),n.removeEventListener("squeeze",k),n.removeEventListener("squeezestart",k),n.removeEventListener("squeezeend",k),n.removeEventListener("end",Y),n.removeEventListener("inputsourceschange",j);for(let J=0;J<M.length;J++){const ae=x[J];ae!==null&&(x[J]=null,M[J].disconnect(ae))}P=null,D=null,v.reset(),e.setRenderTarget(p),f=null,u=null,d=null,n=null,w=null,Je.stop(),i.isPresenting=!1,e.setPixelRatio(E),e.setSize(R.width,R.height,!1),i.dispatchEvent({type:"sessionend"})}this.setFramebufferScaleFactor=function(J){s=J,i.isPresenting===!0&&console.warn("THREE.WebXRManager: Cannot change framebuffer scale while presenting.")},this.setReferenceSpaceType=function(J){o=J,i.isPresenting===!0&&console.warn("THREE.WebXRManager: Cannot change reference space type while presenting.")},this.getReferenceSpace=function(){return c||a},this.setReferenceSpace=function(J){c=J},this.getBaseLayer=function(){return u!==null?u:f},this.getBinding=function(){return d},this.getFrame=function(){return g},this.getSession=function(){return n},this.setSession=async function(J){if(n=J,n!==null){if(p=e.getRenderTarget(),n.addEventListener("select",k),n.addEventListener("selectstart",k),n.addEventListener("selectend",k),n.addEventListener("squeeze",k),n.addEventListener("squeezestart",k),n.addEventListener("squeezeend",k),n.addEventListener("end",Y),n.addEventListener("inputsourceschange",j),m.xrCompatible!==!0&&await t.makeXRCompatible(),E=e.getPixelRatio(),e.getSize(R),n.renderState.layers===void 0){const ae={antialias:m.antialias,alpha:!0,depth:m.depth,stencil:m.stencil,framebufferScaleFactor:s};f=new XRWebGLLayer(n,t,ae),n.updateRenderState({baseLayer:f}),e.setPixelRatio(1),e.setSize(f.framebufferWidth,f.framebufferHeight,!1),w=new Zt(f.framebufferWidth,f.framebufferHeight,{format:si,type:zi,colorSpace:e.outputColorSpace,stencilBuffer:m.stencil})}else{let ae=null,Ce=null,me=null;m.depth&&(me=m.stencil?t.DEPTH24_STENCIL8:t.DEPTH_COMPONENT24,ae=m.stencil?is:Kn,Ce=m.stencil?ts:xn);const Ne={colorFormat:t.RGBA8,depthFormat:me,scaleFactor:s};d=new XRWebGLBinding(n,t),u=d.createProjectionLayer(Ne),n.updateRenderState({layers:[u]}),e.setPixelRatio(1),e.setSize(u.textureWidth,u.textureHeight,!1),w=new Zt(u.textureWidth,u.textureHeight,{format:si,type:zi,depthTexture:new Jh(u.textureWidth,u.textureHeight,Ce,void 0,void 0,void 0,void 0,void 0,void 0,ae),stencilBuffer:m.stencil,colorSpace:e.outputColorSpace,samples:m.antialias?4:0,resolveDepthBuffer:u.ignoreDepthValues===!1})}w.isXRRenderTarget=!0,this.setFoveation(l),c=null,a=await n.requestReferenceSpace(o),Je.setContext(n),Je.start(),i.isPresenting=!0,i.dispatchEvent({type:"sessionstart"})}},this.getEnvironmentBlendMode=function(){if(n!==null)return n.environmentBlendMode},this.getDepthTexture=function(){return v.getDepthTexture()};function j(J){for(let ae=0;ae<J.removed.length;ae++){const Ce=J.removed[ae],me=x.indexOf(Ce);me>=0&&(x[me]=null,M[me].disconnect(Ce))}for(let ae=0;ae<J.added.length;ae++){const Ce=J.added[ae];let me=x.indexOf(Ce);if(me===-1){for(let B=0;B<M.length;B++)if(B>=x.length){x.push(Ce),me=B;break}else if(x[B]===null){x[B]=Ce,me=B;break}if(me===-1)break}const Ne=M[me];Ne&&Ne.connect(Ce)}}const X=new y,ie=new y;function V(J,ae,Ce){X.setFromMatrixPosition(ae.matrixWorld),ie.setFromMatrixPosition(Ce.matrixWorld);const me=X.distanceTo(ie),Ne=ae.projectionMatrix.elements,B=Ce.projectionMatrix.elements,G=Ne[14]/(Ne[10]-1),re=Ne[14]/(Ne[10]+1),ne=(Ne[9]+1)/Ne[5],ce=(Ne[9]-1)/Ne[5],I=(Ne[8]-1)/Ne[0],se=(B[8]+1)/B[0],$=G*I,we=G*se,ue=me/(-I+se),ke=ue*-I;if(ae.matrixWorld.decompose(J.position,J.quaternion,J.scale),J.translateX(ke),J.translateZ(ue),J.matrixWorld.compose(J.position,J.quaternion,J.scale),J.matrixWorldInverse.copy(J.matrixWorld).invert(),Ne[10]===-1)J.projectionMatrix.copy(ae.projectionMatrix),J.projectionMatrixInverse.copy(ae.projectionMatrixInverse);else{const pe=G+ue,A=re+ue,S=$-ke,O=we+(me-ke),q=ne*re/A*pe,te=ce*re/A*pe;J.projectionMatrix.makePerspective(S,O,q,te,pe,A),J.projectionMatrixInverse.copy(J.projectionMatrix).invert()}}function he(J,ae){ae===null?J.matrixWorld.copy(J.matrix):J.matrixWorld.multiplyMatrices(ae.matrixWorld,J.matrix),J.matrixWorldInverse.copy(J.matrixWorld).invert()}this.updateCamera=function(J){if(n===null)return;let ae=J.near,Ce=J.far;v.texture!==null&&(v.depthNear>0&&(ae=v.depthNear),v.depthFar>0&&(Ce=v.depthFar)),b.near=L.near=C.near=ae,b.far=L.far=C.far=Ce,(P!==b.near||D!==b.far)&&(n.updateRenderState({depthNear:b.near,depthFar:b.far}),P=b.near,D=b.far),C.layers.mask=J.layers.mask|2,L.layers.mask=J.layers.mask|4,b.layers.mask=C.layers.mask|L.layers.mask;const me=J.parent,Ne=b.cameras;he(b,me);for(let B=0;B<Ne.length;B++)he(Ne[B],me);Ne.length===2?V(b,C,L):b.projectionMatrix.copy(C.projectionMatrix),xe(J,b,me)};function xe(J,ae,Ce){Ce===null?J.matrix.copy(ae.matrixWorld):(J.matrix.copy(Ce.matrixWorld),J.matrix.invert(),J.matrix.multiply(ae.matrixWorld)),J.matrix.decompose(J.position,J.quaternion,J.scale),J.updateMatrixWorld(!0),J.projectionMatrix.copy(ae.projectionMatrix),J.projectionMatrixInverse.copy(ae.projectionMatrixInverse),J.isPerspectiveCamera&&(J.fov=ns*2*Math.atan(1/J.projectionMatrix.elements[5]),J.zoom=1)}this.getCamera=function(){return b},this.getFoveation=function(){if(!(u===null&&f===null))return l},this.setFoveation=function(J){l=J,u!==null&&(u.fixedFoveation=J),f!==null&&f.fixedFoveation!==void 0&&(f.fixedFoveation=J)},this.hasDepthSensing=function(){return v.texture!==null},this.getDepthSensingMesh=function(){return v.getMesh(b)};let be=null;function He(J,ae){if(h=ae.getViewerPose(c||a),g=ae,h!==null){const Ce=h.views;f!==null&&(e.setRenderTargetFramebuffer(w,f.framebuffer),e.setRenderTarget(w));let me=!1;Ce.length!==b.cameras.length&&(b.cameras.length=0,me=!0);for(let B=0;B<Ce.length;B++){const G=Ce[B];let re=null;if(f!==null)re=f.getViewport(G);else{const ce=d.getViewSubImage(u,G);re=ce.viewport,B===0&&(e.setRenderTargetTextures(w,ce.colorTexture,u.ignoreDepthValues?void 0:ce.depthStencilTexture),e.setRenderTarget(w))}let ne=_[B];ne===void 0&&(ne=new kt,ne.layers.enable(B),ne.viewport=new tt,_[B]=ne),ne.matrix.fromArray(G.transform.matrix),ne.matrix.decompose(ne.position,ne.quaternion,ne.scale),ne.projectionMatrix.fromArray(G.projectionMatrix),ne.projectionMatrixInverse.copy(ne.projectionMatrix).invert(),ne.viewport.set(re.x,re.y,re.width,re.height),B===0&&(b.matrix.copy(ne.matrix),b.matrix.decompose(b.position,b.quaternion,b.scale)),me===!0&&b.cameras.push(ne)}const Ne=n.enabledFeatures;if(Ne&&Ne.includes("depth-sensing")){const B=d.getDepthInformation(Ce[0]);B&&B.isValid&&B.texture&&v.init(e,B,n.renderState)}}for(let Ce=0;Ce<M.length;Ce++){const me=x[Ce],Ne=M[Ce];me!==null&&Ne!==void 0&&Ne.update(me,ae,c||a)}be&&be(J,ae),ae.detectedPlanes&&i.dispatchEvent({type:"planesdetected",data:ae}),g=null}const Je=new jh;Je.setAnimationLoop(He),this.setAnimationLoop=function(J){be=J},this.dispose=function(){}}}const hn=new oi,X0=new Oe;function Y0(r,e){function t(m,p){m.matrixAutoUpdate===!0&&m.updateMatrix(),p.value.copy(m.matrix)}function i(m,p){p.color.getRGB(m.fogColor.value,Zh(r)),p.isFog?(m.fogNear.value=p.near,m.fogFar.value=p.far):p.isFogExp2&&(m.fogDensity.value=p.density)}function n(m,p,w,M,x){p.isMeshBasicMaterial||p.isMeshLambertMaterial?s(m,p):p.isMeshToonMaterial?(s(m,p),d(m,p)):p.isMeshPhongMaterial?(s(m,p),h(m,p)):p.isMeshStandardMaterial?(s(m,p),u(m,p),p.isMeshPhysicalMaterial&&f(m,p,x)):p.isMeshMatcapMaterial?(s(m,p),g(m,p)):p.isMeshDepthMaterial?s(m,p):p.isMeshDistanceMaterial?(s(m,p),v(m,p)):p.isMeshNormalMaterial?s(m,p):p.isLineBasicMaterial?(a(m,p),p.isLineDashedMaterial&&o(m,p)):p.isPointsMaterial?l(m,p,w,M):p.isSpriteMaterial?c(m,p):p.isShadowMaterial?(m.color.value.copy(p.color),m.opacity.value=p.opacity):p.isShaderMaterial&&(p.uniformsNeedUpdate=!1)}function s(m,p){m.opacity.value=p.opacity,p.color&&m.diffuse.value.copy(p.color),p.emissive&&m.emissive.value.copy(p.emissive).multiplyScalar(p.emissiveIntensity),p.map&&(m.map.value=p.map,t(p.map,m.mapTransform)),p.alphaMap&&(m.alphaMap.value=p.alphaMap,t(p.alphaMap,m.alphaMapTransform)),p.bumpMap&&(m.bumpMap.value=p.bumpMap,t(p.bumpMap,m.bumpMapTransform),m.bumpScale.value=p.bumpScale,p.side===Ft&&(m.bumpScale.value*=-1)),p.normalMap&&(m.normalMap.value=p.normalMap,t(p.normalMap,m.normalMapTransform),m.normalScale.value.copy(p.normalScale),p.side===Ft&&m.normalScale.value.negate()),p.displacementMap&&(m.displacementMap.value=p.displacementMap,t(p.displacementMap,m.displacementMapTransform),m.displacementScale.value=p.displacementScale,m.displacementBias.value=p.displacementBias),p.emissiveMap&&(m.emissiveMap.value=p.emissiveMap,t(p.emissiveMap,m.emissiveMapTransform)),p.specularMap&&(m.specularMap.value=p.specularMap,t(p.specularMap,m.specularMapTransform)),p.alphaTest>0&&(m.alphaTest.value=p.alphaTest);const w=e.get(p),M=w.envMap,x=w.envMapRotation;M&&(m.envMap.value=M,hn.copy(x),hn.x*=-1,hn.y*=-1,hn.z*=-1,M.isCubeTexture&&M.isRenderTargetTexture===!1&&(hn.y*=-1,hn.z*=-1),m.envMapRotation.value.setFromMatrix4(X0.makeRotationFromEuler(hn)),m.flipEnvMap.value=M.isCubeTexture&&M.isRenderTargetTexture===!1?-1:1,m.reflectivity.value=p.reflectivity,m.ior.value=p.ior,m.refractionRatio.value=p.refractionRatio),p.lightMap&&(m.lightMap.value=p.lightMap,m.lightMapIntensity.value=p.lightMapIntensity,t(p.lightMap,m.lightMapTransform)),p.aoMap&&(m.aoMap.value=p.aoMap,m.aoMapIntensity.value=p.aoMapIntensity,t(p.aoMap,m.aoMapTransform))}function a(m,p){m.diffuse.value.copy(p.color),m.opacity.value=p.opacity,p.map&&(m.map.value=p.map,t(p.map,m.mapTransform))}function o(m,p){m.dashSize.value=p.dashSize,m.totalSize.value=p.dashSize+p.gapSize,m.scale.value=p.scale}function l(m,p,w,M){m.diffuse.value.copy(p.color),m.opacity.value=p.opacity,m.size.value=p.size*w,m.scale.value=M*.5,p.map&&(m.map.value=p.map,t(p.map,m.uvTransform)),p.alphaMap&&(m.alphaMap.value=p.alphaMap,t(p.alphaMap,m.alphaMapTransform)),p.alphaTest>0&&(m.alphaTest.value=p.alphaTest)}function c(m,p){m.diffuse.value.copy(p.color),m.opacity.value=p.opacity,m.rotation.value=p.rotation,p.map&&(m.map.value=p.map,t(p.map,m.mapTransform)),p.alphaMap&&(m.alphaMap.value=p.alphaMap,t(p.alphaMap,m.alphaMapTransform)),p.alphaTest>0&&(m.alphaTest.value=p.alphaTest)}function h(m,p){m.specular.value.copy(p.specular),m.shininess.value=Math.max(p.shininess,1e-4)}function d(m,p){p.gradientMap&&(m.gradientMap.value=p.gradientMap)}function u(m,p){m.metalness.value=p.metalness,p.metalnessMap&&(m.metalnessMap.value=p.metalnessMap,t(p.metalnessMap,m.metalnessMapTransform)),m.roughness.value=p.roughness,p.roughnessMap&&(m.roughnessMap.value=p.roughnessMap,t(p.roughnessMap,m.roughnessMapTransform)),p.envMap&&(m.envMapIntensity.value=p.envMapIntensity)}function f(m,p,w){m.ior.value=p.ior,p.sheen>0&&(m.sheenColor.value.copy(p.sheenColor).multiplyScalar(p.sheen),m.sheenRoughness.value=p.sheenRoughness,p.sheenColorMap&&(m.sheenColorMap.value=p.sheenColorMap,t(p.sheenColorMap,m.sheenColorMapTransform)),p.sheenRoughnessMap&&(m.sheenRoughnessMap.value=p.sheenRoughnessMap,t(p.sheenRoughnessMap,m.sheenRoughnessMapTransform))),p.clearcoat>0&&(m.clearcoat.value=p.clearcoat,m.clearcoatRoughness.value=p.clearcoatRoughness,p.clearcoatMap&&(m.clearcoatMap.value=p.clearcoatMap,t(p.clearcoatMap,m.clearcoatMapTransform)),p.clearcoatRoughnessMap&&(m.clearcoatRoughnessMap.value=p.clearcoatRoughnessMap,t(p.clearcoatRoughnessMap,m.clearcoatRoughnessMapTransform)),p.clearcoatNormalMap&&(m.clearcoatNormalMap.value=p.clearcoatNormalMap,t(p.clearcoatNormalMap,m.clearcoatNormalMapTransform),m.clearcoatNormalScale.value.copy(p.clearcoatNormalScale),p.side===Ft&&m.clearcoatNormalScale.value.negate())),p.dispersion>0&&(m.dispersion.value=p.dispersion),p.iridescence>0&&(m.iridescence.value=p.iridescence,m.iridescenceIOR.value=p.iridescenceIOR,m.iridescenceThicknessMinimum.value=p.iridescenceThicknessRange[0],m.iridescenceThicknessMaximum.value=p.iridescenceThicknessRange[1],p.iridescenceMap&&(m.iridescenceMap.value=p.iridescenceMap,t(p.iridescenceMap,m.iridescenceMapTransform)),p.iridescenceThicknessMap&&(m.iridescenceThicknessMap.value=p.iridescenceThicknessMap,t(p.iridescenceThicknessMap,m.iridescenceThicknessMapTransform))),p.transmission>0&&(m.transmission.value=p.transmission,m.transmissionSamplerMap.value=w.texture,m.transmissionSamplerSize.value.set(w.width,w.height),p.transmissionMap&&(m.transmissionMap.value=p.transmissionMap,t(p.transmissionMap,m.transmissionMapTransform)),m.thickness.value=p.thickness,p.thicknessMap&&(m.thicknessMap.value=p.thicknessMap,t(p.thicknessMap,m.thicknessMapTransform)),m.attenuationDistance.value=p.attenuationDistance,m.attenuationColor.value.copy(p.attenuationColor)),p.anisotropy>0&&(m.anisotropyVector.value.set(p.anisotropy*Math.cos(p.anisotropyRotation),p.anisotropy*Math.sin(p.anisotropyRotation)),p.anisotropyMap&&(m.anisotropyMap.value=p.anisotropyMap,t(p.anisotropyMap,m.anisotropyMapTransform))),m.specularIntensity.value=p.specularIntensity,m.specularColor.value.copy(p.specularColor),p.specularColorMap&&(m.specularColorMap.value=p.specularColorMap,t(p.specularColorMap,m.specularColorMapTransform)),p.specularIntensityMap&&(m.specularIntensityMap.value=p.specularIntensityMap,t(p.specularIntensityMap,m.specularIntensityMapTransform))}function g(m,p){p.matcap&&(m.matcap.value=p.matcap)}function v(m,p){const w=e.get(p).light;m.referencePosition.value.setFromMatrixPosition(w.matrixWorld),m.nearDistance.value=w.shadow.camera.near,m.farDistance.value=w.shadow.camera.far}return{refreshFogUniforms:i,refreshMaterialUniforms:n}}function Z0(r,e,t,i){let n={},s={},a=[];const o=r.getParameter(r.MAX_UNIFORM_BUFFER_BINDINGS);function l(w,M){const x=M.program;i.uniformBlockBinding(w,x)}function c(w,M){let x=n[w.id];x===void 0&&(g(w),x=h(w),n[w.id]=x,w.addEventListener("dispose",m));const R=M.program;i.updateUBOMapping(w,R);const E=e.render.frame;s[w.id]!==E&&(u(w),s[w.id]=E)}function h(w){const M=d();w.__bindingPointIndex=M;const x=r.createBuffer(),R=w.__size,E=w.usage;return r.bindBuffer(r.UNIFORM_BUFFER,x),r.bufferData(r.UNIFORM_BUFFER,R,E),r.bindBuffer(r.UNIFORM_BUFFER,null),r.bindBufferBase(r.UNIFORM_BUFFER,M,x),x}function d(){for(let w=0;w<o;w++)if(a.indexOf(w)===-1)return a.push(w),w;return console.error("THREE.WebGLRenderer: Maximum number of simultaneously usable uniforms groups reached."),0}function u(w){const M=n[w.id],x=w.uniforms,R=w.__cache;r.bindBuffer(r.UNIFORM_BUFFER,M);for(let E=0,C=x.length;E<C;E++){const L=Array.isArray(x[E])?x[E]:[x[E]];for(let _=0,b=L.length;_<b;_++){const P=L[_];if(f(P,E,_,R)===!0){const D=P.__offset,k=Array.isArray(P.value)?P.value:[P.value];let Y=0;for(let j=0;j<k.length;j++){const X=k[j],ie=v(X);typeof X=="number"||typeof X=="boolean"?(P.__data[0]=X,r.bufferSubData(r.UNIFORM_BUFFER,D+Y,P.__data)):X.isMatrix3?(P.__data[0]=X.elements[0],P.__data[1]=X.elements[1],P.__data[2]=X.elements[2],P.__data[3]=0,P.__data[4]=X.elements[3],P.__data[5]=X.elements[4],P.__data[6]=X.elements[5],P.__data[7]=0,P.__data[8]=X.elements[6],P.__data[9]=X.elements[7],P.__data[10]=X.elements[8],P.__data[11]=0):(X.toArray(P.__data,Y),Y+=ie.storage/Float32Array.BYTES_PER_ELEMENT)}r.bufferSubData(r.UNIFORM_BUFFER,D,P.__data)}}}r.bindBuffer(r.UNIFORM_BUFFER,null)}function f(w,M,x,R){const E=w.value,C=M+"_"+x;if(R[C]===void 0)return typeof E=="number"||typeof E=="boolean"?R[C]=E:R[C]=E.clone(),!0;{const L=R[C];if(typeof E=="number"||typeof E=="boolean"){if(L!==E)return R[C]=E,!0}else if(L.equals(E)===!1)return L.copy(E),!0}return!1}function g(w){const M=w.uniforms;let x=0;const R=16;for(let C=0,L=M.length;C<L;C++){const _=Array.isArray(M[C])?M[C]:[M[C]];for(let b=0,P=_.length;b<P;b++){const D=_[b],k=Array.isArray(D.value)?D.value:[D.value];for(let Y=0,j=k.length;Y<j;Y++){const X=k[Y],ie=v(X),V=x%R,he=V%ie.boundary,xe=V+he;x+=he,xe!==0&&R-xe<ie.storage&&(x+=R-xe),D.__data=new Float32Array(ie.storage/Float32Array.BYTES_PER_ELEMENT),D.__offset=x,x+=ie.storage}}}const E=x%R;return E>0&&(x+=R-E),w.__size=x,w.__cache={},this}function v(w){const M={boundary:0,storage:0};return typeof w=="number"||typeof w=="boolean"?(M.boundary=4,M.storage=4):w.isVector2?(M.boundary=8,M.storage=8):w.isVector3||w.isColor?(M.boundary=16,M.storage=12):w.isVector4?(M.boundary=16,M.storage=16):w.isMatrix3?(M.boundary=48,M.storage=48):w.isMatrix4?(M.boundary=64,M.storage=64):w.isTexture?console.warn("THREE.WebGLRenderer: Texture samplers can not be part of an uniforms group."):console.warn("THREE.WebGLRenderer: Unsupported uniform value type.",w),M}function m(w){const M=w.target;M.removeEventListener("dispose",m);const x=a.indexOf(M.__bindingPointIndex);a.splice(x,1),r.deleteBuffer(n[M.id]),delete n[M.id],delete s[M.id]}function p(){for(const w in n)r.deleteBuffer(n[w]);a=[],n={},s={}}return{bind:l,update:c,dispose:p}}class q0{constructor(e={}){const{canvas:t=Fd(),context:i=null,depth:n=!0,stencil:s=!1,alpha:a=!1,antialias:o=!1,premultipliedAlpha:l=!0,preserveDrawingBuffer:c=!1,powerPreference:h="default",failIfMajorPerformanceCaveat:d=!1,reverseDepthBuffer:u=!1}=e;this.isWebGLRenderer=!0;let f;if(i!==null){if(typeof WebGLRenderingContext<"u"&&i instanceof WebGLRenderingContext)throw new Error("THREE.WebGLRenderer: WebGL 1 is not supported since r163.");f=i.getContextAttributes().alpha}else f=a;const g=new Uint32Array(4),v=new Int32Array(4);let m=null,p=null;const w=[],M=[];this.domElement=t,this.debug={checkShaderErrors:!0,onShaderError:null},this.autoClear=!0,this.autoClearColor=!0,this.autoClearDepth=!0,this.autoClearStencil=!0,this.sortObjects=!0,this.clippingPlanes=[],this.localClippingEnabled=!1,this._outputColorSpace=yt,this.toneMapping=en,this.toneMappingExposure=1;const x=this;let R=!1,E=0,C=0,L=null,_=-1,b=null;const P=new tt,D=new tt;let k=null;const Y=new ge(0);let j=0,X=t.width,ie=t.height,V=1,he=null,xe=null;const be=new tt(0,0,X,ie),He=new tt(0,0,X,ie);let Je=!1;const J=new ol;let ae=!1,Ce=!1;const me=new Oe,Ne=new Oe,B=new y,G=new tt,re={background:null,fog:null,environment:null,overrideMaterial:null,isScene:!0};let ne=!1;function ce(){return L===null?V:1}let I=i;function se(T,U){return t.getContext(T,U)}try{const T={alpha:!0,depth:n,stencil:s,antialias:o,premultipliedAlpha:l,preserveDrawingBuffer:c,powerPreference:h,failIfMajorPerformanceCaveat:d};if("setAttribute"in t&&t.setAttribute("data-engine",`three.js r${Ko}`),t.addEventListener("webglcontextlost",ee,!1),t.addEventListener("webglcontextrestored",Me,!1),t.addEventListener("webglcontextcreationerror",_e,!1),I===null){const U="webgl2";if(I=se(U,T),I===null)throw se(U)?new Error("Error creating WebGL context with your selected attributes."):new Error("Error creating WebGL context.")}}catch(T){throw console.error("THREE.WebGLRenderer: "+T.message),T}let $,we,ue,ke,pe,A,S,O,q,te,K,Te,de,Se,Ke,oe,Ae,Be,ze,Ee,Qe,Ye,lt,N;function ve(){$=new $m(I),$.init(),Ye=new O0(I,$),we=new Zm(I,$,e,Ye),ue=new U0(I,$),we.reverseDepthBuffer&&u&&ue.buffers.depth.setReversed(!0),ke=new ig(I),pe=new y0,A=new B0(I,$,ue,pe,we,Ye,ke),S=new Km(x),O=new Qm(x),q=new cf(I),lt=new Xm(I,q),te=new eg(I,q,ke,lt),K=new sg(I,te,q,ke),ze=new ng(I,we,A),oe=new qm(pe),Te=new _0(x,S,O,$,we,lt,oe),de=new Y0(x,pe),Se=new w0,Ke=new C0($),Be=new Vm(x,S,O,ue,K,f,l),Ae=new D0(x,K,we),N=new Z0(I,ke,we,ue),Ee=new Ym(I,$,ke),Qe=new tg(I,$,ke),ke.programs=Te.programs,x.capabilities=we,x.extensions=$,x.properties=pe,x.renderLists=Se,x.shadowMap=Ae,x.state=ue,x.info=ke}ve();const Z=new V0(x,I);this.xr=Z,this.getContext=function(){return I},this.getContextAttributes=function(){return I.getContextAttributes()},this.forceContextLoss=function(){const T=$.get("WEBGL_lose_context");T&&T.loseContext()},this.forceContextRestore=function(){const T=$.get("WEBGL_lose_context");T&&T.restoreContext()},this.getPixelRatio=function(){return V},this.setPixelRatio=function(T){T!==void 0&&(V=T,this.setSize(X,ie,!1))},this.getSize=function(T){return T.set(X,ie)},this.setSize=function(T,U,H=!0){if(Z.isPresenting){console.warn("THREE.WebGLRenderer: Can't change size while VR device is presenting.");return}X=T,ie=U,t.width=Math.floor(T*V),t.height=Math.floor(U*V),H===!0&&(t.style.width=T+"px",t.style.height=U+"px"),this.setViewport(0,0,T,U)},this.getDrawingBufferSize=function(T){return T.set(X*V,ie*V).floor()},this.setDrawingBufferSize=function(T,U,H){X=T,ie=U,V=H,t.width=Math.floor(T*H),t.height=Math.floor(U*H),this.setViewport(0,0,T,U)},this.getCurrentViewport=function(T){return T.copy(P)},this.getViewport=function(T){return T.copy(be)},this.setViewport=function(T,U,H,W){T.isVector4?be.set(T.x,T.y,T.z,T.w):be.set(T,U,H,W),ue.viewport(P.copy(be).multiplyScalar(V).round())},this.getScissor=function(T){return T.copy(He)},this.setScissor=function(T,U,H,W){T.isVector4?He.set(T.x,T.y,T.z,T.w):He.set(T,U,H,W),ue.scissor(D.copy(He).multiplyScalar(V).round())},this.getScissorTest=function(){return Je},this.setScissorTest=function(T){ue.setScissorTest(Je=T)},this.setOpaqueSort=function(T){he=T},this.setTransparentSort=function(T){xe=T},this.getClearColor=function(T){return T.copy(Be.getClearColor())},this.setClearColor=function(){Be.setClearColor.apply(Be,arguments)},this.getClearAlpha=function(){return Be.getClearAlpha()},this.setClearAlpha=function(){Be.setClearAlpha.apply(Be,arguments)},this.clear=function(T=!0,U=!0,H=!0){let W=0;if(T){let F=!1;if(L!==null){const le=L.texture.format;F=le===nl||le===il||le===tl}if(F){const le=L.texture.type,ye=le===zi||le===xn||le===zs||le===ts||le===Qo||le===$o,Ie=Be.getClearColor(),Le=Be.getClearAlpha(),Ge=Ie.r,Xe=Ie.g,Pe=Ie.b;ye?(g[0]=Ge,g[1]=Xe,g[2]=Pe,g[3]=Le,I.clearBufferuiv(I.COLOR,0,g)):(v[0]=Ge,v[1]=Xe,v[2]=Pe,v[3]=Le,I.clearBufferiv(I.COLOR,0,v))}else W|=I.COLOR_BUFFER_BIT}U&&(W|=I.DEPTH_BUFFER_BIT),H&&(W|=I.STENCIL_BUFFER_BIT,this.state.buffers.stencil.setMask(4294967295)),I.clear(W)},this.clearColor=function(){this.clear(!0,!1,!1)},this.clearDepth=function(){this.clear(!1,!0,!1)},this.clearStencil=function(){this.clear(!1,!1,!0)},this.dispose=function(){t.removeEventListener("webglcontextlost",ee,!1),t.removeEventListener("webglcontextrestored",Me,!1),t.removeEventListener("webglcontextcreationerror",_e,!1),Se.dispose(),Ke.dispose(),pe.dispose(),S.dispose(),O.dispose(),K.dispose(),lt.dispose(),N.dispose(),Te.dispose(),Z.dispose(),Z.removeEventListener("sessionstart",Sl),Z.removeEventListener("sessionend",bl),sn.stop()};function ee(T){T.preventDefault(),console.log("THREE.WebGLRenderer: Context Lost."),R=!0}function Me(){console.log("THREE.WebGLRenderer: Context Restored."),R=!1;const T=ke.autoReset,U=Ae.enabled,H=Ae.autoUpdate,W=Ae.needsUpdate,F=Ae.type;ve(),ke.autoReset=T,Ae.enabled=U,Ae.autoUpdate=H,Ae.needsUpdate=W,Ae.type=F}function _e(T){console.error("THREE.WebGLRenderer: A WebGL context could not be created. Reason: ",T.statusMessage)}function Ve(T){const U=T.target;U.removeEventListener("dispose",Ve),xt(U)}function xt(T){It(T),pe.remove(T)}function It(T){const U=pe.get(T).programs;U!==void 0&&(U.forEach(function(H){Te.releaseProgram(H)}),T.isShaderMaterial&&Te.releaseShaderCache(T))}this.renderBufferDirect=function(T,U,H,W,F,le){U===null&&(U=re);const ye=F.isMesh&&F.matrixWorld.determinant()<0,Ie=Du(T,U,H,W,F);ue.setMaterial(W,ye);let Le=H.index,Ge=1;if(W.wireframe===!0){if(Le=te.getWireframeAttribute(H),Le===void 0)return;Ge=2}const Xe=H.drawRange,Pe=H.attributes.position;let $e=Xe.start*Ge,ct=(Xe.start+Xe.count)*Ge;le!==null&&($e=Math.max($e,le.start*Ge),ct=Math.min(ct,(le.start+le.count)*Ge)),Le!==null?($e=Math.max($e,0),ct=Math.min(ct,Le.count)):Pe!=null&&($e=Math.max($e,0),ct=Math.min(ct,Pe.count));const ht=ct-$e;if(ht<0||ht===1/0)return;lt.setup(F,W,Ie,H,Le);let Ht,it=Ee;if(Le!==null&&(Ht=q.get(Le),it=Qe,it.setIndex(Ht)),F.isMesh)W.wireframe===!0?(ue.setLineWidth(W.wireframeLinewidth*ce()),it.setMode(I.LINES)):it.setMode(I.TRIANGLES);else if(F.isLine){let De=W.linewidth;De===void 0&&(De=1),ue.setLineWidth(De*ce()),F.isLineSegments?it.setMode(I.LINES):F.isLineLoop?it.setMode(I.LINE_LOOP):it.setMode(I.LINE_STRIP)}else F.isPoints?it.setMode(I.POINTS):F.isSprite&&it.setMode(I.TRIANGLES);if(F.isBatchedMesh)if(F._multiDrawInstances!==null)it.renderMultiDrawInstances(F._multiDrawStarts,F._multiDrawCounts,F._multiDrawCount,F._multiDrawInstances);else if($.get("WEBGL_multi_draw"))it.renderMultiDraw(F._multiDrawStarts,F._multiDrawCounts,F._multiDrawCount);else{const De=F._multiDrawStarts,Ai=F._multiDrawCounts,nt=F._multiDrawCount,ci=Le?q.get(Le).bytesPerElement:1,Sn=pe.get(W).currentProgram.getUniforms();for(let qt=0;qt<nt;qt++)Sn.setValue(I,"_gl_DrawID",qt),it.render(De[qt]/ci,Ai[qt])}else if(F.isInstancedMesh)it.renderInstances($e,ht,F.count);else if(H.isInstancedBufferGeometry){const De=H._maxInstanceCount!==void 0?H._maxInstanceCount:1/0,Ai=Math.min(H.instanceCount,De);it.renderInstances($e,ht,Ai)}else it.render($e,ht)};function rt(T,U,H){T.transparent===!0&&T.side===zt&&T.forceSinglePass===!1?(T.side=Ft,T.needsUpdate=!0,Js(T,U,H),T.side=ki,T.needsUpdate=!0,Js(T,U,H),T.side=zt):Js(T,U,H)}this.compile=function(T,U,H=null){H===null&&(H=T),p=Ke.get(H),p.init(U),M.push(p),H.traverseVisible(function(F){F.isLight&&F.layers.test(U.layers)&&(p.pushLight(F),F.castShadow&&p.pushShadow(F))}),T!==H&&T.traverseVisible(function(F){F.isLight&&F.layers.test(U.layers)&&(p.pushLight(F),F.castShadow&&p.pushShadow(F))}),p.setupLights();const W=new Set;return T.traverse(function(F){if(!(F.isMesh||F.isPoints||F.isLine||F.isSprite))return;const le=F.material;if(le)if(Array.isArray(le))for(let ye=0;ye<le.length;ye++){const Ie=le[ye];rt(Ie,H,F),W.add(Ie)}else rt(le,H,F),W.add(le)}),M.pop(),p=null,W},this.compileAsync=function(T,U,H=null){const W=this.compile(T,U,H);return new Promise(F=>{function le(){if(W.forEach(function(ye){pe.get(ye).currentProgram.isReady()&&W.delete(ye)}),W.size===0){F(T);return}setTimeout(le,10)}$.get("KHR_parallel_shader_compile")!==null?le():setTimeout(le,10)})};let li=null;function Ti(T){li&&li(T)}function Sl(){sn.stop()}function bl(){sn.start()}const sn=new jh;sn.setAnimationLoop(Ti),typeof self<"u"&&sn.setContext(self),this.setAnimationLoop=function(T){li=T,Z.setAnimationLoop(T),T===null?sn.stop():sn.start()},Z.addEventListener("sessionstart",Sl),Z.addEventListener("sessionend",bl),this.render=function(T,U){if(U!==void 0&&U.isCamera!==!0){console.error("THREE.WebGLRenderer.render: camera is not an instance of THREE.Camera.");return}if(R===!0)return;if(T.matrixWorldAutoUpdate===!0&&T.updateMatrixWorld(),U.parent===null&&U.matrixWorldAutoUpdate===!0&&U.updateMatrixWorld(),Z.enabled===!0&&Z.isPresenting===!0&&(Z.cameraAutoUpdate===!0&&Z.updateCamera(U),U=Z.getCamera()),T.isScene===!0&&T.onBeforeRender(x,T,U,L),p=Ke.get(T,M.length),p.init(U),M.push(p),Ne.multiplyMatrices(U.projectionMatrix,U.matrixWorldInverse),J.setFromProjectionMatrix(Ne),Ce=this.localClippingEnabled,ae=oe.init(this.clippingPlanes,Ce),m=Se.get(T,w.length),m.init(),w.push(m),Z.enabled===!0&&Z.isPresenting===!0){const le=x.xr.getDepthSensingMesh();le!==null&&oa(le,U,-1/0,x.sortObjects)}oa(T,U,0,x.sortObjects),m.finish(),x.sortObjects===!0&&m.sort(he,xe),ne=Z.enabled===!1||Z.isPresenting===!1||Z.hasDepthSensing()===!1,ne&&Be.addToRenderList(m,T),this.info.render.frame++,ae===!0&&oe.beginShadows();const H=p.state.shadowsArray;Ae.render(H,T,U),ae===!0&&oe.endShadows(),this.info.autoReset===!0&&this.info.reset();const W=m.opaque,F=m.transmissive;if(p.setupLights(),U.isArrayCamera){const le=U.cameras;if(F.length>0)for(let ye=0,Ie=le.length;ye<Ie;ye++){const Le=le[ye];Al(W,F,T,Le)}ne&&Be.render(T);for(let ye=0,Ie=le.length;ye<Ie;ye++){const Le=le[ye];Tl(m,T,Le,Le.viewport)}}else F.length>0&&Al(W,F,T,U),ne&&Be.render(T),Tl(m,T,U);L!==null&&(A.updateMultisampleRenderTarget(L),A.updateRenderTargetMipmap(L)),T.isScene===!0&&T.onAfterRender(x,T,U),lt.resetDefaultState(),_=-1,b=null,M.pop(),M.length>0?(p=M[M.length-1],ae===!0&&oe.setGlobalState(x.clippingPlanes,p.state.camera)):p=null,w.pop(),w.length>0?m=w[w.length-1]:m=null};function oa(T,U,H,W){if(T.visible===!1)return;if(T.layers.test(U.layers)){if(T.isGroup)H=T.renderOrder;else if(T.isLOD)T.autoUpdate===!0&&T.update(U);else if(T.isLight)p.pushLight(T),T.castShadow&&p.pushShadow(T);else if(T.isSprite){if(!T.frustumCulled||J.intersectsSprite(T)){W&&G.setFromMatrixPosition(T.matrixWorld).applyMatrix4(Ne);const ye=K.update(T),Ie=T.material;Ie.visible&&m.push(T,ye,Ie,H,G.z,null)}}else if((T.isMesh||T.isLine||T.isPoints)&&(!T.frustumCulled||J.intersectsObject(T))){const ye=K.update(T),Ie=T.material;if(W&&(T.boundingSphere!==void 0?(T.boundingSphere===null&&T.computeBoundingSphere(),G.copy(T.boundingSphere.center)):(ye.boundingSphere===null&&ye.computeBoundingSphere(),G.copy(ye.boundingSphere.center)),G.applyMatrix4(T.matrixWorld).applyMatrix4(Ne)),Array.isArray(Ie)){const Le=ye.groups;for(let Ge=0,Xe=Le.length;Ge<Xe;Ge++){const Pe=Le[Ge],$e=Ie[Pe.materialIndex];$e&&$e.visible&&m.push(T,ye,$e,H,G.z,Pe)}}else Ie.visible&&m.push(T,ye,Ie,H,G.z,null)}}const le=T.children;for(let ye=0,Ie=le.length;ye<Ie;ye++)oa(le[ye],U,H,W)}function Tl(T,U,H,W){const F=T.opaque,le=T.transmissive,ye=T.transparent;p.setupLightsView(H),ae===!0&&oe.setGlobalState(x.clippingPlanes,H),W&&ue.viewport(P.copy(W)),F.length>0&&js(F,U,H),le.length>0&&js(le,U,H),ye.length>0&&js(ye,U,H),ue.buffers.depth.setTest(!0),ue.buffers.depth.setMask(!0),ue.buffers.color.setMask(!0),ue.setPolygonOffset(!1)}function Al(T,U,H,W){if((H.isScene===!0?H.overrideMaterial:null)!==null)return;p.state.transmissionRenderTarget[W.id]===void 0&&(p.state.transmissionRenderTarget[W.id]=new Zt(1,1,{generateMipmaps:!0,type:$.has("EXT_color_buffer_half_float")||$.has("EXT_color_buffer_float")?ri:zi,minFilter:Ui,samples:4,stencilBuffer:s,resolveDepthBuffer:!1,resolveStencilBuffer:!1,colorSpace:je.workingColorSpace}));const le=p.state.transmissionRenderTarget[W.id],ye=W.viewport||P;le.setSize(ye.z,ye.w);const Ie=x.getRenderTarget();x.setRenderTarget(le),x.getClearColor(Y),j=x.getClearAlpha(),j<1&&x.setClearColor(16777215,.5),x.clear(),ne&&Be.render(H);const Le=x.toneMapping;x.toneMapping=en;const Ge=W.viewport;if(W.viewport!==void 0&&(W.viewport=void 0),p.setupLightsView(W),ae===!0&&oe.setGlobalState(x.clippingPlanes,W),js(T,H,W),A.updateMultisampleRenderTarget(le),A.updateRenderTargetMipmap(le),$.has("WEBGL_multisampled_render_to_texture")===!1){let Xe=!1;for(let Pe=0,$e=U.length;Pe<$e;Pe++){const ct=U[Pe],ht=ct.object,Ht=ct.geometry,it=ct.material,De=ct.group;if(it.side===zt&&ht.layers.test(W.layers)){const Ai=it.side;it.side=Ft,it.needsUpdate=!0,El(ht,H,W,Ht,it,De),it.side=Ai,it.needsUpdate=!0,Xe=!0}}Xe===!0&&(A.updateMultisampleRenderTarget(le),A.updateRenderTargetMipmap(le))}x.setRenderTarget(Ie),x.setClearColor(Y,j),Ge!==void 0&&(W.viewport=Ge),x.toneMapping=Le}function js(T,U,H){const W=U.isScene===!0?U.overrideMaterial:null;for(let F=0,le=T.length;F<le;F++){const ye=T[F],Ie=ye.object,Le=ye.geometry,Ge=W===null?ye.material:W,Xe=ye.group;Ie.layers.test(H.layers)&&El(Ie,U,H,Le,Ge,Xe)}}function El(T,U,H,W,F,le){T.onBeforeRender(x,U,H,W,F,le),T.modelViewMatrix.multiplyMatrices(H.matrixWorldInverse,T.matrixWorld),T.normalMatrix.getNormalMatrix(T.modelViewMatrix),F.onBeforeRender(x,U,H,W,T,le),F.transparent===!0&&F.side===zt&&F.forceSinglePass===!1?(F.side=Ft,F.needsUpdate=!0,x.renderBufferDirect(H,U,W,F,T,le),F.side=ki,F.needsUpdate=!0,x.renderBufferDirect(H,U,W,F,T,le),F.side=zt):x.renderBufferDirect(H,U,W,F,T,le),T.onAfterRender(x,U,H,W,F,le)}function Js(T,U,H){U.isScene!==!0&&(U=re);const W=pe.get(T),F=p.state.lights,le=p.state.shadowsArray,ye=F.state.version,Ie=Te.getParameters(T,F.state,le,U,H),Le=Te.getProgramCacheKey(Ie);let Ge=W.programs;W.environment=T.isMeshStandardMaterial?U.environment:null,W.fog=U.fog,W.envMap=(T.isMeshStandardMaterial?O:S).get(T.envMap||W.environment),W.envMapRotation=W.environment!==null&&T.envMap===null?U.environmentRotation:T.envMapRotation,Ge===void 0&&(T.addEventListener("dispose",Ve),Ge=new Map,W.programs=Ge);let Xe=Ge.get(Le);if(Xe!==void 0){if(W.currentProgram===Xe&&W.lightsStateVersion===ye)return Rl(T,Ie),Xe}else Ie.uniforms=Te.getUniforms(T),T.onBeforeCompile(Ie,x),Xe=Te.acquireProgram(Ie,Le),Ge.set(Le,Xe),W.uniforms=Ie.uniforms;const Pe=W.uniforms;return(!T.isShaderMaterial&&!T.isRawShaderMaterial||T.clipping===!0)&&(Pe.clippingPlanes=oe.uniform),Rl(T,Ie),W.needsLights=Uu(T),W.lightsStateVersion=ye,W.needsLights&&(Pe.ambientLightColor.value=F.state.ambient,Pe.lightProbe.value=F.state.probe,Pe.directionalLights.value=F.state.directional,Pe.directionalLightShadows.value=F.state.directionalShadow,Pe.spotLights.value=F.state.spot,Pe.spotLightShadows.value=F.state.spotShadow,Pe.rectAreaLights.value=F.state.rectArea,Pe.ltc_1.value=F.state.rectAreaLTC1,Pe.ltc_2.value=F.state.rectAreaLTC2,Pe.pointLights.value=F.state.point,Pe.pointLightShadows.value=F.state.pointShadow,Pe.hemisphereLights.value=F.state.hemi,Pe.directionalShadowMap.value=F.state.directionalShadowMap,Pe.directionalShadowMatrix.value=F.state.directionalShadowMatrix,Pe.spotShadowMap.value=F.state.spotShadowMap,Pe.spotLightMatrix.value=F.state.spotLightMatrix,Pe.spotLightMap.value=F.state.spotLightMap,Pe.pointShadowMap.value=F.state.pointShadowMap,Pe.pointShadowMatrix.value=F.state.pointShadowMatrix),W.currentProgram=Xe,W.uniformsList=null,Xe}function Cl(T){if(T.uniformsList===null){const U=T.currentProgram.getUniforms();T.uniformsList=Hr.seqWithValue(U.seq,T.uniforms)}return T.uniformsList}function Rl(T,U){const H=pe.get(T);H.outputColorSpace=U.outputColorSpace,H.batching=U.batching,H.batchingColor=U.batchingColor,H.instancing=U.instancing,H.instancingColor=U.instancingColor,H.instancingMorph=U.instancingMorph,H.skinning=U.skinning,H.morphTargets=U.morphTargets,H.morphNormals=U.morphNormals,H.morphColors=U.morphColors,H.morphTargetsCount=U.morphTargetsCount,H.numClippingPlanes=U.numClippingPlanes,H.numIntersection=U.numClipIntersection,H.vertexAlphas=U.vertexAlphas,H.vertexTangents=U.vertexTangents,H.toneMapping=U.toneMapping}function Du(T,U,H,W,F){U.isScene!==!0&&(U=re),A.resetTextureUnits();const le=U.fog,ye=W.isMeshStandardMaterial?U.environment:null,Ie=L===null?x.outputColorSpace:L.isXRRenderTarget===!0?L.texture.colorSpace:Gt,Le=(W.isMeshStandardMaterial?O:S).get(W.envMap||ye),Ge=W.vertexColors===!0&&!!H.attributes.color&&H.attributes.color.itemSize===4,Xe=!!H.attributes.tangent&&(!!W.normalMap||W.anisotropy>0),Pe=!!H.morphAttributes.position,$e=!!H.morphAttributes.normal,ct=!!H.morphAttributes.color;let ht=en;W.toneMapped&&(L===null||L.isXRRenderTarget===!0)&&(ht=x.toneMapping);const Ht=H.morphAttributes.position||H.morphAttributes.normal||H.morphAttributes.color,it=Ht!==void 0?Ht.length:0,De=pe.get(W),Ai=p.state.lights;if(ae===!0&&(Ce===!0||T!==b)){const $t=T===b&&W.id===_;oe.setState(W,T,$t)}let nt=!1;W.version===De.__version?(De.needsLights&&De.lightsStateVersion!==Ai.state.version||De.outputColorSpace!==Ie||F.isBatchedMesh&&De.batching===!1||!F.isBatchedMesh&&De.batching===!0||F.isBatchedMesh&&De.batchingColor===!0&&F.colorTexture===null||F.isBatchedMesh&&De.batchingColor===!1&&F.colorTexture!==null||F.isInstancedMesh&&De.instancing===!1||!F.isInstancedMesh&&De.instancing===!0||F.isSkinnedMesh&&De.skinning===!1||!F.isSkinnedMesh&&De.skinning===!0||F.isInstancedMesh&&De.instancingColor===!0&&F.instanceColor===null||F.isInstancedMesh&&De.instancingColor===!1&&F.instanceColor!==null||F.isInstancedMesh&&De.instancingMorph===!0&&F.morphTexture===null||F.isInstancedMesh&&De.instancingMorph===!1&&F.morphTexture!==null||De.envMap!==Le||W.fog===!0&&De.fog!==le||De.numClippingPlanes!==void 0&&(De.numClippingPlanes!==oe.numPlanes||De.numIntersection!==oe.numIntersection)||De.vertexAlphas!==Ge||De.vertexTangents!==Xe||De.morphTargets!==Pe||De.morphNormals!==$e||De.morphColors!==ct||De.toneMapping!==ht||De.morphTargetsCount!==it)&&(nt=!0):(nt=!0,De.__version=W.version);let ci=De.currentProgram;nt===!0&&(ci=Js(W,U,F));let Sn=!1,qt=!1,ms=!1;const ut=ci.getUniforms(),gi=De.uniforms;if(ue.useProgram(ci.program)&&(Sn=!0,qt=!0,ms=!0),W.id!==_&&(_=W.id,qt=!0),Sn||b!==T){ue.buffers.depth.getReversed()?(me.copy(T.projectionMatrix),Od(me),kd(me),ut.setValue(I,"projectionMatrix",me)):ut.setValue(I,"projectionMatrix",T.projectionMatrix),ut.setValue(I,"viewMatrix",T.matrixWorldInverse);const Hi=ut.map.cameraPosition;Hi!==void 0&&Hi.setValue(I,B.setFromMatrixPosition(T.matrixWorld)),we.logarithmicDepthBuffer&&ut.setValue(I,"logDepthBufFC",2/(Math.log(T.far+1)/Math.LN2)),(W.isMeshPhongMaterial||W.isMeshToonMaterial||W.isMeshLambertMaterial||W.isMeshBasicMaterial||W.isMeshStandardMaterial||W.isShaderMaterial)&&ut.setValue(I,"isOrthographic",T.isOrthographicCamera===!0),b!==T&&(b=T,qt=!0,ms=!0)}if(F.isSkinnedMesh){ut.setOptional(I,F,"bindMatrix"),ut.setOptional(I,F,"bindMatrixInverse");const $t=F.skeleton;$t&&($t.boneTexture===null&&$t.computeBoneTexture(),ut.setValue(I,"boneTexture",$t.boneTexture,A))}F.isBatchedMesh&&(ut.setOptional(I,F,"batchingTexture"),ut.setValue(I,"batchingTexture",F._matricesTexture,A),ut.setOptional(I,F,"batchingIdTexture"),ut.setValue(I,"batchingIdTexture",F._indirectTexture,A),ut.setOptional(I,F,"batchingColorTexture"),F._colorsTexture!==null&&ut.setValue(I,"batchingColorTexture",F._colorsTexture,A));const gs=H.morphAttributes;if((gs.position!==void 0||gs.normal!==void 0||gs.color!==void 0)&&ze.update(F,H,ci),(qt||De.receiveShadow!==F.receiveShadow)&&(De.receiveShadow=F.receiveShadow,ut.setValue(I,"receiveShadow",F.receiveShadow)),W.isMeshGouraudMaterial&&W.envMap!==null&&(gi.envMap.value=Le,gi.flipEnvMap.value=Le.isCubeTexture&&Le.isRenderTargetTexture===!1?-1:1),W.isMeshStandardMaterial&&W.envMap===null&&U.environment!==null&&(gi.envMapIntensity.value=U.environmentIntensity),qt&&(ut.setValue(I,"toneMappingExposure",x.toneMappingExposure),De.needsLights&&Nu(gi,ms),le&&W.fog===!0&&de.refreshFogUniforms(gi,le),de.refreshMaterialUniforms(gi,W,V,ie,p.state.transmissionRenderTarget[T.id]),Hr.upload(I,Cl(De),gi,A)),W.isShaderMaterial&&W.uniformsNeedUpdate===!0&&(Hr.upload(I,Cl(De),gi,A),W.uniformsNeedUpdate=!1),W.isSpriteMaterial&&ut.setValue(I,"center",F.center),ut.setValue(I,"modelViewMatrix",F.modelViewMatrix),ut.setValue(I,"normalMatrix",F.normalMatrix),ut.setValue(I,"modelMatrix",F.matrixWorld),W.isShaderMaterial||W.isRawShaderMaterial){const $t=W.uniformsGroups;for(let Hi=0,Wi=$t.length;Hi<Wi;Hi++){const Il=$t[Hi];N.update(Il,ci),N.bind(Il,ci)}}return ci}function Nu(T,U){T.ambientLightColor.needsUpdate=U,T.lightProbe.needsUpdate=U,T.directionalLights.needsUpdate=U,T.directionalLightShadows.needsUpdate=U,T.pointLights.needsUpdate=U,T.pointLightShadows.needsUpdate=U,T.spotLights.needsUpdate=U,T.spotLightShadows.needsUpdate=U,T.rectAreaLights.needsUpdate=U,T.hemisphereLights.needsUpdate=U}function Uu(T){return T.isMeshLambertMaterial||T.isMeshToonMaterial||T.isMeshPhongMaterial||T.isMeshStandardMaterial||T.isShadowMaterial||T.isShaderMaterial&&T.lights===!0}this.getActiveCubeFace=function(){return E},this.getActiveMipmapLevel=function(){return C},this.getRenderTarget=function(){return L},this.setRenderTargetTextures=function(T,U,H){pe.get(T.texture).__webglTexture=U,pe.get(T.depthTexture).__webglTexture=H;const W=pe.get(T);W.__hasExternalTextures=!0,W.__autoAllocateDepthBuffer=H===void 0,W.__autoAllocateDepthBuffer||$.has("WEBGL_multisampled_render_to_texture")===!0&&(console.warn("THREE.WebGLRenderer: Render-to-texture extension was disabled because an external texture was provided"),W.__useRenderToTexture=!1)},this.setRenderTargetFramebuffer=function(T,U){const H=pe.get(T);H.__webglFramebuffer=U,H.__useDefaultFramebuffer=U===void 0},this.setRenderTarget=function(T,U=0,H=0){L=T,E=U,C=H;let W=!0,F=null,le=!1,ye=!1;if(T){const Le=pe.get(T);if(Le.__useDefaultFramebuffer!==void 0)ue.bindFramebuffer(I.FRAMEBUFFER,null),W=!1;else if(Le.__webglFramebuffer===void 0)A.setupRenderTarget(T);else if(Le.__hasExternalTextures)A.rebindTextures(T,pe.get(T.texture).__webglTexture,pe.get(T.depthTexture).__webglTexture);else if(T.depthBuffer){const Pe=T.depthTexture;if(Le.__boundDepthTexture!==Pe){if(Pe!==null&&pe.has(Pe)&&(T.width!==Pe.image.width||T.height!==Pe.image.height))throw new Error("WebGLRenderTarget: Attached DepthTexture is initialized to the incorrect size.");A.setupDepthRenderbuffer(T)}}const Ge=T.texture;(Ge.isData3DTexture||Ge.isDataArrayTexture||Ge.isCompressedArrayTexture)&&(ye=!0);const Xe=pe.get(T).__webglFramebuffer;T.isWebGLCubeRenderTarget?(Array.isArray(Xe[U])?F=Xe[U][H]:F=Xe[U],le=!0):T.samples>0&&A.useMultisampledRTT(T)===!1?F=pe.get(T).__webglMultisampledFramebuffer:Array.isArray(Xe)?F=Xe[H]:F=Xe,P.copy(T.viewport),D.copy(T.scissor),k=T.scissorTest}else P.copy(be).multiplyScalar(V).floor(),D.copy(He).multiplyScalar(V).floor(),k=Je;if(ue.bindFramebuffer(I.FRAMEBUFFER,F)&&W&&ue.drawBuffers(T,F),ue.viewport(P),ue.scissor(D),ue.setScissorTest(k),le){const Le=pe.get(T.texture);I.framebufferTexture2D(I.FRAMEBUFFER,I.COLOR_ATTACHMENT0,I.TEXTURE_CUBE_MAP_POSITIVE_X+U,Le.__webglTexture,H)}else if(ye){const Le=pe.get(T.texture),Ge=U||0;I.framebufferTextureLayer(I.FRAMEBUFFER,I.COLOR_ATTACHMENT0,Le.__webglTexture,H||0,Ge)}_=-1},this.readRenderTargetPixels=function(T,U,H,W,F,le,ye){if(!(T&&T.isWebGLRenderTarget)){console.error("THREE.WebGLRenderer.readRenderTargetPixels: renderTarget is not THREE.WebGLRenderTarget.");return}let Ie=pe.get(T).__webglFramebuffer;if(T.isWebGLCubeRenderTarget&&ye!==void 0&&(Ie=Ie[ye]),Ie){ue.bindFramebuffer(I.FRAMEBUFFER,Ie);try{const Le=T.texture,Ge=Le.format,Xe=Le.type;if(!we.textureFormatReadable(Ge)){console.error("THREE.WebGLRenderer.readRenderTargetPixels: renderTarget is not in RGBA or implementation defined format.");return}if(!we.textureTypeReadable(Xe)){console.error("THREE.WebGLRenderer.readRenderTargetPixels: renderTarget is not in UnsignedByteType or implementation defined type.");return}U>=0&&U<=T.width-W&&H>=0&&H<=T.height-F&&I.readPixels(U,H,W,F,Ye.convert(Ge),Ye.convert(Xe),le)}finally{const Le=L!==null?pe.get(L).__webglFramebuffer:null;ue.bindFramebuffer(I.FRAMEBUFFER,Le)}}},this.readRenderTargetPixelsAsync=async function(T,U,H,W,F,le,ye){if(!(T&&T.isWebGLRenderTarget))throw new Error("THREE.WebGLRenderer.readRenderTargetPixels: renderTarget is not THREE.WebGLRenderTarget.");let Ie=pe.get(T).__webglFramebuffer;if(T.isWebGLCubeRenderTarget&&ye!==void 0&&(Ie=Ie[ye]),Ie){const Le=T.texture,Ge=Le.format,Xe=Le.type;if(!we.textureFormatReadable(Ge))throw new Error("THREE.WebGLRenderer.readRenderTargetPixelsAsync: renderTarget is not in RGBA or implementation defined format.");if(!we.textureTypeReadable(Xe))throw new Error("THREE.WebGLRenderer.readRenderTargetPixelsAsync: renderTarget is not in UnsignedByteType or implementation defined type.");if(U>=0&&U<=T.width-W&&H>=0&&H<=T.height-F){ue.bindFramebuffer(I.FRAMEBUFFER,Ie);const Pe=I.createBuffer();I.bindBuffer(I.PIXEL_PACK_BUFFER,Pe),I.bufferData(I.PIXEL_PACK_BUFFER,le.byteLength,I.STREAM_READ),I.readPixels(U,H,W,F,Ye.convert(Ge),Ye.convert(Xe),0);const $e=L!==null?pe.get(L).__webglFramebuffer:null;ue.bindFramebuffer(I.FRAMEBUFFER,$e);const ct=I.fenceSync(I.SYNC_GPU_COMMANDS_COMPLETE,0);return I.flush(),await Bd(I,ct,4),I.bindBuffer(I.PIXEL_PACK_BUFFER,Pe),I.getBufferSubData(I.PIXEL_PACK_BUFFER,0,le),I.deleteBuffer(Pe),I.deleteSync(ct),le}else throw new Error("THREE.WebGLRenderer.readRenderTargetPixelsAsync: requested read bounds are out of range.")}},this.copyFramebufferToTexture=function(T,U=null,H=0){T.isTexture!==!0&&(Is("WebGLRenderer: copyFramebufferToTexture function signature has changed."),U=arguments[0]||null,T=arguments[1]);const W=Math.pow(2,-H),F=Math.floor(T.image.width*W),le=Math.floor(T.image.height*W),ye=U!==null?U.x:0,Ie=U!==null?U.y:0;A.setTexture2D(T,0),I.copyTexSubImage2D(I.TEXTURE_2D,H,0,0,ye,Ie,F,le),ue.unbindTexture()},this.copyTextureToTexture=function(T,U,H=null,W=null,F=0){T.isTexture!==!0&&(Is("WebGLRenderer: copyTextureToTexture function signature has changed."),W=arguments[0]||null,T=arguments[1],U=arguments[2],F=arguments[3]||0,H=null);let le,ye,Ie,Le,Ge,Xe,Pe,$e,ct;const ht=T.isCompressedTexture?T.mipmaps[F]:T.image;H!==null?(le=H.max.x-H.min.x,ye=H.max.y-H.min.y,Ie=H.isBox3?H.max.z-H.min.z:1,Le=H.min.x,Ge=H.min.y,Xe=H.isBox3?H.min.z:0):(le=ht.width,ye=ht.height,Ie=ht.depth||1,Le=0,Ge=0,Xe=0),W!==null?(Pe=W.x,$e=W.y,ct=W.z):(Pe=0,$e=0,ct=0);const Ht=Ye.convert(U.format),it=Ye.convert(U.type);let De;U.isData3DTexture?(A.setTexture3D(U,0),De=I.TEXTURE_3D):U.isDataArrayTexture||U.isCompressedArrayTexture?(A.setTexture2DArray(U,0),De=I.TEXTURE_2D_ARRAY):(A.setTexture2D(U,0),De=I.TEXTURE_2D),I.pixelStorei(I.UNPACK_FLIP_Y_WEBGL,U.flipY),I.pixelStorei(I.UNPACK_PREMULTIPLY_ALPHA_WEBGL,U.premultiplyAlpha),I.pixelStorei(I.UNPACK_ALIGNMENT,U.unpackAlignment);const Ai=I.getParameter(I.UNPACK_ROW_LENGTH),nt=I.getParameter(I.UNPACK_IMAGE_HEIGHT),ci=I.getParameter(I.UNPACK_SKIP_PIXELS),Sn=I.getParameter(I.UNPACK_SKIP_ROWS),qt=I.getParameter(I.UNPACK_SKIP_IMAGES);I.pixelStorei(I.UNPACK_ROW_LENGTH,ht.width),I.pixelStorei(I.UNPACK_IMAGE_HEIGHT,ht.height),I.pixelStorei(I.UNPACK_SKIP_PIXELS,Le),I.pixelStorei(I.UNPACK_SKIP_ROWS,Ge),I.pixelStorei(I.UNPACK_SKIP_IMAGES,Xe);const ms=T.isDataArrayTexture||T.isData3DTexture,ut=U.isDataArrayTexture||U.isData3DTexture;if(T.isRenderTargetTexture||T.isDepthTexture){const gi=pe.get(T),gs=pe.get(U),$t=pe.get(gi.__renderTarget),Hi=pe.get(gs.__renderTarget);ue.bindFramebuffer(I.READ_FRAMEBUFFER,$t.__webglFramebuffer),ue.bindFramebuffer(I.DRAW_FRAMEBUFFER,Hi.__webglFramebuffer);for(let Wi=0;Wi<Ie;Wi++)ms&&I.framebufferTextureLayer(I.READ_FRAMEBUFFER,I.COLOR_ATTACHMENT0,pe.get(T).__webglTexture,F,Xe+Wi),T.isDepthTexture?(ut&&I.framebufferTextureLayer(I.DRAW_FRAMEBUFFER,I.COLOR_ATTACHMENT0,pe.get(U).__webglTexture,F,ct+Wi),I.blitFramebuffer(Le,Ge,le,ye,Pe,$e,le,ye,I.DEPTH_BUFFER_BIT,I.NEAREST)):ut?I.copyTexSubImage3D(De,F,Pe,$e,ct+Wi,Le,Ge,le,ye):I.copyTexSubImage2D(De,F,Pe,$e,ct+Wi,Le,Ge,le,ye);ue.bindFramebuffer(I.READ_FRAMEBUFFER,null),ue.bindFramebuffer(I.DRAW_FRAMEBUFFER,null)}else ut?T.isDataTexture||T.isData3DTexture?I.texSubImage3D(De,F,Pe,$e,ct,le,ye,Ie,Ht,it,ht.data):U.isCompressedArrayTexture?I.compressedTexSubImage3D(De,F,Pe,$e,ct,le,ye,Ie,Ht,ht.data):I.texSubImage3D(De,F,Pe,$e,ct,le,ye,Ie,Ht,it,ht):T.isDataTexture?I.texSubImage2D(I.TEXTURE_2D,F,Pe,$e,le,ye,Ht,it,ht.data):T.isCompressedTexture?I.compressedTexSubImage2D(I.TEXTURE_2D,F,Pe,$e,ht.width,ht.height,Ht,ht.data):I.texSubImage2D(I.TEXTURE_2D,F,Pe,$e,le,ye,Ht,it,ht);I.pixelStorei(I.UNPACK_ROW_LENGTH,Ai),I.pixelStorei(I.UNPACK_IMAGE_HEIGHT,nt),I.pixelStorei(I.UNPACK_SKIP_PIXELS,ci),I.pixelStorei(I.UNPACK_SKIP_ROWS,Sn),I.pixelStorei(I.UNPACK_SKIP_IMAGES,qt),F===0&&U.generateMipmaps&&I.generateMipmap(De),ue.unbindTexture()},this.copyTextureToTexture3D=function(T,U,H=null,W=null,F=0){return T.isTexture!==!0&&(Is("WebGLRenderer: copyTextureToTexture3D function signature has changed."),H=arguments[0]||null,W=arguments[1]||null,T=arguments[2],U=arguments[3],F=arguments[4]||0),Is('WebGLRenderer: copyTextureToTexture3D function has been deprecated. Use "copyTextureToTexture" instead.'),this.copyTextureToTexture(T,U,H,W,F)},this.initRenderTarget=function(T){pe.get(T).__webglFramebuffer===void 0&&A.setupRenderTarget(T)},this.initTexture=function(T){T.isCubeTexture?A.setTextureCube(T,0):T.isData3DTexture?A.setTexture3D(T,0):T.isDataArrayTexture||T.isCompressedArrayTexture?A.setTexture2DArray(T,0):A.setTexture2D(T,0),ue.unbindTexture()},this.resetState=function(){E=0,C=0,L=null,ue.reset(),lt.reset()},typeof __THREE_DEVTOOLS__<"u"&&__THREE_DEVTOOLS__.dispatchEvent(new CustomEvent("observe",{detail:this}))}get coordinateSystem(){return Fi}get outputColorSpace(){return this._outputColorSpace}set outputColorSpace(e){this._outputColorSpace=e;const t=this.getContext();t.drawingBufferColorspace=je._getDrawingBufferColorSpace(e),t.unpackColorSpace=je._getUnpackColorSpace()}}class cl{constructor(e,t=25e-5){this.isFogExp2=!0,this.name="",this.color=new ge(e),this.density=t}clone(){return new cl(this.color,this.density)}toJSON(){return{type:"FogExp2",name:this.name,color:this.color.getHex(),density:this.density}}}class iu extends ft{constructor(){super(),this.isScene=!0,this.type="Scene",this.background=null,this.environment=null,this.fog=null,this.backgroundBlurriness=0,this.backgroundIntensity=1,this.backgroundRotation=new oi,this.environmentIntensity=1,this.environmentRotation=new oi,this.overrideMaterial=null,typeof __THREE_DEVTOOLS__<"u"&&__THREE_DEVTOOLS__.dispatchEvent(new CustomEvent("observe",{detail:this}))}copy(e,t){return super.copy(e,t),e.background!==null&&(this.background=e.background.clone()),e.environment!==null&&(this.environment=e.environment.clone()),e.fog!==null&&(this.fog=e.fog.clone()),this.backgroundBlurriness=e.backgroundBlurriness,this.backgroundIntensity=e.backgroundIntensity,this.backgroundRotation.copy(e.backgroundRotation),this.environmentIntensity=e.environmentIntensity,this.environmentRotation.copy(e.environmentRotation),e.overrideMaterial!==null&&(this.overrideMaterial=e.overrideMaterial.clone()),this.matrixAutoUpdate=e.matrixAutoUpdate,this}toJSON(e){const t=super.toJSON(e);return this.fog!==null&&(t.object.fog=this.fog.toJSON()),this.backgroundBlurriness>0&&(t.object.backgroundBlurriness=this.backgroundBlurriness),this.backgroundIntensity!==1&&(t.object.backgroundIntensity=this.backgroundIntensity),t.object.backgroundRotation=this.backgroundRotation.toArray(),this.environmentIntensity!==1&&(t.object.environmentIntensity=this.environmentIntensity),t.object.environmentRotation=this.environmentRotation.toArray(),t}}class nu{constructor(e,t){this.isInterleavedBuffer=!0,this.array=e,this.stride=t,this.count=e!==void 0?e.length/t:0,this.usage=No,this.updateRanges=[],this.version=0,this.uuid=ai()}onUploadCallback(){}set needsUpdate(e){e===!0&&this.version++}setUsage(e){return this.usage=e,this}addUpdateRange(e,t){this.updateRanges.push({start:e,count:t})}clearUpdateRanges(){this.updateRanges.length=0}copy(e){return this.array=new e.array.constructor(e.array),this.count=e.count,this.stride=e.stride,this.usage=e.usage,this}copyAt(e,t,i){e*=this.stride,i*=t.stride;for(let n=0,s=this.stride;n<s;n++)this.array[e+n]=t.array[i+n];return this}set(e,t=0){return this.array.set(e,t),this}clone(e){e.arrayBuffers===void 0&&(e.arrayBuffers={}),this.array.buffer._uuid===void 0&&(this.array.buffer._uuid=ai()),e.arrayBuffers[this.array.buffer._uuid]===void 0&&(e.arrayBuffers[this.array.buffer._uuid]=this.array.slice(0).buffer);const t=new this.array.constructor(e.arrayBuffers[this.array.buffer._uuid]),i=new this.constructor(t,this.stride);return i.setUsage(this.usage),i}onUpload(e){return this.onUploadCallback=e,this}toJSON(e){return e.arrayBuffers===void 0&&(e.arrayBuffers={}),this.array.buffer._uuid===void 0&&(this.array.buffer._uuid=ai()),e.arrayBuffers[this.array.buffer._uuid]===void 0&&(e.arrayBuffers[this.array.buffer._uuid]=Array.from(new Uint32Array(this.array.buffer))),{uuid:this.uuid,buffer:this.array.buffer._uuid,type:this.array.constructor.name,stride:this.stride}}}const Bt=new y;class Vs{constructor(e,t,i,n=!1){this.isInterleavedBufferAttribute=!0,this.name="",this.data=e,this.itemSize=t,this.offset=i,this.normalized=n}get count(){return this.data.count}get array(){return this.data.array}set needsUpdate(e){this.data.needsUpdate=e}applyMatrix4(e){for(let t=0,i=this.data.count;t<i;t++)Bt.fromBufferAttribute(this,t),Bt.applyMatrix4(e),this.setXYZ(t,Bt.x,Bt.y,Bt.z);return this}applyNormalMatrix(e){for(let t=0,i=this.count;t<i;t++)Bt.fromBufferAttribute(this,t),Bt.applyNormalMatrix(e),this.setXYZ(t,Bt.x,Bt.y,Bt.z);return this}transformDirection(e){for(let t=0,i=this.count;t<i;t++)Bt.fromBufferAttribute(this,t),Bt.transformDirection(e),this.setXYZ(t,Bt.x,Bt.y,Bt.z);return this}getComponent(e,t){let i=this.array[e*this.data.stride+this.offset+t];return this.normalized&&(i=fi(i,this.array)),i}setComponent(e,t,i){return this.normalized&&(i=ot(i,this.array)),this.data.array[e*this.data.stride+this.offset+t]=i,this}setX(e,t){return this.normalized&&(t=ot(t,this.array)),this.data.array[e*this.data.stride+this.offset]=t,this}setY(e,t){return this.normalized&&(t=ot(t,this.array)),this.data.array[e*this.data.stride+this.offset+1]=t,this}setZ(e,t){return this.normalized&&(t=ot(t,this.array)),this.data.array[e*this.data.stride+this.offset+2]=t,this}setW(e,t){return this.normalized&&(t=ot(t,this.array)),this.data.array[e*this.data.stride+this.offset+3]=t,this}getX(e){let t=this.data.array[e*this.data.stride+this.offset];return this.normalized&&(t=fi(t,this.array)),t}getY(e){let t=this.data.array[e*this.data.stride+this.offset+1];return this.normalized&&(t=fi(t,this.array)),t}getZ(e){let t=this.data.array[e*this.data.stride+this.offset+2];return this.normalized&&(t=fi(t,this.array)),t}getW(e){let t=this.data.array[e*this.data.stride+this.offset+3];return this.normalized&&(t=fi(t,this.array)),t}setXY(e,t,i){return e=e*this.data.stride+this.offset,this.normalized&&(t=ot(t,this.array),i=ot(i,this.array)),this.data.array[e+0]=t,this.data.array[e+1]=i,this}setXYZ(e,t,i,n){return e=e*this.data.stride+this.offset,this.normalized&&(t=ot(t,this.array),i=ot(i,this.array),n=ot(n,this.array)),this.data.array[e+0]=t,this.data.array[e+1]=i,this.data.array[e+2]=n,this}setXYZW(e,t,i,n,s){return e=e*this.data.stride+this.offset,this.normalized&&(t=ot(t,this.array),i=ot(i,this.array),n=ot(n,this.array),s=ot(s,this.array)),this.data.array[e+0]=t,this.data.array[e+1]=i,this.data.array[e+2]=n,this.data.array[e+3]=s,this}clone(e){if(e===void 0){console.log("THREE.InterleavedBufferAttribute.clone(): Cloning an interleaved buffer attribute will de-interleave buffer data.");const t=[];for(let i=0;i<this.count;i++){const n=i*this.data.stride+this.offset;for(let s=0;s<this.itemSize;s++)t.push(this.data.array[n+s])}return new Mt(new this.array.constructor(t),this.itemSize,this.normalized)}else return e.interleavedBuffers===void 0&&(e.interleavedBuffers={}),e.interleavedBuffers[this.data.uuid]===void 0&&(e.interleavedBuffers[this.data.uuid]=this.data.clone(e)),new Vs(e.interleavedBuffers[this.data.uuid],this.itemSize,this.offset,this.normalized)}toJSON(e){if(e===void 0){console.log("THREE.InterleavedBufferAttribute.toJSON(): Serializing an interleaved buffer attribute will de-interleave buffer data.");const t=[];for(let i=0;i<this.count;i++){const n=i*this.data.stride+this.offset;for(let s=0;s<this.itemSize;s++)t.push(this.data.array[n+s])}return{itemSize:this.itemSize,type:this.array.constructor.name,array:t,normalized:this.normalized}}else return e.interleavedBuffers===void 0&&(e.interleavedBuffers={}),e.interleavedBuffers[this.data.uuid]===void 0&&(e.interleavedBuffers[this.data.uuid]=this.data.toJSON(e)),{isInterleavedBufferAttribute:!0,itemSize:this.itemSize,data:this.data.uuid,offset:this.offset,normalized:this.normalized}}}class su extends mi{static get type(){return"SpriteMaterial"}constructor(e){super(),this.isSpriteMaterial=!0,this.color=new ge(16777215),this.map=null,this.alphaMap=null,this.rotation=0,this.sizeAttenuation=!0,this.transparent=!0,this.fog=!0,this.setValues(e)}copy(e){return super.copy(e),this.color.copy(e.color),this.map=e.map,this.alphaMap=e.alphaMap,this.rotation=e.rotation,this.sizeAttenuation=e.sizeAttenuation,this.fog=e.fog,this}}let On;const Ms=new y,kn=new y,zn=new y,Gn=new Q,ws=new Q,ru=new Oe,xr=new y,Ss=new y,_r=new y,Cc=new Q,Fa=new Q,Rc=new Q;class K0 extends ft{constructor(e=new su){if(super(),this.isSprite=!0,this.type="Sprite",On===void 0){On=new vt;const t=new Float32Array([-.5,-.5,0,0,0,.5,-.5,0,1,0,.5,.5,0,1,1,-.5,.5,0,0,1]),i=new nu(t,5);On.setIndex([0,1,2,0,2,3]),On.setAttribute("position",new Vs(i,3,0,!1)),On.setAttribute("uv",new Vs(i,2,3,!1))}this.geometry=On,this.material=e,this.center=new Q(.5,.5)}raycast(e,t){e.camera===null&&console.error('THREE.Sprite: "Raycaster.camera" needs to be set in order to raycast against sprites.'),kn.setFromMatrixScale(this.matrixWorld),ru.copy(e.camera.matrixWorld),this.modelViewMatrix.multiplyMatrices(e.camera.matrixWorldInverse,this.matrixWorld),zn.setFromMatrixPosition(this.modelViewMatrix),e.camera.isPerspectiveCamera&&this.material.sizeAttenuation===!1&&kn.multiplyScalar(-zn.z);const i=this.material.rotation;let n,s;i!==0&&(s=Math.cos(i),n=Math.sin(i));const a=this.center;yr(xr.set(-.5,-.5,0),zn,a,kn,n,s),yr(Ss.set(.5,-.5,0),zn,a,kn,n,s),yr(_r.set(.5,.5,0),zn,a,kn,n,s),Cc.set(0,0),Fa.set(1,0),Rc.set(1,1);let o=e.ray.intersectTriangle(xr,Ss,_r,!1,Ms);if(o===null&&(yr(Ss.set(-.5,.5,0),zn,a,kn,n,s),Fa.set(0,1),o=e.ray.intersectTriangle(xr,_r,Ss,!1,Ms),o===null))return;const l=e.ray.origin.distanceTo(Ms);l<e.near||l>e.far||t.push({distance:l,point:Ms.clone(),uv:ni.getInterpolation(Ms,xr,Ss,_r,Cc,Fa,Rc,new Q),face:null,object:this})}copy(e,t){return super.copy(e,t),e.center!==void 0&&this.center.copy(e.center),this.material=e.material,this}}function yr(r,e,t,i,n,s){Gn.subVectors(r,t).addScalar(.5).multiply(i),n!==void 0?(ws.x=s*Gn.x-n*Gn.y,ws.y=n*Gn.x+s*Gn.y):ws.copy(Gn),r.copy(e),r.x+=ws.x,r.y+=ws.y,r.applyMatrix4(ru)}const Ic=new y,Lc=new tt,Pc=new tt,j0=new y,Dc=new Oe,Mr=new y,Ba=new Mi,Nc=new Oe,Oa=new qs;class J0 extends Fe{constructor(e,t){super(e,t),this.isSkinnedMesh=!0,this.type="SkinnedMesh",this.bindMode=Nl,this.bindMatrix=new Oe,this.bindMatrixInverse=new Oe,this.boundingBox=null,this.boundingSphere=null}computeBoundingBox(){const e=this.geometry;this.boundingBox===null&&(this.boundingBox=new Gi),this.boundingBox.makeEmpty();const t=e.getAttribute("position");for(let i=0;i<t.count;i++)this.getVertexPosition(i,Mr),this.boundingBox.expandByPoint(Mr)}computeBoundingSphere(){const e=this.geometry;this.boundingSphere===null&&(this.boundingSphere=new Mi),this.boundingSphere.makeEmpty();const t=e.getAttribute("position");for(let i=0;i<t.count;i++)this.getVertexPosition(i,Mr),this.boundingSphere.expandByPoint(Mr)}copy(e,t){return super.copy(e,t),this.bindMode=e.bindMode,this.bindMatrix.copy(e.bindMatrix),this.bindMatrixInverse.copy(e.bindMatrixInverse),this.skeleton=e.skeleton,e.boundingBox!==null&&(this.boundingBox=e.boundingBox.clone()),e.boundingSphere!==null&&(this.boundingSphere=e.boundingSphere.clone()),this}raycast(e,t){const i=this.material,n=this.matrixWorld;i!==void 0&&(this.boundingSphere===null&&this.computeBoundingSphere(),Ba.copy(this.boundingSphere),Ba.applyMatrix4(n),e.ray.intersectsSphere(Ba)!==!1&&(Nc.copy(n).invert(),Oa.copy(e.ray).applyMatrix4(Nc),!(this.boundingBox!==null&&Oa.intersectsBox(this.boundingBox)===!1)&&this._computeIntersections(e,t,Oa)))}getVertexPosition(e,t){return super.getVertexPosition(e,t),this.applyBoneTransform(e,t),t}bind(e,t){this.skeleton=e,t===void 0&&(this.updateMatrixWorld(!0),this.skeleton.calculateInverses(),t=this.matrixWorld),this.bindMatrix.copy(t),this.bindMatrixInverse.copy(t).invert()}pose(){this.skeleton.pose()}normalizeSkinWeights(){const e=new tt,t=this.geometry.attributes.skinWeight;for(let i=0,n=t.count;i<n;i++){e.fromBufferAttribute(t,i);const s=1/e.manhattanLength();s!==1/0?e.multiplyScalar(s):e.set(1,0,0,0),t.setXYZW(i,e.x,e.y,e.z,e.w)}}updateMatrixWorld(e){super.updateMatrixWorld(e),this.bindMode===Nl?this.bindMatrixInverse.copy(this.matrixWorld).invert():this.bindMode===rd?this.bindMatrixInverse.copy(this.bindMatrix).invert():console.warn("THREE.SkinnedMesh: Unrecognized bindMode: "+this.bindMode)}applyBoneTransform(e,t){const i=this.skeleton,n=this.geometry;Lc.fromBufferAttribute(n.attributes.skinIndex,e),Pc.fromBufferAttribute(n.attributes.skinWeight,e),Ic.copy(t).applyMatrix4(this.bindMatrix),t.set(0,0,0);for(let s=0;s<4;s++){const a=Pc.getComponent(s);if(a!==0){const o=Lc.getComponent(s);Dc.multiplyMatrices(i.bones[o].matrixWorld,i.boneInverses[o]),t.addScaledVector(j0.copy(Ic).applyMatrix4(Dc),a)}}return t.applyMatrix4(this.bindMatrixInverse)}}class au extends ft{constructor(){super(),this.isBone=!0,this.type="Bone"}}class ou extends wt{constructor(e=null,t=1,i=1,n,s,a,o,l,c=Rt,h=Rt,d,u){super(null,a,o,l,c,h,n,s,d,u),this.isDataTexture=!0,this.image={data:e,width:t,height:i},this.generateMipmaps=!1,this.flipY=!1,this.unpackAlignment=1}}const Uc=new Oe,Q0=new Oe;class hl{constructor(e=[],t=[]){this.uuid=ai(),this.bones=e.slice(0),this.boneInverses=t,this.boneMatrices=null,this.boneTexture=null,this.init()}init(){const e=this.bones,t=this.boneInverses;if(this.boneMatrices=new Float32Array(e.length*16),t.length===0)this.calculateInverses();else if(e.length!==t.length){console.warn("THREE.Skeleton: Number of inverse bone matrices does not match amount of bones."),this.boneInverses=[];for(let i=0,n=this.bones.length;i<n;i++)this.boneInverses.push(new Oe)}}calculateInverses(){this.boneInverses.length=0;for(let e=0,t=this.bones.length;e<t;e++){const i=new Oe;this.bones[e]&&i.copy(this.bones[e].matrixWorld).invert(),this.boneInverses.push(i)}}pose(){for(let e=0,t=this.bones.length;e<t;e++){const i=this.bones[e];i&&i.matrixWorld.copy(this.boneInverses[e]).invert()}for(let e=0,t=this.bones.length;e<t;e++){const i=this.bones[e];i&&(i.parent&&i.parent.isBone?(i.matrix.copy(i.parent.matrixWorld).invert(),i.matrix.multiply(i.matrixWorld)):i.matrix.copy(i.matrixWorld),i.matrix.decompose(i.position,i.quaternion,i.scale))}}update(){const e=this.bones,t=this.boneInverses,i=this.boneMatrices,n=this.boneTexture;for(let s=0,a=e.length;s<a;s++){const o=e[s]?e[s].matrixWorld:Q0;Uc.multiplyMatrices(o,t[s]),Uc.toArray(i,s*16)}n!==null&&(n.needsUpdate=!0)}clone(){return new hl(this.bones,this.boneInverses)}computeBoneTexture(){let e=Math.sqrt(this.bones.length*4);e=Math.ceil(e/4)*4,e=Math.max(e,4);const t=new Float32Array(e*e*4);t.set(this.boneMatrices);const i=new ou(t,e,e,si,pi);return i.needsUpdate=!0,this.boneMatrices=t,this.boneTexture=i,this}getBoneByName(e){for(let t=0,i=this.bones.length;t<i;t++){const n=this.bones[t];if(n.name===e)return n}}dispose(){this.boneTexture!==null&&(this.boneTexture.dispose(),this.boneTexture=null)}fromJSON(e,t){this.uuid=e.uuid;for(let i=0,n=e.bones.length;i<n;i++){const s=e.bones[i];let a=t[s];a===void 0&&(console.warn("THREE.Skeleton: No bone found with UUID:",s),a=new au),this.bones.push(a),this.boneInverses.push(new Oe().fromArray(e.boneInverses[i]))}return this.init(),this}toJSON(){const e={metadata:{version:4.6,type:"Skeleton",generator:"Skeleton.toJSON"},bones:[],boneInverses:[]};e.uuid=this.uuid;const t=this.bones,i=this.boneInverses;for(let n=0,s=t.length;n<s;n++){const a=t[n];e.bones.push(a.uuid);const o=i[n];e.boneInverses.push(o.toArray())}return e}}class Bo extends Mt{constructor(e,t,i,n=1){super(e,t,i),this.isInstancedBufferAttribute=!0,this.meshPerAttribute=n}copy(e){return super.copy(e),this.meshPerAttribute=e.meshPerAttribute,this}toJSON(){const e=super.toJSON();return e.meshPerAttribute=this.meshPerAttribute,e.isInstancedBufferAttribute=!0,e}}const Hn=new Oe,Fc=new Oe,wr=[],Bc=new Gi,$0=new Oe,bs=new Fe,Ts=new Mi;class lu extends Fe{constructor(e,t,i){super(e,t),this.isInstancedMesh=!0,this.instanceMatrix=new Bo(new Float32Array(i*16),16),this.instanceColor=null,this.morphTexture=null,this.count=i,this.boundingBox=null,this.boundingSphere=null;for(let n=0;n<i;n++)this.setMatrixAt(n,$0)}computeBoundingBox(){const e=this.geometry,t=this.count;this.boundingBox===null&&(this.boundingBox=new Gi),e.boundingBox===null&&e.computeBoundingBox(),this.boundingBox.makeEmpty();for(let i=0;i<t;i++)this.getMatrixAt(i,Hn),Bc.copy(e.boundingBox).applyMatrix4(Hn),this.boundingBox.union(Bc)}computeBoundingSphere(){const e=this.geometry,t=this.count;this.boundingSphere===null&&(this.boundingSphere=new Mi),e.boundingSphere===null&&e.computeBoundingSphere(),this.boundingSphere.makeEmpty();for(let i=0;i<t;i++)this.getMatrixAt(i,Hn),Ts.copy(e.boundingSphere).applyMatrix4(Hn),this.boundingSphere.union(Ts)}copy(e,t){return super.copy(e,t),this.instanceMatrix.copy(e.instanceMatrix),e.morphTexture!==null&&(this.morphTexture=e.morphTexture.clone()),e.instanceColor!==null&&(this.instanceColor=e.instanceColor.clone()),this.count=e.count,e.boundingBox!==null&&(this.boundingBox=e.boundingBox.clone()),e.boundingSphere!==null&&(this.boundingSphere=e.boundingSphere.clone()),this}getColorAt(e,t){t.fromArray(this.instanceColor.array,e*3)}getMatrixAt(e,t){t.fromArray(this.instanceMatrix.array,e*16)}getMorphAt(e,t){const i=t.morphTargetInfluences,n=this.morphTexture.source.data.data,s=i.length+1,a=e*s+1;for(let o=0;o<i.length;o++)i[o]=n[a+o]}raycast(e,t){const i=this.matrixWorld,n=this.count;if(bs.geometry=this.geometry,bs.material=this.material,bs.material!==void 0&&(this.boundingSphere===null&&this.computeBoundingSphere(),Ts.copy(this.boundingSphere),Ts.applyMatrix4(i),e.ray.intersectsSphere(Ts)!==!1))for(let s=0;s<n;s++){this.getMatrixAt(s,Hn),Fc.multiplyMatrices(i,Hn),bs.matrixWorld=Fc,bs.raycast(e,wr);for(let a=0,o=wr.length;a<o;a++){const l=wr[a];l.instanceId=s,l.object=this,t.push(l)}wr.length=0}}setColorAt(e,t){this.instanceColor===null&&(this.instanceColor=new Bo(new Float32Array(this.instanceMatrix.count*3).fill(1),3)),t.toArray(this.instanceColor.array,e*3)}setMatrixAt(e,t){t.toArray(this.instanceMatrix.array,e*16)}setMorphAt(e,t){const i=t.morphTargetInfluences,n=i.length+1;this.morphTexture===null&&(this.morphTexture=new ou(new Float32Array(n*this.count),n,this.count,el,pi));const s=this.morphTexture.source.data.data;let a=0;for(let c=0;c<i.length;c++)a+=i[c];const o=this.geometry.morphTargetsRelative?1:1-a,l=n*e;s[l]=o,s.set(i,l+1)}updateMorphTargets(){}dispose(){return this.dispatchEvent({type:"dispose"}),this.morphTexture!==null&&(this.morphTexture.dispose(),this.morphTexture=null),this}}class cu extends mi{static get type(){return"LineBasicMaterial"}constructor(e){super(),this.isLineBasicMaterial=!0,this.color=new ge(16777215),this.map=null,this.linewidth=1,this.linecap="round",this.linejoin="round",this.fog=!0,this.setValues(e)}copy(e){return super.copy(e),this.color.copy(e.color),this.map=e.map,this.linewidth=e.linewidth,this.linecap=e.linecap,this.linejoin=e.linejoin,this.fog=e.fog,this}}const Zr=new y,qr=new y,Oc=new Oe,As=new qs,Sr=new Mi,ka=new y,kc=new y;class ul extends ft{constructor(e=new vt,t=new cu){super(),this.isLine=!0,this.type="Line",this.geometry=e,this.material=t,this.updateMorphTargets()}copy(e,t){return super.copy(e,t),this.material=Array.isArray(e.material)?e.material.slice():e.material,this.geometry=e.geometry,this}computeLineDistances(){const e=this.geometry;if(e.index===null){const t=e.attributes.position,i=[0];for(let n=1,s=t.count;n<s;n++)Zr.fromBufferAttribute(t,n-1),qr.fromBufferAttribute(t,n),i[n]=i[n-1],i[n]+=Zr.distanceTo(qr);e.setAttribute("lineDistance",new et(i,1))}else console.warn("THREE.Line.computeLineDistances(): Computation only possible with non-indexed BufferGeometry.");return this}raycast(e,t){const i=this.geometry,n=this.matrixWorld,s=e.params.Line.threshold,a=i.drawRange;if(i.boundingSphere===null&&i.computeBoundingSphere(),Sr.copy(i.boundingSphere),Sr.applyMatrix4(n),Sr.radius+=s,e.ray.intersectsSphere(Sr)===!1)return;Oc.copy(n).invert(),As.copy(e.ray).applyMatrix4(Oc);const o=s/((this.scale.x+this.scale.y+this.scale.z)/3),l=o*o,c=this.isLineSegments?2:1,h=i.index,u=i.attributes.position;if(h!==null){const f=Math.max(0,a.start),g=Math.min(h.count,a.start+a.count);for(let v=f,m=g-1;v<m;v+=c){const p=h.getX(v),w=h.getX(v+1),M=br(this,e,As,l,p,w);M&&t.push(M)}if(this.isLineLoop){const v=h.getX(g-1),m=h.getX(f),p=br(this,e,As,l,v,m);p&&t.push(p)}}else{const f=Math.max(0,a.start),g=Math.min(u.count,a.start+a.count);for(let v=f,m=g-1;v<m;v+=c){const p=br(this,e,As,l,v,v+1);p&&t.push(p)}if(this.isLineLoop){const v=br(this,e,As,l,g-1,f);v&&t.push(v)}}}updateMorphTargets(){const t=this.geometry.morphAttributes,i=Object.keys(t);if(i.length>0){const n=t[i[0]];if(n!==void 0){this.morphTargetInfluences=[],this.morphTargetDictionary={};for(let s=0,a=n.length;s<a;s++){const o=n[s].name||String(s);this.morphTargetInfluences.push(0),this.morphTargetDictionary[o]=s}}}}}function br(r,e,t,i,n,s){const a=r.geometry.attributes.position;if(Zr.fromBufferAttribute(a,n),qr.fromBufferAttribute(a,s),t.distanceSqToSegment(Zr,qr,ka,kc)>i)return;ka.applyMatrix4(r.matrixWorld);const l=e.ray.origin.distanceTo(ka);if(!(l<e.near||l>e.far))return{distance:l,point:kc.clone().applyMatrix4(r.matrixWorld),index:n,face:null,faceIndex:null,barycoord:null,object:r}}const zc=new y,Gc=new y;class ev extends ul{constructor(e,t){super(e,t),this.isLineSegments=!0,this.type="LineSegments"}computeLineDistances(){const e=this.geometry;if(e.index===null){const t=e.attributes.position,i=[];for(let n=0,s=t.count;n<s;n+=2)zc.fromBufferAttribute(t,n),Gc.fromBufferAttribute(t,n+1),i[n]=n===0?0:i[n-1],i[n+1]=i[n]+zc.distanceTo(Gc);e.setAttribute("lineDistance",new et(i,1))}else console.warn("THREE.LineSegments.computeLineDistances(): Computation only possible with non-indexed BufferGeometry.");return this}}class tv extends ul{constructor(e,t){super(e,t),this.isLineLoop=!0,this.type="LineLoop"}}class ta extends mi{static get type(){return"PointsMaterial"}constructor(e){super(),this.isPointsMaterial=!0,this.color=new ge(16777215),this.map=null,this.alphaMap=null,this.size=1,this.sizeAttenuation=!0,this.fog=!0,this.setValues(e)}copy(e){return super.copy(e),this.color.copy(e.color),this.map=e.map,this.alphaMap=e.alphaMap,this.size=e.size,this.sizeAttenuation=e.sizeAttenuation,this.fog=e.fog,this}}const Hc=new Oe,Oo=new qs,Tr=new Mi,Ar=new y;class dl extends ft{constructor(e=new vt,t=new ta){super(),this.isPoints=!0,this.type="Points",this.geometry=e,this.material=t,this.updateMorphTargets()}copy(e,t){return super.copy(e,t),this.material=Array.isArray(e.material)?e.material.slice():e.material,this.geometry=e.geometry,this}raycast(e,t){const i=this.geometry,n=this.matrixWorld,s=e.params.Points.threshold,a=i.drawRange;if(i.boundingSphere===null&&i.computeBoundingSphere(),Tr.copy(i.boundingSphere),Tr.applyMatrix4(n),Tr.radius+=s,e.ray.intersectsSphere(Tr)===!1)return;Hc.copy(n).invert(),Oo.copy(e.ray).applyMatrix4(Hc);const o=s/((this.scale.x+this.scale.y+this.scale.z)/3),l=o*o,c=i.index,d=i.attributes.position;if(c!==null){const u=Math.max(0,a.start),f=Math.min(c.count,a.start+a.count);for(let g=u,v=f;g<v;g++){const m=c.getX(g);Ar.fromBufferAttribute(d,m),Wc(Ar,m,l,n,e,t,this)}}else{const u=Math.max(0,a.start),f=Math.min(d.count,a.start+a.count);for(let g=u,v=f;g<v;g++)Ar.fromBufferAttribute(d,g),Wc(Ar,g,l,n,e,t,this)}}updateMorphTargets(){const t=this.geometry.morphAttributes,i=Object.keys(t);if(i.length>0){const n=t[i[0]];if(n!==void 0){this.morphTargetInfluences=[],this.morphTargetDictionary={};for(let s=0,a=n.length;s<a;s++){const o=n[s].name||String(s);this.morphTargetInfluences.push(0),this.morphTargetDictionary[o]=s}}}}}function Wc(r,e,t,i,n,s,a){const o=Oo.distanceSqToPoint(r);if(o<t){const l=new y;Oo.closestPointToPoint(r,l),l.applyMatrix4(i);const c=n.ray.origin.distanceTo(l);if(c<n.near||c>n.far)return;s.push({distance:c,distanceToRay:Math.sqrt(o),point:l,index:e,face:null,faceIndex:null,barycoord:null,object:a})}}class iv extends wt{constructor(e,t,i,n,s,a,o,l,c){super(e,t,i,n,s,a,o,l,c),this.isCanvasTexture=!0,this.needsUpdate=!0}}class wi{constructor(){this.type="Curve",this.arcLengthDivisions=200}getPoint(){return console.warn("THREE.Curve: .getPoint() not implemented."),null}getPointAt(e,t){const i=this.getUtoTmapping(e);return this.getPoint(i,t)}getPoints(e=5){const t=[];for(let i=0;i<=e;i++)t.push(this.getPoint(i/e));return t}getSpacedPoints(e=5){const t=[];for(let i=0;i<=e;i++)t.push(this.getPointAt(i/e));return t}getLength(){const e=this.getLengths();return e[e.length-1]}getLengths(e=this.arcLengthDivisions){if(this.cacheArcLengths&&this.cacheArcLengths.length===e+1&&!this.needsUpdate)return this.cacheArcLengths;this.needsUpdate=!1;const t=[];let i,n=this.getPoint(0),s=0;t.push(0);for(let a=1;a<=e;a++)i=this.getPoint(a/e),s+=i.distanceTo(n),t.push(s),n=i;return this.cacheArcLengths=t,t}updateArcLengths(){this.needsUpdate=!0,this.getLengths()}getUtoTmapping(e,t){const i=this.getLengths();let n=0;const s=i.length;let a;t?a=t:a=e*i[s-1];let o=0,l=s-1,c;for(;o<=l;)if(n=Math.floor(o+(l-o)/2),c=i[n]-a,c<0)o=n+1;else if(c>0)l=n-1;else{l=n;break}if(n=l,i[n]===a)return n/(s-1);const h=i[n],u=i[n+1]-h,f=(a-h)/u;return(n+f)/(s-1)}getTangent(e,t){let n=e-1e-4,s=e+1e-4;n<0&&(n=0),s>1&&(s=1);const a=this.getPoint(n),o=this.getPoint(s),l=t||(a.isVector2?new Q:new y);return l.copy(o).sub(a).normalize(),l}getTangentAt(e,t){const i=this.getUtoTmapping(e);return this.getTangent(i,t)}computeFrenetFrames(e,t){const i=new y,n=[],s=[],a=[],o=new y,l=new Oe;for(let f=0;f<=e;f++){const g=f/e;n[f]=this.getTangentAt(g,new y)}s[0]=new y,a[0]=new y;let c=Number.MAX_VALUE;const h=Math.abs(n[0].x),d=Math.abs(n[0].y),u=Math.abs(n[0].z);h<=c&&(c=h,i.set(1,0,0)),d<=c&&(c=d,i.set(0,1,0)),u<=c&&i.set(0,0,1),o.crossVectors(n[0],i).normalize(),s[0].crossVectors(n[0],o),a[0].crossVectors(n[0],s[0]);for(let f=1;f<=e;f++){if(s[f]=s[f-1].clone(),a[f]=a[f-1].clone(),o.crossVectors(n[f-1],n[f]),o.length()>Number.EPSILON){o.normalize();const g=Math.acos(Tt(n[f-1].dot(n[f]),-1,1));s[f].applyMatrix4(l.makeRotationAxis(o,g))}a[f].crossVectors(n[f],s[f])}if(t===!0){let f=Math.acos(Tt(s[0].dot(s[e]),-1,1));f/=e,n[0].dot(o.crossVectors(s[0],s[e]))>0&&(f=-f);for(let g=1;g<=e;g++)s[g].applyMatrix4(l.makeRotationAxis(n[g],f*g)),a[g].crossVectors(n[g],s[g])}return{tangents:n,normals:s,binormals:a}}clone(){return new this.constructor().copy(this)}copy(e){return this.arcLengthDivisions=e.arcLengthDivisions,this}toJSON(){const e={metadata:{version:4.6,type:"Curve",generator:"Curve.toJSON"}};return e.arcLengthDivisions=this.arcLengthDivisions,e.type=this.type,e}fromJSON(e){return this.arcLengthDivisions=e.arcLengthDivisions,this}}class fl extends wi{constructor(e=0,t=0,i=1,n=1,s=0,a=Math.PI*2,o=!1,l=0){super(),this.isEllipseCurve=!0,this.type="EllipseCurve",this.aX=e,this.aY=t,this.xRadius=i,this.yRadius=n,this.aStartAngle=s,this.aEndAngle=a,this.aClockwise=o,this.aRotation=l}getPoint(e,t=new Q){const i=t,n=Math.PI*2;let s=this.aEndAngle-this.aStartAngle;const a=Math.abs(s)<Number.EPSILON;for(;s<0;)s+=n;for(;s>n;)s-=n;s<Number.EPSILON&&(a?s=0:s=n),this.aClockwise===!0&&!a&&(s===n?s=-n:s=s-n);const o=this.aStartAngle+e*s;let l=this.aX+this.xRadius*Math.cos(o),c=this.aY+this.yRadius*Math.sin(o);if(this.aRotation!==0){const h=Math.cos(this.aRotation),d=Math.sin(this.aRotation),u=l-this.aX,f=c-this.aY;l=u*h-f*d+this.aX,c=u*d+f*h+this.aY}return i.set(l,c)}copy(e){return super.copy(e),this.aX=e.aX,this.aY=e.aY,this.xRadius=e.xRadius,this.yRadius=e.yRadius,this.aStartAngle=e.aStartAngle,this.aEndAngle=e.aEndAngle,this.aClockwise=e.aClockwise,this.aRotation=e.aRotation,this}toJSON(){const e=super.toJSON();return e.aX=this.aX,e.aY=this.aY,e.xRadius=this.xRadius,e.yRadius=this.yRadius,e.aStartAngle=this.aStartAngle,e.aEndAngle=this.aEndAngle,e.aClockwise=this.aClockwise,e.aRotation=this.aRotation,e}fromJSON(e){return super.fromJSON(e),this.aX=e.aX,this.aY=e.aY,this.xRadius=e.xRadius,this.yRadius=e.yRadius,this.aStartAngle=e.aStartAngle,this.aEndAngle=e.aEndAngle,this.aClockwise=e.aClockwise,this.aRotation=e.aRotation,this}}class nv extends fl{constructor(e,t,i,n,s,a){super(e,t,i,i,n,s,a),this.isArcCurve=!0,this.type="ArcCurve"}}function pl(){let r=0,e=0,t=0,i=0;function n(s,a,o,l){r=s,e=o,t=-3*s+3*a-2*o-l,i=2*s-2*a+o+l}return{initCatmullRom:function(s,a,o,l,c){n(a,o,c*(o-s),c*(l-a))},initNonuniformCatmullRom:function(s,a,o,l,c,h,d){let u=(a-s)/c-(o-s)/(c+h)+(o-a)/h,f=(o-a)/h-(l-a)/(h+d)+(l-o)/d;u*=h,f*=h,n(a,o,u,f)},calc:function(s){const a=s*s,o=a*s;return r+e*s+t*a+i*o}}}const Er=new y,za=new pl,Ga=new pl,Ha=new pl;class Wr extends wi{constructor(e=[],t=!1,i="centripetal",n=.5){super(),this.isCatmullRomCurve3=!0,this.type="CatmullRomCurve3",this.points=e,this.closed=t,this.curveType=i,this.tension=n}getPoint(e,t=new y){const i=t,n=this.points,s=n.length,a=(s-(this.closed?0:1))*e;let o=Math.floor(a),l=a-o;this.closed?o+=o>0?0:(Math.floor(Math.abs(o)/s)+1)*s:l===0&&o===s-1&&(o=s-2,l=1);let c,h;this.closed||o>0?c=n[(o-1)%s]:(Er.subVectors(n[0],n[1]).add(n[0]),c=Er);const d=n[o%s],u=n[(o+1)%s];if(this.closed||o+2<s?h=n[(o+2)%s]:(Er.subVectors(n[s-1],n[s-2]).add(n[s-1]),h=Er),this.curveType==="centripetal"||this.curveType==="chordal"){const f=this.curveType==="chordal"?.5:.25;let g=Math.pow(c.distanceToSquared(d),f),v=Math.pow(d.distanceToSquared(u),f),m=Math.pow(u.distanceToSquared(h),f);v<1e-4&&(v=1),g<1e-4&&(g=v),m<1e-4&&(m=v),za.initNonuniformCatmullRom(c.x,d.x,u.x,h.x,g,v,m),Ga.initNonuniformCatmullRom(c.y,d.y,u.y,h.y,g,v,m),Ha.initNonuniformCatmullRom(c.z,d.z,u.z,h.z,g,v,m)}else this.curveType==="catmullrom"&&(za.initCatmullRom(c.x,d.x,u.x,h.x,this.tension),Ga.initCatmullRom(c.y,d.y,u.y,h.y,this.tension),Ha.initCatmullRom(c.z,d.z,u.z,h.z,this.tension));return i.set(za.calc(l),Ga.calc(l),Ha.calc(l)),i}copy(e){super.copy(e),this.points=[];for(let t=0,i=e.points.length;t<i;t++){const n=e.points[t];this.points.push(n.clone())}return this.closed=e.closed,this.curveType=e.curveType,this.tension=e.tension,this}toJSON(){const e=super.toJSON();e.points=[];for(let t=0,i=this.points.length;t<i;t++){const n=this.points[t];e.points.push(n.toArray())}return e.closed=this.closed,e.curveType=this.curveType,e.tension=this.tension,e}fromJSON(e){super.fromJSON(e),this.points=[];for(let t=0,i=e.points.length;t<i;t++){const n=e.points[t];this.points.push(new y().fromArray(n))}return this.closed=e.closed,this.curveType=e.curveType,this.tension=e.tension,this}}function Vc(r,e,t,i,n){const s=(i-e)*.5,a=(n-t)*.5,o=r*r,l=r*o;return(2*t-2*i+s+a)*l+(-3*t+3*i-2*s-a)*o+s*r+t}function sv(r,e){const t=1-r;return t*t*e}function rv(r,e){return 2*(1-r)*r*e}function av(r,e){return r*r*e}function Us(r,e,t,i){return sv(r,e)+rv(r,t)+av(r,i)}function ov(r,e){const t=1-r;return t*t*t*e}function lv(r,e){const t=1-r;return 3*t*t*r*e}function cv(r,e){return 3*(1-r)*r*r*e}function hv(r,e){return r*r*r*e}function Fs(r,e,t,i,n){return ov(r,e)+lv(r,t)+cv(r,i)+hv(r,n)}class hu extends wi{constructor(e=new Q,t=new Q,i=new Q,n=new Q){super(),this.isCubicBezierCurve=!0,this.type="CubicBezierCurve",this.v0=e,this.v1=t,this.v2=i,this.v3=n}getPoint(e,t=new Q){const i=t,n=this.v0,s=this.v1,a=this.v2,o=this.v3;return i.set(Fs(e,n.x,s.x,a.x,o.x),Fs(e,n.y,s.y,a.y,o.y)),i}copy(e){return super.copy(e),this.v0.copy(e.v0),this.v1.copy(e.v1),this.v2.copy(e.v2),this.v3.copy(e.v3),this}toJSON(){const e=super.toJSON();return e.v0=this.v0.toArray(),e.v1=this.v1.toArray(),e.v2=this.v2.toArray(),e.v3=this.v3.toArray(),e}fromJSON(e){return super.fromJSON(e),this.v0.fromArray(e.v0),this.v1.fromArray(e.v1),this.v2.fromArray(e.v2),this.v3.fromArray(e.v3),this}}class uv extends wi{constructor(e=new y,t=new y,i=new y,n=new y){super(),this.isCubicBezierCurve3=!0,this.type="CubicBezierCurve3",this.v0=e,this.v1=t,this.v2=i,this.v3=n}getPoint(e,t=new y){const i=t,n=this.v0,s=this.v1,a=this.v2,o=this.v3;return i.set(Fs(e,n.x,s.x,a.x,o.x),Fs(e,n.y,s.y,a.y,o.y),Fs(e,n.z,s.z,a.z,o.z)),i}copy(e){return super.copy(e),this.v0.copy(e.v0),this.v1.copy(e.v1),this.v2.copy(e.v2),this.v3.copy(e.v3),this}toJSON(){const e=super.toJSON();return e.v0=this.v0.toArray(),e.v1=this.v1.toArray(),e.v2=this.v2.toArray(),e.v3=this.v3.toArray(),e}fromJSON(e){return super.fromJSON(e),this.v0.fromArray(e.v0),this.v1.fromArray(e.v1),this.v2.fromArray(e.v2),this.v3.fromArray(e.v3),this}}class uu extends wi{constructor(e=new Q,t=new Q){super(),this.isLineCurve=!0,this.type="LineCurve",this.v1=e,this.v2=t}getPoint(e,t=new Q){const i=t;return e===1?i.copy(this.v2):(i.copy(this.v2).sub(this.v1),i.multiplyScalar(e).add(this.v1)),i}getPointAt(e,t){return this.getPoint(e,t)}getTangent(e,t=new Q){return t.subVectors(this.v2,this.v1).normalize()}getTangentAt(e,t){return this.getTangent(e,t)}copy(e){return super.copy(e),this.v1.copy(e.v1),this.v2.copy(e.v2),this}toJSON(){const e=super.toJSON();return e.v1=this.v1.toArray(),e.v2=this.v2.toArray(),e}fromJSON(e){return super.fromJSON(e),this.v1.fromArray(e.v1),this.v2.fromArray(e.v2),this}}class dv extends wi{constructor(e=new y,t=new y){super(),this.isLineCurve3=!0,this.type="LineCurve3",this.v1=e,this.v2=t}getPoint(e,t=new y){const i=t;return e===1?i.copy(this.v2):(i.copy(this.v2).sub(this.v1),i.multiplyScalar(e).add(this.v1)),i}getPointAt(e,t){return this.getPoint(e,t)}getTangent(e,t=new y){return t.subVectors(this.v2,this.v1).normalize()}getTangentAt(e,t){return this.getTangent(e,t)}copy(e){return super.copy(e),this.v1.copy(e.v1),this.v2.copy(e.v2),this}toJSON(){const e=super.toJSON();return e.v1=this.v1.toArray(),e.v2=this.v2.toArray(),e}fromJSON(e){return super.fromJSON(e),this.v1.fromArray(e.v1),this.v2.fromArray(e.v2),this}}class du extends wi{constructor(e=new Q,t=new Q,i=new Q){super(),this.isQuadraticBezierCurve=!0,this.type="QuadraticBezierCurve",this.v0=e,this.v1=t,this.v2=i}getPoint(e,t=new Q){const i=t,n=this.v0,s=this.v1,a=this.v2;return i.set(Us(e,n.x,s.x,a.x),Us(e,n.y,s.y,a.y)),i}copy(e){return super.copy(e),this.v0.copy(e.v0),this.v1.copy(e.v1),this.v2.copy(e.v2),this}toJSON(){const e=super.toJSON();return e.v0=this.v0.toArray(),e.v1=this.v1.toArray(),e.v2=this.v2.toArray(),e}fromJSON(e){return super.fromJSON(e),this.v0.fromArray(e.v0),this.v1.fromArray(e.v1),this.v2.fromArray(e.v2),this}}class fv extends wi{constructor(e=new y,t=new y,i=new y){super(),this.isQuadraticBezierCurve3=!0,this.type="QuadraticBezierCurve3",this.v0=e,this.v1=t,this.v2=i}getPoint(e,t=new y){const i=t,n=this.v0,s=this.v1,a=this.v2;return i.set(Us(e,n.x,s.x,a.x),Us(e,n.y,s.y,a.y),Us(e,n.z,s.z,a.z)),i}copy(e){return super.copy(e),this.v0.copy(e.v0),this.v1.copy(e.v1),this.v2.copy(e.v2),this}toJSON(){const e=super.toJSON();return e.v0=this.v0.toArray(),e.v1=this.v1.toArray(),e.v2=this.v2.toArray(),e}fromJSON(e){return super.fromJSON(e),this.v0.fromArray(e.v0),this.v1.fromArray(e.v1),this.v2.fromArray(e.v2),this}}class fu extends wi{constructor(e=[]){super(),this.isSplineCurve=!0,this.type="SplineCurve",this.points=e}getPoint(e,t=new Q){const i=t,n=this.points,s=(n.length-1)*e,a=Math.floor(s),o=s-a,l=n[a===0?a:a-1],c=n[a],h=n[a>n.length-2?n.length-1:a+1],d=n[a>n.length-3?n.length-1:a+2];return i.set(Vc(o,l.x,c.x,h.x,d.x),Vc(o,l.y,c.y,h.y,d.y)),i}copy(e){super.copy(e),this.points=[];for(let t=0,i=e.points.length;t<i;t++){const n=e.points[t];this.points.push(n.clone())}return this}toJSON(){const e=super.toJSON();e.points=[];for(let t=0,i=this.points.length;t<i;t++){const n=this.points[t];e.points.push(n.toArray())}return e}fromJSON(e){super.fromJSON(e),this.points=[];for(let t=0,i=e.points.length;t<i;t++){const n=e.points[t];this.points.push(new Q().fromArray(n))}return this}}var Xc=Object.freeze({__proto__:null,ArcCurve:nv,CatmullRomCurve3:Wr,CubicBezierCurve:hu,CubicBezierCurve3:uv,EllipseCurve:fl,LineCurve:uu,LineCurve3:dv,QuadraticBezierCurve:du,QuadraticBezierCurve3:fv,SplineCurve:fu});class pv extends wi{constructor(){super(),this.type="CurvePath",this.curves=[],this.autoClose=!1}add(e){this.curves.push(e)}closePath(){const e=this.curves[0].getPoint(0),t=this.curves[this.curves.length-1].getPoint(1);if(!e.equals(t)){const i=e.isVector2===!0?"LineCurve":"LineCurve3";this.curves.push(new Xc[i](t,e))}return this}getPoint(e,t){const i=e*this.getLength(),n=this.getCurveLengths();let s=0;for(;s<n.length;){if(n[s]>=i){const a=n[s]-i,o=this.curves[s],l=o.getLength(),c=l===0?0:1-a/l;return o.getPointAt(c,t)}s++}return null}getLength(){const e=this.getCurveLengths();return e[e.length-1]}updateArcLengths(){this.needsUpdate=!0,this.cacheLengths=null,this.getCurveLengths()}getCurveLengths(){if(this.cacheLengths&&this.cacheLengths.length===this.curves.length)return this.cacheLengths;const e=[];let t=0;for(let i=0,n=this.curves.length;i<n;i++)t+=this.curves[i].getLength(),e.push(t);return this.cacheLengths=e,e}getSpacedPoints(e=40){const t=[];for(let i=0;i<=e;i++)t.push(this.getPoint(i/e));return this.autoClose&&t.push(t[0]),t}getPoints(e=12){const t=[];let i;for(let n=0,s=this.curves;n<s.length;n++){const a=s[n],o=a.isEllipseCurve?e*2:a.isLineCurve||a.isLineCurve3?1:a.isSplineCurve?e*a.points.length:e,l=a.getPoints(o);for(let c=0;c<l.length;c++){const h=l[c];i&&i.equals(h)||(t.push(h),i=h)}}return this.autoClose&&t.length>1&&!t[t.length-1].equals(t[0])&&t.push(t[0]),t}copy(e){super.copy(e),this.curves=[];for(let t=0,i=e.curves.length;t<i;t++){const n=e.curves[t];this.curves.push(n.clone())}return this.autoClose=e.autoClose,this}toJSON(){const e=super.toJSON();e.autoClose=this.autoClose,e.curves=[];for(let t=0,i=this.curves.length;t<i;t++){const n=this.curves[t];e.curves.push(n.toJSON())}return e}fromJSON(e){super.fromJSON(e),this.autoClose=e.autoClose,this.curves=[];for(let t=0,i=e.curves.length;t<i;t++){const n=e.curves[t];this.curves.push(new Xc[n.type]().fromJSON(n))}return this}}class ko extends pv{constructor(e){super(),this.type="Path",this.currentPoint=new Q,e&&this.setFromPoints(e)}setFromPoints(e){this.moveTo(e[0].x,e[0].y);for(let t=1,i=e.length;t<i;t++)this.lineTo(e[t].x,e[t].y);return this}moveTo(e,t){return this.currentPoint.set(e,t),this}lineTo(e,t){const i=new uu(this.currentPoint.clone(),new Q(e,t));return this.curves.push(i),this.currentPoint.set(e,t),this}quadraticCurveTo(e,t,i,n){const s=new du(this.currentPoint.clone(),new Q(e,t),new Q(i,n));return this.curves.push(s),this.currentPoint.set(i,n),this}bezierCurveTo(e,t,i,n,s,a){const o=new hu(this.currentPoint.clone(),new Q(e,t),new Q(i,n),new Q(s,a));return this.curves.push(o),this.currentPoint.set(s,a),this}splineThru(e){const t=[this.currentPoint.clone()].concat(e),i=new fu(t);return this.curves.push(i),this.currentPoint.copy(e[e.length-1]),this}arc(e,t,i,n,s,a){const o=this.currentPoint.x,l=this.currentPoint.y;return this.absarc(e+o,t+l,i,n,s,a),this}absarc(e,t,i,n,s,a){return this.absellipse(e,t,i,i,n,s,a),this}ellipse(e,t,i,n,s,a,o,l){const c=this.currentPoint.x,h=this.currentPoint.y;return this.absellipse(e+c,t+h,i,n,s,a,o,l),this}absellipse(e,t,i,n,s,a,o,l){const c=new fl(e,t,i,n,s,a,o,l);if(this.curves.length>0){const d=c.getPoint(0);d.equals(this.currentPoint)||this.lineTo(d.x,d.y)}this.curves.push(c);const h=c.getPoint(1);return this.currentPoint.copy(h),this}copy(e){return super.copy(e),this.currentPoint.copy(e.currentPoint),this}toJSON(){const e=super.toJSON();return e.currentPoint=this.currentPoint.toArray(),e}fromJSON(e){return super.fromJSON(e),this.currentPoint.fromArray(e.currentPoint),this}}class ia extends vt{constructor(e=[new Q(0,-.5),new Q(.5,0),new Q(0,.5)],t=12,i=0,n=Math.PI*2){super(),this.type="LatheGeometry",this.parameters={points:e,segments:t,phiStart:i,phiLength:n},t=Math.floor(t),n=Tt(n,0,Math.PI*2);const s=[],a=[],o=[],l=[],c=[],h=1/t,d=new y,u=new Q,f=new y,g=new y,v=new y;let m=0,p=0;for(let w=0;w<=e.length-1;w++)switch(w){case 0:m=e[w+1].x-e[w].x,p=e[w+1].y-e[w].y,f.x=p*1,f.y=-m,f.z=p*0,v.copy(f),f.normalize(),l.push(f.x,f.y,f.z);break;case e.length-1:l.push(v.x,v.y,v.z);break;default:m=e[w+1].x-e[w].x,p=e[w+1].y-e[w].y,f.x=p*1,f.y=-m,f.z=p*0,g.copy(f),f.x+=v.x,f.y+=v.y,f.z+=v.z,f.normalize(),l.push(f.x,f.y,f.z),v.copy(g)}for(let w=0;w<=t;w++){const M=i+w*h*n,x=Math.sin(M),R=Math.cos(M);for(let E=0;E<=e.length-1;E++){d.x=e[E].x*x,d.y=e[E].y,d.z=e[E].x*R,a.push(d.x,d.y,d.z),u.x=w/t,u.y=E/(e.length-1),o.push(u.x,u.y);const C=l[3*E+0]*x,L=l[3*E+1],_=l[3*E+0]*R;c.push(C,L,_)}}for(let w=0;w<t;w++)for(let M=0;M<e.length-1;M++){const x=M+w*e.length,R=x,E=x+e.length,C=x+e.length+1,L=x+1;s.push(R,E,L),s.push(C,L,E)}this.setIndex(s),this.setAttribute("position",new et(a,3)),this.setAttribute("uv",new et(o,2)),this.setAttribute("normal",new et(c,3))}copy(e){return super.copy(e),this.parameters=Object.assign({},e.parameters),this}static fromJSON(e){return new ia(e.points,e.segments,e.phiStart,e.phiLength)}}class ml extends ia{constructor(e=1,t=1,i=4,n=8){const s=new ko;s.absarc(0,-t/2,e,Math.PI*1.5,0),s.absarc(0,t/2,e,0,Math.PI*.5),super(s.getPoints(i),n),this.type="CapsuleGeometry",this.parameters={radius:e,length:t,capSegments:i,radialSegments:n}}static fromJSON(e){return new ml(e.radius,e.length,e.capSegments,e.radialSegments)}}class vi extends vt{constructor(e=1,t=32,i=0,n=Math.PI*2){super(),this.type="CircleGeometry",this.parameters={radius:e,segments:t,thetaStart:i,thetaLength:n},t=Math.max(3,t);const s=[],a=[],o=[],l=[],c=new y,h=new Q;a.push(0,0,0),o.push(0,0,1),l.push(.5,.5);for(let d=0,u=3;d<=t;d++,u+=3){const f=i+d/t*n;c.x=e*Math.cos(f),c.y=e*Math.sin(f),a.push(c.x,c.y,c.z),o.push(0,0,1),h.x=(a[u]/e+1)/2,h.y=(a[u+1]/e+1)/2,l.push(h.x,h.y)}for(let d=1;d<=t;d++)s.push(d,d+1,0);this.setIndex(s),this.setAttribute("position",new et(a,3)),this.setAttribute("normal",new et(o,3)),this.setAttribute("uv",new et(l,2))}copy(e){return super.copy(e),this.parameters=Object.assign({},e.parameters),this}static fromJSON(e){return new vi(e.radius,e.segments,e.thetaStart,e.thetaLength)}}class Yn extends vt{constructor(e=1,t=1,i=1,n=32,s=1,a=!1,o=0,l=Math.PI*2){super(),this.type="CylinderGeometry",this.parameters={radiusTop:e,radiusBottom:t,height:i,radialSegments:n,heightSegments:s,openEnded:a,thetaStart:o,thetaLength:l};const c=this;n=Math.floor(n),s=Math.floor(s);const h=[],d=[],u=[],f=[];let g=0;const v=[],m=i/2;let p=0;w(),a===!1&&(e>0&&M(!0),t>0&&M(!1)),this.setIndex(h),this.setAttribute("position",new et(d,3)),this.setAttribute("normal",new et(u,3)),this.setAttribute("uv",new et(f,2));function w(){const x=new y,R=new y;let E=0;const C=(t-e)/i;for(let L=0;L<=s;L++){const _=[],b=L/s,P=b*(t-e)+e;for(let D=0;D<=n;D++){const k=D/n,Y=k*l+o,j=Math.sin(Y),X=Math.cos(Y);R.x=P*j,R.y=-b*i+m,R.z=P*X,d.push(R.x,R.y,R.z),x.set(j,C,X).normalize(),u.push(x.x,x.y,x.z),f.push(k,1-b),_.push(g++)}v.push(_)}for(let L=0;L<n;L++)for(let _=0;_<s;_++){const b=v[_][L],P=v[_+1][L],D=v[_+1][L+1],k=v[_][L+1];(e>0||_!==0)&&(h.push(b,P,k),E+=3),(t>0||_!==s-1)&&(h.push(P,D,k),E+=3)}c.addGroup(p,E,0),p+=E}function M(x){const R=g,E=new Q,C=new y;let L=0;const _=x===!0?e:t,b=x===!0?1:-1;for(let D=1;D<=n;D++)d.push(0,m*b,0),u.push(0,b,0),f.push(.5,.5),g++;const P=g;for(let D=0;D<=n;D++){const Y=D/n*l+o,j=Math.cos(Y),X=Math.sin(Y);C.x=_*X,C.y=m*b,C.z=_*j,d.push(C.x,C.y,C.z),u.push(0,b,0),E.x=j*.5+.5,E.y=X*.5*b+.5,f.push(E.x,E.y),g++}for(let D=0;D<n;D++){const k=R+D,Y=P+D;x===!0?h.push(Y,Y+1,k):h.push(Y+1,Y,k),L+=3}c.addGroup(p,L,x===!0?1:2),p+=L}}copy(e){return super.copy(e),this.parameters=Object.assign({},e.parameters),this}static fromJSON(e){return new Yn(e.radiusTop,e.radiusBottom,e.height,e.radialSegments,e.heightSegments,e.openEnded,e.thetaStart,e.thetaLength)}}class zo extends ko{constructor(e){super(e),this.uuid=ai(),this.type="Shape",this.holes=[]}getPointsHoles(e){const t=[];for(let i=0,n=this.holes.length;i<n;i++)t[i]=this.holes[i].getPoints(e);return t}extractPoints(e){return{shape:this.getPoints(e),holes:this.getPointsHoles(e)}}copy(e){super.copy(e),this.holes=[];for(let t=0,i=e.holes.length;t<i;t++){const n=e.holes[t];this.holes.push(n.clone())}return this}toJSON(){const e=super.toJSON();e.uuid=this.uuid,e.holes=[];for(let t=0,i=this.holes.length;t<i;t++){const n=this.holes[t];e.holes.push(n.toJSON())}return e}fromJSON(e){super.fromJSON(e),this.uuid=e.uuid,this.holes=[];for(let t=0,i=e.holes.length;t<i;t++){const n=e.holes[t];this.holes.push(new ko().fromJSON(n))}return this}}const mv={triangulate:function(r,e,t=2){const i=e&&e.length,n=i?e[0]*t:r.length;let s=pu(r,0,n,t,!0);const a=[];if(!s||s.next===s.prev)return a;let o,l,c,h,d,u,f;if(i&&(s=yv(r,e,s,t)),r.length>80*t){o=c=r[0],l=h=r[1];for(let g=t;g<n;g+=t)d=r[g],u=r[g+1],d<o&&(o=d),u<l&&(l=u),d>c&&(c=d),u>h&&(h=u);f=Math.max(c-o,h-l),f=f!==0?32767/f:0}return Xs(s,a,t,o,l,f,0),a}};function pu(r,e,t,i,n){let s,a;if(n===Lv(r,e,t,i)>0)for(s=e;s<t;s+=i)a=Yc(s,r[s],r[s+1],a);else for(s=t-i;s>=e;s-=i)a=Yc(s,r[s],r[s+1],a);return a&&na(a,a.next)&&(Zs(a),a=a.next),a}function _n(r,e){if(!r)return r;e||(e=r);let t=r,i;do if(i=!1,!t.steiner&&(na(t,t.next)||mt(t.prev,t,t.next)===0)){if(Zs(t),t=e=t.prev,t===t.next)break;i=!0}else t=t.next;while(i||t!==e);return e}function Xs(r,e,t,i,n,s,a){if(!r)return;!a&&s&&Tv(r,i,n,s);let o=r,l,c;for(;r.prev!==r.next;){if(l=r.prev,c=r.next,s?vv(r,i,n,s):gv(r)){e.push(l.i/t|0),e.push(r.i/t|0),e.push(c.i/t|0),Zs(r),r=c.next,o=c.next;continue}if(r=c,r===o){a?a===1?(r=xv(_n(r),e,t),Xs(r,e,t,i,n,s,2)):a===2&&_v(r,e,t,i,n,s):Xs(_n(r),e,t,i,n,s,1);break}}}function gv(r){const e=r.prev,t=r,i=r.next;if(mt(e,t,i)>=0)return!1;const n=e.x,s=t.x,a=i.x,o=e.y,l=t.y,c=i.y,h=n<s?n<a?n:a:s<a?s:a,d=o<l?o<c?o:c:l<c?l:c,u=n>s?n>a?n:a:s>a?s:a,f=o>l?o>c?o:c:l>c?l:c;let g=i.next;for(;g!==e;){if(g.x>=h&&g.x<=u&&g.y>=d&&g.y<=f&&Zn(n,o,s,l,a,c,g.x,g.y)&&mt(g.prev,g,g.next)>=0)return!1;g=g.next}return!0}function vv(r,e,t,i){const n=r.prev,s=r,a=r.next;if(mt(n,s,a)>=0)return!1;const o=n.x,l=s.x,c=a.x,h=n.y,d=s.y,u=a.y,f=o<l?o<c?o:c:l<c?l:c,g=h<d?h<u?h:u:d<u?d:u,v=o>l?o>c?o:c:l>c?l:c,m=h>d?h>u?h:u:d>u?d:u,p=Go(f,g,e,t,i),w=Go(v,m,e,t,i);let M=r.prevZ,x=r.nextZ;for(;M&&M.z>=p&&x&&x.z<=w;){if(M.x>=f&&M.x<=v&&M.y>=g&&M.y<=m&&M!==n&&M!==a&&Zn(o,h,l,d,c,u,M.x,M.y)&&mt(M.prev,M,M.next)>=0||(M=M.prevZ,x.x>=f&&x.x<=v&&x.y>=g&&x.y<=m&&x!==n&&x!==a&&Zn(o,h,l,d,c,u,x.x,x.y)&&mt(x.prev,x,x.next)>=0))return!1;x=x.nextZ}for(;M&&M.z>=p;){if(M.x>=f&&M.x<=v&&M.y>=g&&M.y<=m&&M!==n&&M!==a&&Zn(o,h,l,d,c,u,M.x,M.y)&&mt(M.prev,M,M.next)>=0)return!1;M=M.prevZ}for(;x&&x.z<=w;){if(x.x>=f&&x.x<=v&&x.y>=g&&x.y<=m&&x!==n&&x!==a&&Zn(o,h,l,d,c,u,x.x,x.y)&&mt(x.prev,x,x.next)>=0)return!1;x=x.nextZ}return!0}function xv(r,e,t){let i=r;do{const n=i.prev,s=i.next.next;!na(n,s)&&mu(n,i,i.next,s)&&Ys(n,s)&&Ys(s,n)&&(e.push(n.i/t|0),e.push(i.i/t|0),e.push(s.i/t|0),Zs(i),Zs(i.next),i=r=s),i=i.next}while(i!==r);return _n(i)}function _v(r,e,t,i,n,s){let a=r;do{let o=a.next.next;for(;o!==a.prev;){if(a.i!==o.i&&Cv(a,o)){let l=gu(a,o);a=_n(a,a.next),l=_n(l,l.next),Xs(a,e,t,i,n,s,0),Xs(l,e,t,i,n,s,0);return}o=o.next}a=a.next}while(a!==r)}function yv(r,e,t,i){const n=[];let s,a,o,l,c;for(s=0,a=e.length;s<a;s++)o=e[s]*i,l=s<a-1?e[s+1]*i:r.length,c=pu(r,o,l,i,!1),c===c.next&&(c.steiner=!0),n.push(Ev(c));for(n.sort(Mv),s=0;s<n.length;s++)t=wv(n[s],t);return t}function Mv(r,e){return r.x-e.x}function wv(r,e){const t=Sv(r,e);if(!t)return e;const i=gu(t,r);return _n(i,i.next),_n(t,t.next)}function Sv(r,e){let t=e,i=-1/0,n;const s=r.x,a=r.y;do{if(a<=t.y&&a>=t.next.y&&t.next.y!==t.y){const u=t.x+(a-t.y)*(t.next.x-t.x)/(t.next.y-t.y);if(u<=s&&u>i&&(i=u,n=t.x<t.next.x?t:t.next,u===s))return n}t=t.next}while(t!==e);if(!n)return null;const o=n,l=n.x,c=n.y;let h=1/0,d;t=n;do s>=t.x&&t.x>=l&&s!==t.x&&Zn(a<c?s:i,a,l,c,a<c?i:s,a,t.x,t.y)&&(d=Math.abs(a-t.y)/(s-t.x),Ys(t,r)&&(d<h||d===h&&(t.x>n.x||t.x===n.x&&bv(n,t)))&&(n=t,h=d)),t=t.next;while(t!==o);return n}function bv(r,e){return mt(r.prev,r,e.prev)<0&&mt(e.next,r,r.next)<0}function Tv(r,e,t,i){let n=r;do n.z===0&&(n.z=Go(n.x,n.y,e,t,i)),n.prevZ=n.prev,n.nextZ=n.next,n=n.next;while(n!==r);n.prevZ.nextZ=null,n.prevZ=null,Av(n)}function Av(r){let e,t,i,n,s,a,o,l,c=1;do{for(t=r,r=null,s=null,a=0;t;){for(a++,i=t,o=0,e=0;e<c&&(o++,i=i.nextZ,!!i);e++);for(l=c;o>0||l>0&&i;)o!==0&&(l===0||!i||t.z<=i.z)?(n=t,t=t.nextZ,o--):(n=i,i=i.nextZ,l--),s?s.nextZ=n:r=n,n.prevZ=s,s=n;t=i}s.nextZ=null,c*=2}while(a>1);return r}function Go(r,e,t,i,n){return r=(r-t)*n|0,e=(e-i)*n|0,r=(r|r<<8)&16711935,r=(r|r<<4)&252645135,r=(r|r<<2)&858993459,r=(r|r<<1)&1431655765,e=(e|e<<8)&16711935,e=(e|e<<4)&252645135,e=(e|e<<2)&858993459,e=(e|e<<1)&1431655765,r|e<<1}function Ev(r){let e=r,t=r;do(e.x<t.x||e.x===t.x&&e.y<t.y)&&(t=e),e=e.next;while(e!==r);return t}function Zn(r,e,t,i,n,s,a,o){return(n-a)*(e-o)>=(r-a)*(s-o)&&(r-a)*(i-o)>=(t-a)*(e-o)&&(t-a)*(s-o)>=(n-a)*(i-o)}function Cv(r,e){return r.next.i!==e.i&&r.prev.i!==e.i&&!Rv(r,e)&&(Ys(r,e)&&Ys(e,r)&&Iv(r,e)&&(mt(r.prev,r,e.prev)||mt(r,e.prev,e))||na(r,e)&&mt(r.prev,r,r.next)>0&&mt(e.prev,e,e.next)>0)}function mt(r,e,t){return(e.y-r.y)*(t.x-e.x)-(e.x-r.x)*(t.y-e.y)}function na(r,e){return r.x===e.x&&r.y===e.y}function mu(r,e,t,i){const n=Rr(mt(r,e,t)),s=Rr(mt(r,e,i)),a=Rr(mt(t,i,r)),o=Rr(mt(t,i,e));return!!(n!==s&&a!==o||n===0&&Cr(r,t,e)||s===0&&Cr(r,i,e)||a===0&&Cr(t,r,i)||o===0&&Cr(t,e,i))}function Cr(r,e,t){return e.x<=Math.max(r.x,t.x)&&e.x>=Math.min(r.x,t.x)&&e.y<=Math.max(r.y,t.y)&&e.y>=Math.min(r.y,t.y)}function Rr(r){return r>0?1:r<0?-1:0}function Rv(r,e){let t=r;do{if(t.i!==r.i&&t.next.i!==r.i&&t.i!==e.i&&t.next.i!==e.i&&mu(t,t.next,r,e))return!0;t=t.next}while(t!==r);return!1}function Ys(r,e){return mt(r.prev,r,r.next)<0?mt(r,e,r.next)>=0&&mt(r,r.prev,e)>=0:mt(r,e,r.prev)<0||mt(r,r.next,e)<0}function Iv(r,e){let t=r,i=!1;const n=(r.x+e.x)/2,s=(r.y+e.y)/2;do t.y>s!=t.next.y>s&&t.next.y!==t.y&&n<(t.next.x-t.x)*(s-t.y)/(t.next.y-t.y)+t.x&&(i=!i),t=t.next;while(t!==r);return i}function gu(r,e){const t=new Ho(r.i,r.x,r.y),i=new Ho(e.i,e.x,e.y),n=r.next,s=e.prev;return r.next=e,e.prev=r,t.next=n,n.prev=t,i.next=t,t.prev=i,s.next=i,i.prev=s,i}function Yc(r,e,t,i){const n=new Ho(r,e,t);return i?(n.next=i.next,n.prev=i,i.next.prev=n,i.next=n):(n.prev=n,n.next=n),n}function Zs(r){r.next.prev=r.prev,r.prev.next=r.next,r.prevZ&&(r.prevZ.nextZ=r.nextZ),r.nextZ&&(r.nextZ.prevZ=r.prevZ)}function Ho(r,e,t){this.i=r,this.x=e,this.y=t,this.prev=null,this.next=null,this.z=0,this.prevZ=null,this.nextZ=null,this.steiner=!1}function Lv(r,e,t,i){let n=0;for(let s=e,a=t-i;s<t;s+=i)n+=(r[a]-r[s])*(r[s+1]+r[a+1]),a=s;return n}class Bs{static area(e){const t=e.length;let i=0;for(let n=t-1,s=0;s<t;n=s++)i+=e[n].x*e[s].y-e[s].x*e[n].y;return i*.5}static isClockWise(e){return Bs.area(e)<0}static triangulateShape(e,t){const i=[],n=[],s=[];Zc(e),qc(i,e);let a=e.length;t.forEach(Zc);for(let l=0;l<t.length;l++)n.push(a),a+=t[l].length,qc(i,t[l]);const o=mv.triangulate(i,n);for(let l=0;l<o.length;l+=3)s.push(o.slice(l,l+3));return s}}function Zc(r){const e=r.length;e>2&&r[e-1].equals(r[0])&&r.pop()}function qc(r,e){for(let t=0;t<e.length;t++)r.push(e[t].x),r.push(e[t].y)}class gl extends vt{constructor(e=.5,t=1,i=32,n=1,s=0,a=Math.PI*2){super(),this.type="RingGeometry",this.parameters={innerRadius:e,outerRadius:t,thetaSegments:i,phiSegments:n,thetaStart:s,thetaLength:a},i=Math.max(3,i),n=Math.max(1,n);const o=[],l=[],c=[],h=[];let d=e;const u=(t-e)/n,f=new y,g=new Q;for(let v=0;v<=n;v++){for(let m=0;m<=i;m++){const p=s+m/i*a;f.x=d*Math.cos(p),f.y=d*Math.sin(p),l.push(f.x,f.y,f.z),c.push(0,0,1),g.x=(f.x/t+1)/2,g.y=(f.y/t+1)/2,h.push(g.x,g.y)}d+=u}for(let v=0;v<n;v++){const m=v*(i+1);for(let p=0;p<i;p++){const w=p+m,M=w,x=w+i+1,R=w+i+2,E=w+1;o.push(M,x,E),o.push(x,R,E)}}this.setIndex(o),this.setAttribute("position",new et(l,3)),this.setAttribute("normal",new et(c,3)),this.setAttribute("uv",new et(h,2))}copy(e){return super.copy(e),this.parameters=Object.assign({},e.parameters),this}static fromJSON(e){return new gl(e.innerRadius,e.outerRadius,e.thetaSegments,e.phiSegments,e.thetaStart,e.thetaLength)}}class Kr extends vt{constructor(e=new zo([new Q(0,.5),new Q(-.5,-.5),new Q(.5,-.5)]),t=12){super(),this.type="ShapeGeometry",this.parameters={shapes:e,curveSegments:t};const i=[],n=[],s=[],a=[];let o=0,l=0;if(Array.isArray(e)===!1)c(e);else for(let h=0;h<e.length;h++)c(e[h]),this.addGroup(o,l,h),o+=l,l=0;this.setIndex(i),this.setAttribute("position",new et(n,3)),this.setAttribute("normal",new et(s,3)),this.setAttribute("uv",new et(a,2));function c(h){const d=n.length/3,u=h.extractPoints(t);let f=u.shape;const g=u.holes;Bs.isClockWise(f)===!1&&(f=f.reverse());for(let m=0,p=g.length;m<p;m++){const w=g[m];Bs.isClockWise(w)===!0&&(g[m]=w.reverse())}const v=Bs.triangulateShape(f,g);for(let m=0,p=g.length;m<p;m++){const w=g[m];f=f.concat(w)}for(let m=0,p=f.length;m<p;m++){const w=f[m];n.push(w.x,w.y,0),s.push(0,0,1),a.push(w.x,w.y)}for(let m=0,p=v.length;m<p;m++){const w=v[m],M=w[0]+d,x=w[1]+d,R=w[2]+d;i.push(M,x,R),l+=3}}}copy(e){return super.copy(e),this.parameters=Object.assign({},e.parameters),this}toJSON(){const e=super.toJSON(),t=this.parameters.shapes;return Pv(t,e)}static fromJSON(e,t){const i=[];for(let n=0,s=e.shapes.length;n<s;n++){const a=t[e.shapes[n]];i.push(a)}return new Kr(i,e.curveSegments)}}function Pv(r,e){if(e.shapes=[],Array.isArray(r))for(let t=0,i=r.length;t<i;t++){const n=r[t];e.shapes.push(n.uuid)}else e.shapes.push(r.uuid);return e}class sa extends vt{constructor(e=1,t=32,i=16,n=0,s=Math.PI*2,a=0,o=Math.PI){super(),this.type="SphereGeometry",this.parameters={radius:e,widthSegments:t,heightSegments:i,phiStart:n,phiLength:s,thetaStart:a,thetaLength:o},t=Math.max(3,Math.floor(t)),i=Math.max(2,Math.floor(i));const l=Math.min(a+o,Math.PI);let c=0;const h=[],d=new y,u=new y,f=[],g=[],v=[],m=[];for(let p=0;p<=i;p++){const w=[],M=p/i;let x=0;p===0&&a===0?x=.5/t:p===i&&l===Math.PI&&(x=-.5/t);for(let R=0;R<=t;R++){const E=R/t;d.x=-e*Math.cos(n+E*s)*Math.sin(a+M*o),d.y=e*Math.cos(a+M*o),d.z=e*Math.sin(n+E*s)*Math.sin(a+M*o),g.push(d.x,d.y,d.z),u.copy(d).normalize(),v.push(u.x,u.y,u.z),m.push(E+x,1-M),w.push(c++)}h.push(w)}for(let p=0;p<i;p++)for(let w=0;w<t;w++){const M=h[p][w+1],x=h[p][w],R=h[p+1][w],E=h[p+1][w+1];(p!==0||a>0)&&f.push(M,x,E),(p!==i-1||l<Math.PI)&&f.push(x,R,E)}this.setIndex(f),this.setAttribute("position",new et(g,3)),this.setAttribute("normal",new et(v,3)),this.setAttribute("uv",new et(m,2))}copy(e){return super.copy(e),this.parameters=Object.assign({},e.parameters),this}static fromJSON(e){return new sa(e.radius,e.widthSegments,e.heightSegments,e.phiStart,e.phiLength,e.thetaStart,e.thetaLength)}}class vl extends vt{constructor(e=1,t=.4,i=12,n=48,s=Math.PI*2){super(),this.type="TorusGeometry",this.parameters={radius:e,tube:t,radialSegments:i,tubularSegments:n,arc:s},i=Math.floor(i),n=Math.floor(n);const a=[],o=[],l=[],c=[],h=new y,d=new y,u=new y;for(let f=0;f<=i;f++)for(let g=0;g<=n;g++){const v=g/n*s,m=f/i*Math.PI*2;d.x=(e+t*Math.cos(m))*Math.cos(v),d.y=(e+t*Math.cos(m))*Math.sin(v),d.z=t*Math.sin(m),o.push(d.x,d.y,d.z),h.x=e*Math.cos(v),h.y=e*Math.sin(v),u.subVectors(d,h).normalize(),l.push(u.x,u.y,u.z),c.push(g/n),c.push(f/i)}for(let f=1;f<=i;f++)for(let g=1;g<=n;g++){const v=(n+1)*f+g-1,m=(n+1)*(f-1)+g-1,p=(n+1)*(f-1)+g,w=(n+1)*f+g;a.push(v,m,w),a.push(m,p,w)}this.setIndex(a),this.setAttribute("position",new et(o,3)),this.setAttribute("normal",new et(l,3)),this.setAttribute("uv",new et(c,2))}copy(e){return super.copy(e),this.parameters=Object.assign({},e.parameters),this}static fromJSON(e){return new vl(e.radius,e.tube,e.radialSegments,e.tubularSegments,e.arc)}}class Dv extends gt{static get type(){return"RawShaderMaterial"}constructor(e){super(e),this.isRawShaderMaterial=!0}}class pt extends mi{static get type(){return"MeshStandardMaterial"}constructor(e){super(),this.isMeshStandardMaterial=!0,this.defines={STANDARD:""},this.color=new ge(16777215),this.roughness=1,this.metalness=0,this.map=null,this.lightMap=null,this.lightMapIntensity=1,this.aoMap=null,this.aoMapIntensity=1,this.emissive=new ge(0),this.emissiveIntensity=1,this.emissiveMap=null,this.bumpMap=null,this.bumpScale=1,this.normalMap=null,this.normalMapType=Oh,this.normalScale=new Q(1,1),this.displacementMap=null,this.displacementScale=1,this.displacementBias=0,this.roughnessMap=null,this.metalnessMap=null,this.alphaMap=null,this.envMap=null,this.envMapRotation=new oi,this.envMapIntensity=1,this.wireframe=!1,this.wireframeLinewidth=1,this.wireframeLinecap="round",this.wireframeLinejoin="round",this.flatShading=!1,this.fog=!0,this.setValues(e)}copy(e){return super.copy(e),this.defines={STANDARD:""},this.color.copy(e.color),this.roughness=e.roughness,this.metalness=e.metalness,this.map=e.map,this.lightMap=e.lightMap,this.lightMapIntensity=e.lightMapIntensity,this.aoMap=e.aoMap,this.aoMapIntensity=e.aoMapIntensity,this.emissive.copy(e.emissive),this.emissiveMap=e.emissiveMap,this.emissiveIntensity=e.emissiveIntensity,this.bumpMap=e.bumpMap,this.bumpScale=e.bumpScale,this.normalMap=e.normalMap,this.normalMapType=e.normalMapType,this.normalScale.copy(e.normalScale),this.displacementMap=e.displacementMap,this.displacementScale=e.displacementScale,this.displacementBias=e.displacementBias,this.roughnessMap=e.roughnessMap,this.metalnessMap=e.metalnessMap,this.alphaMap=e.alphaMap,this.envMap=e.envMap,this.envMapRotation.copy(e.envMapRotation),this.envMapIntensity=e.envMapIntensity,this.wireframe=e.wireframe,this.wireframeLinewidth=e.wireframeLinewidth,this.wireframeLinecap=e.wireframeLinecap,this.wireframeLinejoin=e.wireframeLinejoin,this.flatShading=e.flatShading,this.fog=e.fog,this}}class Si extends pt{static get type(){return"MeshPhysicalMaterial"}constructor(e){super(),this.isMeshPhysicalMaterial=!0,this.defines={STANDARD:"",PHYSICAL:""},this.anisotropyRotation=0,this.anisotropyMap=null,this.clearcoatMap=null,this.clearcoatRoughness=0,this.clearcoatRoughnessMap=null,this.clearcoatNormalScale=new Q(1,1),this.clearcoatNormalMap=null,this.ior=1.5,Object.defineProperty(this,"reflectivity",{get:function(){return Tt(2.5*(this.ior-1)/(this.ior+1),0,1)},set:function(t){this.ior=(1+.4*t)/(1-.4*t)}}),this.iridescenceMap=null,this.iridescenceIOR=1.3,this.iridescenceThicknessRange=[100,400],this.iridescenceThicknessMap=null,this.sheenColor=new ge(0),this.sheenColorMap=null,this.sheenRoughness=1,this.sheenRoughnessMap=null,this.transmissionMap=null,this.thickness=0,this.thicknessMap=null,this.attenuationDistance=1/0,this.attenuationColor=new ge(1,1,1),this.specularIntensity=1,this.specularIntensityMap=null,this.specularColor=new ge(1,1,1),this.specularColorMap=null,this._anisotropy=0,this._clearcoat=0,this._dispersion=0,this._iridescence=0,this._sheen=0,this._transmission=0,this.setValues(e)}get anisotropy(){return this._anisotropy}set anisotropy(e){this._anisotropy>0!=e>0&&this.version++,this._anisotropy=e}get clearcoat(){return this._clearcoat}set clearcoat(e){this._clearcoat>0!=e>0&&this.version++,this._clearcoat=e}get iridescence(){return this._iridescence}set iridescence(e){this._iridescence>0!=e>0&&this.version++,this._iridescence=e}get dispersion(){return this._dispersion}set dispersion(e){this._dispersion>0!=e>0&&this.version++,this._dispersion=e}get sheen(){return this._sheen}set sheen(e){this._sheen>0!=e>0&&this.version++,this._sheen=e}get transmission(){return this._transmission}set transmission(e){this._transmission>0!=e>0&&this.version++,this._transmission=e}copy(e){return super.copy(e),this.defines={STANDARD:"",PHYSICAL:""},this.anisotropy=e.anisotropy,this.anisotropyRotation=e.anisotropyRotation,this.anisotropyMap=e.anisotropyMap,this.clearcoat=e.clearcoat,this.clearcoatMap=e.clearcoatMap,this.clearcoatRoughness=e.clearcoatRoughness,this.clearcoatRoughnessMap=e.clearcoatRoughnessMap,this.clearcoatNormalMap=e.clearcoatNormalMap,this.clearcoatNormalScale.copy(e.clearcoatNormalScale),this.dispersion=e.dispersion,this.ior=e.ior,this.iridescence=e.iridescence,this.iridescenceMap=e.iridescenceMap,this.iridescenceIOR=e.iridescenceIOR,this.iridescenceThicknessRange=[...e.iridescenceThicknessRange],this.iridescenceThicknessMap=e.iridescenceThicknessMap,this.sheen=e.sheen,this.sheenColor.copy(e.sheenColor),this.sheenColorMap=e.sheenColorMap,this.sheenRoughness=e.sheenRoughness,this.sheenRoughnessMap=e.sheenRoughnessMap,this.transmission=e.transmission,this.transmissionMap=e.transmissionMap,this.thickness=e.thickness,this.thicknessMap=e.thicknessMap,this.attenuationDistance=e.attenuationDistance,this.attenuationColor.copy(e.attenuationColor),this.specularIntensity=e.specularIntensity,this.specularIntensityMap=e.specularIntensityMap,this.specularColor.copy(e.specularColor),this.specularColorMap=e.specularColorMap,this}}function Ir(r,e,t){return!r||!t&&r.constructor===e?r:typeof e.BYTES_PER_ELEMENT=="number"?new e(r):Array.prototype.slice.call(r)}function Nv(r){return ArrayBuffer.isView(r)&&!(r instanceof DataView)}function Uv(r){function e(n,s){return r[n]-r[s]}const t=r.length,i=new Array(t);for(let n=0;n!==t;++n)i[n]=n;return i.sort(e),i}function Kc(r,e,t){const i=r.length,n=new r.constructor(i);for(let s=0,a=0;a!==i;++s){const o=t[s]*e;for(let l=0;l!==e;++l)n[a++]=r[o+l]}return n}function vu(r,e,t,i){let n=1,s=r[0];for(;s!==void 0&&s[i]===void 0;)s=r[n++];if(s===void 0)return;let a=s[i];if(a!==void 0)if(Array.isArray(a))do a=s[i],a!==void 0&&(e.push(s.time),t.push.apply(t,a)),s=r[n++];while(s!==void 0);else if(a.toArray!==void 0)do a=s[i],a!==void 0&&(e.push(s.time),a.toArray(t,t.length)),s=r[n++];while(s!==void 0);else do a=s[i],a!==void 0&&(e.push(s.time),t.push(a)),s=r[n++];while(s!==void 0)}class Ks{constructor(e,t,i,n){this.parameterPositions=e,this._cachedIndex=0,this.resultBuffer=n!==void 0?n:new t.constructor(i),this.sampleValues=t,this.valueSize=i,this.settings=null,this.DefaultSettings_={}}evaluate(e){const t=this.parameterPositions;let i=this._cachedIndex,n=t[i],s=t[i-1];e:{t:{let a;i:{n:if(!(e<n)){for(let o=i+2;;){if(n===void 0){if(e<s)break n;return i=t.length,this._cachedIndex=i,this.copySampleValue_(i-1)}if(i===o)break;if(s=n,n=t[++i],e<n)break t}a=t.length;break i}if(!(e>=s)){const o=t[1];e<o&&(i=2,s=o);for(let l=i-2;;){if(s===void 0)return this._cachedIndex=0,this.copySampleValue_(0);if(i===l)break;if(n=s,s=t[--i-1],e>=s)break t}a=i,i=0;break i}break e}for(;i<a;){const o=i+a>>>1;e<t[o]?a=o:i=o+1}if(n=t[i],s=t[i-1],s===void 0)return this._cachedIndex=0,this.copySampleValue_(0);if(n===void 0)return i=t.length,this._cachedIndex=i,this.copySampleValue_(i-1)}this._cachedIndex=i,this.intervalChanged_(i,s,n)}return this.interpolate_(i,s,e,n)}getSettings_(){return this.settings||this.DefaultSettings_}copySampleValue_(e){const t=this.resultBuffer,i=this.sampleValues,n=this.valueSize,s=e*n;for(let a=0;a!==n;++a)t[a]=i[s+a];return t}interpolate_(){throw new Error("call to abstract method")}intervalChanged_(){}}class Fv extends Ks{constructor(e,t,i,n){super(e,t,i,n),this._weightPrev=-0,this._offsetPrev=-0,this._weightNext=-0,this._offsetNext=-0,this.DefaultSettings_={endingStart:Wn,endingEnd:Wn}}intervalChanged_(e,t,i){const n=this.parameterPositions;let s=e-2,a=e+1,o=n[s],l=n[a];if(o===void 0)switch(this.getSettings_().endingStart){case Vn:s=e,o=2*t-i;break;case Xr:s=n.length-2,o=t+n[s]-n[s+1];break;default:s=e,o=i}if(l===void 0)switch(this.getSettings_().endingEnd){case Vn:a=e,l=2*i-t;break;case Xr:a=1,l=i+n[1]-n[0];break;default:a=e-1,l=t}const c=(i-t)*.5,h=this.valueSize;this._weightPrev=c/(t-o),this._weightNext=c/(l-i),this._offsetPrev=s*h,this._offsetNext=a*h}interpolate_(e,t,i,n){const s=this.resultBuffer,a=this.sampleValues,o=this.valueSize,l=e*o,c=l-o,h=this._offsetPrev,d=this._offsetNext,u=this._weightPrev,f=this._weightNext,g=(i-t)/(n-t),v=g*g,m=v*g,p=-u*m+2*u*v-u*g,w=(1+u)*m+(-1.5-2*u)*v+(-.5+u)*g+1,M=(-1-f)*m+(1.5+f)*v+.5*g,x=f*m-f*v;for(let R=0;R!==o;++R)s[R]=p*a[h+R]+w*a[c+R]+M*a[l+R]+x*a[d+R];return s}}class xu extends Ks{constructor(e,t,i,n){super(e,t,i,n)}interpolate_(e,t,i,n){const s=this.resultBuffer,a=this.sampleValues,o=this.valueSize,l=e*o,c=l-o,h=(i-t)/(n-t),d=1-h;for(let u=0;u!==o;++u)s[u]=a[c+u]*d+a[l+u]*h;return s}}class Bv extends Ks{constructor(e,t,i,n){super(e,t,i,n)}interpolate_(e){return this.copySampleValue_(e-1)}}class bi{constructor(e,t,i,n){if(e===void 0)throw new Error("THREE.KeyframeTrack: track name is undefined");if(t===void 0||t.length===0)throw new Error("THREE.KeyframeTrack: no keyframes in track named "+e);this.name=e,this.times=Ir(t,this.TimeBufferType),this.values=Ir(i,this.ValueBufferType),this.setInterpolation(n||this.DefaultInterpolation)}static toJSON(e){const t=e.constructor;let i;if(t.toJSON!==this.toJSON)i=t.toJSON(e);else{i={name:e.name,times:Ir(e.times,Array),values:Ir(e.values,Array)};const n=e.getInterpolation();n!==e.DefaultInterpolation&&(i.interpolation=n)}return i.type=e.ValueTypeName,i}InterpolantFactoryMethodDiscrete(e){return new Bv(this.times,this.values,this.getValueSize(),e)}InterpolantFactoryMethodLinear(e){return new xu(this.times,this.values,this.getValueSize(),e)}InterpolantFactoryMethodSmooth(e){return new Fv(this.times,this.values,this.getValueSize(),e)}setInterpolation(e){let t;switch(e){case Gs:t=this.InterpolantFactoryMethodDiscrete;break;case Hs:t=this.InterpolantFactoryMethodLinear;break;case la:t=this.InterpolantFactoryMethodSmooth;break}if(t===void 0){const i="unsupported interpolation for "+this.ValueTypeName+" keyframe track named "+this.name;if(this.createInterpolant===void 0)if(e!==this.DefaultInterpolation)this.setInterpolation(this.DefaultInterpolation);else throw new Error(i);return console.warn("THREE.KeyframeTrack:",i),this}return this.createInterpolant=t,this}getInterpolation(){switch(this.createInterpolant){case this.InterpolantFactoryMethodDiscrete:return Gs;case this.InterpolantFactoryMethodLinear:return Hs;case this.InterpolantFactoryMethodSmooth:return la}}getValueSize(){return this.values.length/this.times.length}shift(e){if(e!==0){const t=this.times;for(let i=0,n=t.length;i!==n;++i)t[i]+=e}return this}scale(e){if(e!==1){const t=this.times;for(let i=0,n=t.length;i!==n;++i)t[i]*=e}return this}trim(e,t){const i=this.times,n=i.length;let s=0,a=n-1;for(;s!==n&&i[s]<e;)++s;for(;a!==-1&&i[a]>t;)--a;if(++a,s!==0||a!==n){s>=a&&(a=Math.max(a,1),s=a-1);const o=this.getValueSize();this.times=i.slice(s,a),this.values=this.values.slice(s*o,a*o)}return this}validate(){let e=!0;const t=this.getValueSize();t-Math.floor(t)!==0&&(console.error("THREE.KeyframeTrack: Invalid value size in track.",this),e=!1);const i=this.times,n=this.values,s=i.length;s===0&&(console.error("THREE.KeyframeTrack: Track is empty.",this),e=!1);let a=null;for(let o=0;o!==s;o++){const l=i[o];if(typeof l=="number"&&isNaN(l)){console.error("THREE.KeyframeTrack: Time is not a valid number.",this,o,l),e=!1;break}if(a!==null&&a>l){console.error("THREE.KeyframeTrack: Out of order keys.",this,o,l,a),e=!1;break}a=l}if(n!==void 0&&Nv(n))for(let o=0,l=n.length;o!==l;++o){const c=n[o];if(isNaN(c)){console.error("THREE.KeyframeTrack: Value is not a valid number.",this,o,c),e=!1;break}}return e}optimize(){const e=this.times.slice(),t=this.values.slice(),i=this.getValueSize(),n=this.getInterpolation()===la,s=e.length-1;let a=1;for(let o=1;o<s;++o){let l=!1;const c=e[o],h=e[o+1];if(c!==h&&(o!==1||c!==e[0]))if(n)l=!0;else{const d=o*i,u=d-i,f=d+i;for(let g=0;g!==i;++g){const v=t[d+g];if(v!==t[u+g]||v!==t[f+g]){l=!0;break}}}if(l){if(o!==a){e[a]=e[o];const d=o*i,u=a*i;for(let f=0;f!==i;++f)t[u+f]=t[d+f]}++a}}if(s>0){e[a]=e[s];for(let o=s*i,l=a*i,c=0;c!==i;++c)t[l+c]=t[o+c];++a}return a!==e.length?(this.times=e.slice(0,a),this.values=t.slice(0,a*i)):(this.times=e,this.values=t),this}clone(){const e=this.times.slice(),t=this.values.slice(),i=this.constructor,n=new i(this.name,e,t);return n.createInterpolant=this.createInterpolant,n}}bi.prototype.TimeBufferType=Float32Array;bi.prototype.ValueBufferType=Float32Array;bi.prototype.DefaultInterpolation=Hs;class ds extends bi{constructor(e,t,i){super(e,t,i)}}ds.prototype.ValueTypeName="bool";ds.prototype.ValueBufferType=Array;ds.prototype.DefaultInterpolation=Gs;ds.prototype.InterpolantFactoryMethodLinear=void 0;ds.prototype.InterpolantFactoryMethodSmooth=void 0;class _u extends bi{}_u.prototype.ValueTypeName="color";class rs extends bi{}rs.prototype.ValueTypeName="number";class Ov extends Ks{constructor(e,t,i,n){super(e,t,i,n)}interpolate_(e,t,i,n){const s=this.resultBuffer,a=this.sampleValues,o=this.valueSize,l=(i-t)/(n-t);let c=e*o;for(let h=c+o;c!==h;c+=4)Qt.slerpFlat(s,0,a,c-o,a,c,l);return s}}class as extends bi{InterpolantFactoryMethodLinear(e){return new Ov(this.times,this.values,this.getValueSize(),e)}}as.prototype.ValueTypeName="quaternion";as.prototype.InterpolantFactoryMethodSmooth=void 0;class fs extends bi{constructor(e,t,i){super(e,t,i)}}fs.prototype.ValueTypeName="string";fs.prototype.ValueBufferType=Array;fs.prototype.DefaultInterpolation=Gs;fs.prototype.InterpolantFactoryMethodLinear=void 0;fs.prototype.InterpolantFactoryMethodSmooth=void 0;class os extends bi{}os.prototype.ValueTypeName="vector";class Wo{constructor(e="",t=-1,i=[],n=sl){this.name=e,this.tracks=i,this.duration=t,this.blendMode=n,this.uuid=ai(),this.duration<0&&this.resetDuration()}static parse(e){const t=[],i=e.tracks,n=1/(e.fps||1);for(let a=0,o=i.length;a!==o;++a)t.push(zv(i[a]).scale(n));const s=new this(e.name,e.duration,t,e.blendMode);return s.uuid=e.uuid,s}static toJSON(e){const t=[],i=e.tracks,n={name:e.name,duration:e.duration,tracks:t,uuid:e.uuid,blendMode:e.blendMode};for(let s=0,a=i.length;s!==a;++s)t.push(bi.toJSON(i[s]));return n}static CreateFromMorphTargetSequence(e,t,i,n){const s=t.length,a=[];for(let o=0;o<s;o++){let l=[],c=[];l.push((o+s-1)%s,o,(o+1)%s),c.push(0,1,0);const h=Uv(l);l=Kc(l,1,h),c=Kc(c,1,h),!n&&l[0]===0&&(l.push(s),c.push(c[0])),a.push(new rs(".morphTargetInfluences["+t[o].name+"]",l,c).scale(1/i))}return new this(e,-1,a)}static findByName(e,t){let i=e;if(!Array.isArray(e)){const n=e;i=n.geometry&&n.geometry.animations||n.animations}for(let n=0;n<i.length;n++)if(i[n].name===t)return i[n];return null}static CreateClipsFromMorphTargetSequences(e,t,i){const n={},s=/^([\w-]*?)([\d]+)$/;for(let o=0,l=e.length;o<l;o++){const c=e[o],h=c.name.match(s);if(h&&h.length>1){const d=h[1];let u=n[d];u||(n[d]=u=[]),u.push(c)}}const a=[];for(const o in n)a.push(this.CreateFromMorphTargetSequence(o,n[o],t,i));return a}static parseAnimation(e,t){if(!e)return console.error("THREE.AnimationClip: No animation in JSONLoader data."),null;const i=function(d,u,f,g,v){if(f.length!==0){const m=[],p=[];vu(f,m,p,g),m.length!==0&&v.push(new d(u,m,p))}},n=[],s=e.name||"default",a=e.fps||30,o=e.blendMode;let l=e.length||-1;const c=e.hierarchy||[];for(let d=0;d<c.length;d++){const u=c[d].keys;if(!(!u||u.length===0))if(u[0].morphTargets){const f={};let g;for(g=0;g<u.length;g++)if(u[g].morphTargets)for(let v=0;v<u[g].morphTargets.length;v++)f[u[g].morphTargets[v]]=-1;for(const v in f){const m=[],p=[];for(let w=0;w!==u[g].morphTargets.length;++w){const M=u[g];m.push(M.time),p.push(M.morphTarget===v?1:0)}n.push(new rs(".morphTargetInfluence["+v+"]",m,p))}l=f.length*a}else{const f=".bones["+t[d].name+"]";i(os,f+".position",u,"pos",n),i(as,f+".quaternion",u,"rot",n),i(os,f+".scale",u,"scl",n)}}return n.length===0?null:new this(s,l,n,o)}resetDuration(){const e=this.tracks;let t=0;for(let i=0,n=e.length;i!==n;++i){const s=this.tracks[i];t=Math.max(t,s.times[s.times.length-1])}return this.duration=t,this}trim(){for(let e=0;e<this.tracks.length;e++)this.tracks[e].trim(0,this.duration);return this}validate(){let e=!0;for(let t=0;t<this.tracks.length;t++)e=e&&this.tracks[t].validate();return e}optimize(){for(let e=0;e<this.tracks.length;e++)this.tracks[e].optimize();return this}clone(){const e=[];for(let t=0;t<this.tracks.length;t++)e.push(this.tracks[t].clone());return new this.constructor(this.name,this.duration,e,this.blendMode)}toJSON(){return this.constructor.toJSON(this)}}function kv(r){switch(r.toLowerCase()){case"scalar":case"double":case"float":case"number":case"integer":return rs;case"vector":case"vector2":case"vector3":case"vector4":return os;case"color":return _u;case"quaternion":return as;case"bool":case"boolean":return ds;case"string":return fs}throw new Error("THREE.KeyframeTrack: Unsupported typeName: "+r)}function zv(r){if(r.type===void 0)throw new Error("THREE.KeyframeTrack: track type undefined, can not parse");const e=kv(r.type);if(r.times===void 0){const t=[],i=[];vu(r.keys,t,i,"value"),r.times=t,r.values=i}return e.parse!==void 0?e.parse(r):new e(r.name,r.times,r.values,r.interpolation)}const $i={enabled:!1,files:{},add:function(r,e){this.enabled!==!1&&(this.files[r]=e)},get:function(r){if(this.enabled!==!1)return this.files[r]},remove:function(r){delete this.files[r]},clear:function(){this.files={}}};class Gv{constructor(e,t,i){const n=this;let s=!1,a=0,o=0,l;const c=[];this.onStart=void 0,this.onLoad=e,this.onProgress=t,this.onError=i,this.itemStart=function(h){o++,s===!1&&n.onStart!==void 0&&n.onStart(h,a,o),s=!0},this.itemEnd=function(h){a++,n.onProgress!==void 0&&n.onProgress(h,a,o),a===o&&(s=!1,n.onLoad!==void 0&&n.onLoad())},this.itemError=function(h){n.onError!==void 0&&n.onError(h)},this.resolveURL=function(h){return l?l(h):h},this.setURLModifier=function(h){return l=h,this},this.addHandler=function(h,d){return c.push(h,d),this},this.removeHandler=function(h){const d=c.indexOf(h);return d!==-1&&c.splice(d,2),this},this.getHandler=function(h){for(let d=0,u=c.length;d<u;d+=2){const f=c[d],g=c[d+1];if(f.global&&(f.lastIndex=0),f.test(h))return g}return null}}}const Hv=new Gv;class ps{constructor(e){this.manager=e!==void 0?e:Hv,this.crossOrigin="anonymous",this.withCredentials=!1,this.path="",this.resourcePath="",this.requestHeader={}}load(){}loadAsync(e,t){const i=this;return new Promise(function(n,s){i.load(e,n,t,s)})}parse(){}setCrossOrigin(e){return this.crossOrigin=e,this}setWithCredentials(e){return this.withCredentials=e,this}setPath(e){return this.path=e,this}setResourcePath(e){return this.resourcePath=e,this}setRequestHeader(e){return this.requestHeader=e,this}}ps.DEFAULT_MATERIAL_NAME="__DEFAULT";const Pi={};class Wv extends Error{constructor(e,t){super(e),this.response=t}}class yu extends ps{constructor(e){super(e)}load(e,t,i,n){e===void 0&&(e=""),this.path!==void 0&&(e=this.path+e),e=this.manager.resolveURL(e);const s=$i.get(e);if(s!==void 0)return this.manager.itemStart(e),setTimeout(()=>{t&&t(s),this.manager.itemEnd(e)},0),s;if(Pi[e]!==void 0){Pi[e].push({onLoad:t,onProgress:i,onError:n});return}Pi[e]=[],Pi[e].push({onLoad:t,onProgress:i,onError:n});const a=new Request(e,{headers:new Headers(this.requestHeader),credentials:this.withCredentials?"include":"same-origin"}),o=this.mimeType,l=this.responseType;fetch(a).then(c=>{if(c.status===200||c.status===0){if(c.status===0&&console.warn("THREE.FileLoader: HTTP Status 0 received."),typeof ReadableStream>"u"||c.body===void 0||c.body.getReader===void 0)return c;const h=Pi[e],d=c.body.getReader(),u=c.headers.get("X-File-Size")||c.headers.get("Content-Length"),f=u?parseInt(u):0,g=f!==0;let v=0;const m=new ReadableStream({start(p){w();function w(){d.read().then(({done:M,value:x})=>{if(M)p.close();else{v+=x.byteLength;const R=new ProgressEvent("progress",{lengthComputable:g,loaded:v,total:f});for(let E=0,C=h.length;E<C;E++){const L=h[E];L.onProgress&&L.onProgress(R)}p.enqueue(x),w()}},M=>{p.error(M)})}}});return new Response(m)}else throw new Wv(`fetch for "${c.url}" responded with ${c.status}: ${c.statusText}`,c)}).then(c=>{switch(l){case"arraybuffer":return c.arrayBuffer();case"blob":return c.blob();case"document":return c.text().then(h=>new DOMParser().parseFromString(h,o));case"json":return c.json();default:if(o===void 0)return c.text();{const d=/charset="?([^;"\s]*)"?/i.exec(o),u=d&&d[1]?d[1].toLowerCase():void 0,f=new TextDecoder(u);return c.arrayBuffer().then(g=>f.decode(g))}}}).then(c=>{$i.add(e,c);const h=Pi[e];delete Pi[e];for(let d=0,u=h.length;d<u;d++){const f=h[d];f.onLoad&&f.onLoad(c)}}).catch(c=>{const h=Pi[e];if(h===void 0)throw this.manager.itemError(e),c;delete Pi[e];for(let d=0,u=h.length;d<u;d++){const f=h[d];f.onError&&f.onError(c)}this.manager.itemError(e)}).finally(()=>{this.manager.itemEnd(e)}),this.manager.itemStart(e)}setResponseType(e){return this.responseType=e,this}setMimeType(e){return this.mimeType=e,this}}class Vv extends ps{constructor(e){super(e)}load(e,t,i,n){this.path!==void 0&&(e=this.path+e),e=this.manager.resolveURL(e);const s=this,a=$i.get(e);if(a!==void 0)return s.manager.itemStart(e),setTimeout(function(){t&&t(a),s.manager.itemEnd(e)},0),a;const o=Ws("img");function l(){h(),$i.add(e,this),t&&t(this),s.manager.itemEnd(e)}function c(d){h(),n&&n(d),s.manager.itemError(e),s.manager.itemEnd(e)}function h(){o.removeEventListener("load",l,!1),o.removeEventListener("error",c,!1)}return o.addEventListener("load",l,!1),o.addEventListener("error",c,!1),e.slice(0,5)!=="data:"&&this.crossOrigin!==void 0&&(o.crossOrigin=this.crossOrigin),s.manager.itemStart(e),o.src=e,o}}class Mu extends ps{constructor(e){super(e)}load(e,t,i,n){const s=new wt,a=new Vv(this.manager);return a.setCrossOrigin(this.crossOrigin),a.setPath(this.path),a.load(e,function(o){s.image=o,s.needsUpdate=!0,t!==void 0&&t(s)},i,n),s}}class ra extends ft{constructor(e,t=1){super(),this.isLight=!0,this.type="Light",this.color=new ge(e),this.intensity=t}dispose(){}copy(e,t){return super.copy(e,t),this.color.copy(e.color),this.intensity=e.intensity,this}toJSON(e){const t=super.toJSON(e);return t.object.color=this.color.getHex(),t.object.intensity=this.intensity,this.groundColor!==void 0&&(t.object.groundColor=this.groundColor.getHex()),this.distance!==void 0&&(t.object.distance=this.distance),this.angle!==void 0&&(t.object.angle=this.angle),this.decay!==void 0&&(t.object.decay=this.decay),this.penumbra!==void 0&&(t.object.penumbra=this.penumbra),this.shadow!==void 0&&(t.object.shadow=this.shadow.toJSON()),this.target!==void 0&&(t.object.target=this.target.uuid),t}}class Xv extends ra{constructor(e,t,i){super(e,i),this.isHemisphereLight=!0,this.type="HemisphereLight",this.position.copy(ft.DEFAULT_UP),this.updateMatrix(),this.groundColor=new ge(t)}copy(e,t){return super.copy(e,t),this.groundColor.copy(e.groundColor),this}}const Wa=new Oe,jc=new y,Jc=new y;class xl{constructor(e){this.camera=e,this.intensity=1,this.bias=0,this.normalBias=0,this.radius=1,this.blurSamples=8,this.mapSize=new Q(512,512),this.map=null,this.mapPass=null,this.matrix=new Oe,this.autoUpdate=!0,this.needsUpdate=!1,this._frustum=new ol,this._frameExtents=new Q(1,1),this._viewportCount=1,this._viewports=[new tt(0,0,1,1)]}getViewportCount(){return this._viewportCount}getFrustum(){return this._frustum}updateMatrices(e){const t=this.camera,i=this.matrix;jc.setFromMatrixPosition(e.matrixWorld),t.position.copy(jc),Jc.setFromMatrixPosition(e.target.matrixWorld),t.lookAt(Jc),t.updateMatrixWorld(),Wa.multiplyMatrices(t.projectionMatrix,t.matrixWorldInverse),this._frustum.setFromProjectionMatrix(Wa),i.set(.5,0,0,.5,0,.5,0,.5,0,0,.5,.5,0,0,0,1),i.multiply(Wa)}getViewport(e){return this._viewports[e]}getFrameExtents(){return this._frameExtents}dispose(){this.map&&this.map.dispose(),this.mapPass&&this.mapPass.dispose()}copy(e){return this.camera=e.camera.clone(),this.intensity=e.intensity,this.bias=e.bias,this.radius=e.radius,this.mapSize.copy(e.mapSize),this}clone(){return new this.constructor().copy(this)}toJSON(){const e={};return this.intensity!==1&&(e.intensity=this.intensity),this.bias!==0&&(e.bias=this.bias),this.normalBias!==0&&(e.normalBias=this.normalBias),this.radius!==1&&(e.radius=this.radius),(this.mapSize.x!==512||this.mapSize.y!==512)&&(e.mapSize=this.mapSize.toArray()),e.camera=this.camera.toJSON(!1).object,delete e.camera.matrix,e}}class Yv extends xl{constructor(){super(new kt(50,1,.5,500)),this.isSpotLightShadow=!0,this.focus=1}updateMatrices(e){const t=this.camera,i=ns*2*e.angle*this.focus,n=this.mapSize.width/this.mapSize.height,s=e.distance||t.far;(i!==t.fov||n!==t.aspect||s!==t.far)&&(t.fov=i,t.aspect=n,t.far=s,t.updateProjectionMatrix()),super.updateMatrices(e)}copy(e){return super.copy(e),this.focus=e.focus,this}}class Zv extends ra{constructor(e,t,i=0,n=Math.PI/3,s=0,a=2){super(e,t),this.isSpotLight=!0,this.type="SpotLight",this.position.copy(ft.DEFAULT_UP),this.updateMatrix(),this.target=new ft,this.distance=i,this.angle=n,this.penumbra=s,this.decay=a,this.map=null,this.shadow=new Yv}get power(){return this.intensity*Math.PI}set power(e){this.intensity=e/Math.PI}dispose(){this.shadow.dispose()}copy(e,t){return super.copy(e,t),this.distance=e.distance,this.angle=e.angle,this.penumbra=e.penumbra,this.decay=e.decay,this.target=e.target.clone(),this.shadow=e.shadow.clone(),this}}const Qc=new Oe,Es=new y,Va=new y;class qv extends xl{constructor(){super(new kt(90,1,.5,500)),this.isPointLightShadow=!0,this._frameExtents=new Q(4,2),this._viewportCount=6,this._viewports=[new tt(2,1,1,1),new tt(0,1,1,1),new tt(3,1,1,1),new tt(1,1,1,1),new tt(3,0,1,1),new tt(1,0,1,1)],this._cubeDirections=[new y(1,0,0),new y(-1,0,0),new y(0,0,1),new y(0,0,-1),new y(0,1,0),new y(0,-1,0)],this._cubeUps=[new y(0,1,0),new y(0,1,0),new y(0,1,0),new y(0,1,0),new y(0,0,1),new y(0,0,-1)]}updateMatrices(e,t=0){const i=this.camera,n=this.matrix,s=e.distance||i.far;s!==i.far&&(i.far=s,i.updateProjectionMatrix()),Es.setFromMatrixPosition(e.matrixWorld),i.position.copy(Es),Va.copy(i.position),Va.add(this._cubeDirections[t]),i.up.copy(this._cubeUps[t]),i.lookAt(Va),i.updateMatrixWorld(),n.makeTranslation(-Es.x,-Es.y,-Es.z),Qc.multiplyMatrices(i.projectionMatrix,i.matrixWorldInverse),this._frustum.setFromProjectionMatrix(Qc)}}class Vo extends ra{constructor(e,t,i=0,n=2){super(e,t),this.isPointLight=!0,this.type="PointLight",this.distance=i,this.decay=n,this.shadow=new qv}get power(){return this.intensity*4*Math.PI}set power(e){this.intensity=e/(4*Math.PI)}dispose(){this.shadow.dispose()}copy(e,t){return super.copy(e,t),this.distance=e.distance,this.decay=e.decay,this.shadow=e.shadow.clone(),this}}class Kv extends xl{constructor(){super(new $r(-5,5,5,-5,.5,500)),this.isDirectionalLightShadow=!0}}class wu extends ra{constructor(e,t){super(e,t),this.isDirectionalLight=!0,this.type="DirectionalLight",this.position.copy(ft.DEFAULT_UP),this.updateMatrix(),this.target=new ft,this.shadow=new Kv}dispose(){this.shadow.dispose()}copy(e){return super.copy(e),this.target=e.target.clone(),this.shadow=e.shadow.clone(),this}}class Os{static decodeText(e){if(console.warn("THREE.LoaderUtils: decodeText() has been deprecated with r165 and will be removed with r175. Use TextDecoder instead."),typeof TextDecoder<"u")return new TextDecoder().decode(e);let t="";for(let i=0,n=e.length;i<n;i++)t+=String.fromCharCode(e[i]);try{return decodeURIComponent(escape(t))}catch{return t}}static extractUrlBase(e){const t=e.lastIndexOf("/");return t===-1?"./":e.slice(0,t+1)}static resolveURL(e,t){return typeof e!="string"||e===""?"":(/^https?:\/\//i.test(t)&&/^\//.test(e)&&(t=t.replace(/(^https?:\/\/[^\/]+).*/i,"$1")),/^(https?:)?\/\//i.test(e)||/^data:.*,.*$/i.test(e)||/^blob:.*$/i.test(e)?e:t+e)}}class jv extends ps{constructor(e){super(e),this.isImageBitmapLoader=!0,typeof createImageBitmap>"u"&&console.warn("THREE.ImageBitmapLoader: createImageBitmap() not supported."),typeof fetch>"u"&&console.warn("THREE.ImageBitmapLoader: fetch() not supported."),this.options={premultiplyAlpha:"none"}}setOptions(e){return this.options=e,this}load(e,t,i,n){e===void 0&&(e=""),this.path!==void 0&&(e=this.path+e),e=this.manager.resolveURL(e);const s=this,a=$i.get(e);if(a!==void 0){if(s.manager.itemStart(e),a.then){a.then(c=>{t&&t(c),s.manager.itemEnd(e)}).catch(c=>{n&&n(c)});return}return setTimeout(function(){t&&t(a),s.manager.itemEnd(e)},0),a}const o={};o.credentials=this.crossOrigin==="anonymous"?"same-origin":"include",o.headers=this.requestHeader;const l=fetch(e,o).then(function(c){return c.blob()}).then(function(c){return createImageBitmap(c,Object.assign(s.options,{colorSpaceConversion:"none"}))}).then(function(c){return $i.add(e,c),t&&t(c),s.manager.itemEnd(e),c}).catch(function(c){n&&n(c),$i.remove(e),s.manager.itemError(e),s.manager.itemEnd(e)});$i.add(e,l),s.manager.itemStart(e)}}class Su{constructor(e=!0){this.autoStart=e,this.startTime=0,this.oldTime=0,this.elapsedTime=0,this.running=!1}start(){this.startTime=$c(),this.oldTime=this.startTime,this.elapsedTime=0,this.running=!0}stop(){this.getElapsedTime(),this.running=!1,this.autoStart=!1}getElapsedTime(){return this.getDelta(),this.elapsedTime}getDelta(){let e=0;if(this.autoStart&&!this.running)return this.start(),0;if(this.running){const t=$c();e=(t-this.oldTime)/1e3,this.oldTime=t,this.elapsedTime+=e}return e}}function $c(){return performance.now()}class Jv{constructor(e,t,i){this.binding=e,this.valueSize=i;let n,s,a;switch(t){case"quaternion":n=this._slerp,s=this._slerpAdditive,a=this._setAdditiveIdentityQuaternion,this.buffer=new Float64Array(i*6),this._workIndex=5;break;case"string":case"bool":n=this._select,s=this._select,a=this._setAdditiveIdentityOther,this.buffer=new Array(i*5);break;default:n=this._lerp,s=this._lerpAdditive,a=this._setAdditiveIdentityNumeric,this.buffer=new Float64Array(i*5)}this._mixBufferRegion=n,this._mixBufferRegionAdditive=s,this._setIdentity=a,this._origIndex=3,this._addIndex=4,this.cumulativeWeight=0,this.cumulativeWeightAdditive=0,this.useCount=0,this.referenceCount=0}accumulate(e,t){const i=this.buffer,n=this.valueSize,s=e*n+n;let a=this.cumulativeWeight;if(a===0){for(let o=0;o!==n;++o)i[s+o]=i[o];a=t}else{a+=t;const o=t/a;this._mixBufferRegion(i,s,0,o,n)}this.cumulativeWeight=a}accumulateAdditive(e){const t=this.buffer,i=this.valueSize,n=i*this._addIndex;this.cumulativeWeightAdditive===0&&this._setIdentity(),this._mixBufferRegionAdditive(t,n,0,e,i),this.cumulativeWeightAdditive+=e}apply(e){const t=this.valueSize,i=this.buffer,n=e*t+t,s=this.cumulativeWeight,a=this.cumulativeWeightAdditive,o=this.binding;if(this.cumulativeWeight=0,this.cumulativeWeightAdditive=0,s<1){const l=t*this._origIndex;this._mixBufferRegion(i,n,l,1-s,t)}a>0&&this._mixBufferRegionAdditive(i,n,this._addIndex*t,1,t);for(let l=t,c=t+t;l!==c;++l)if(i[l]!==i[l+t]){o.setValue(i,n);break}}saveOriginalState(){const e=this.binding,t=this.buffer,i=this.valueSize,n=i*this._origIndex;e.getValue(t,n);for(let s=i,a=n;s!==a;++s)t[s]=t[n+s%i];this._setIdentity(),this.cumulativeWeight=0,this.cumulativeWeightAdditive=0}restoreOriginalState(){const e=this.valueSize*3;this.binding.setValue(this.buffer,e)}_setAdditiveIdentityNumeric(){const e=this._addIndex*this.valueSize,t=e+this.valueSize;for(let i=e;i<t;i++)this.buffer[i]=0}_setAdditiveIdentityQuaternion(){this._setAdditiveIdentityNumeric(),this.buffer[this._addIndex*this.valueSize+3]=1}_setAdditiveIdentityOther(){const e=this._origIndex*this.valueSize,t=this._addIndex*this.valueSize;for(let i=0;i<this.valueSize;i++)this.buffer[t+i]=this.buffer[e+i]}_select(e,t,i,n,s){if(n>=.5)for(let a=0;a!==s;++a)e[t+a]=e[i+a]}_slerp(e,t,i,n){Qt.slerpFlat(e,t,e,t,e,i,n)}_slerpAdditive(e,t,i,n,s){const a=this._workIndex*s;Qt.multiplyQuaternionsFlat(e,a,e,t,e,i),Qt.slerpFlat(e,t,e,t,e,a,n)}_lerp(e,t,i,n,s){const a=1-n;for(let o=0;o!==s;++o){const l=t+o;e[l]=e[l]*a+e[i+o]*n}}_lerpAdditive(e,t,i,n,s){for(let a=0;a!==s;++a){const o=t+a;e[o]=e[o]+e[i+a]*n}}}const _l="\\[\\]\\.:\\/",Qv=new RegExp("["+_l+"]","g"),yl="[^"+_l+"]",$v="[^"+_l.replace("\\.","")+"]",ex=/((?:WC+[\/:])*)/.source.replace("WC",yl),tx=/(WCOD+)?/.source.replace("WCOD",$v),ix=/(?:\.(WC+)(?:\[(.+)\])?)?/.source.replace("WC",yl),nx=/\.(WC+)(?:\[(.+)\])?/.source.replace("WC",yl),sx=new RegExp("^"+ex+tx+ix+nx+"$"),rx=["material","materials","bones","map"];class ax{constructor(e,t,i){const n=i||st.parseTrackName(t);this._targetGroup=e,this._bindings=e.subscribe_(t,n)}getValue(e,t){this.bind();const i=this._targetGroup.nCachedObjects_,n=this._bindings[i];n!==void 0&&n.getValue(e,t)}setValue(e,t){const i=this._bindings;for(let n=this._targetGroup.nCachedObjects_,s=i.length;n!==s;++n)i[n].setValue(e,t)}bind(){const e=this._bindings;for(let t=this._targetGroup.nCachedObjects_,i=e.length;t!==i;++t)e[t].bind()}unbind(){const e=this._bindings;for(let t=this._targetGroup.nCachedObjects_,i=e.length;t!==i;++t)e[t].unbind()}}class st{constructor(e,t,i){this.path=t,this.parsedPath=i||st.parseTrackName(t),this.node=st.findNode(e,this.parsedPath.nodeName),this.rootNode=e,this.getValue=this._getValue_unbound,this.setValue=this._setValue_unbound}static create(e,t,i){return e&&e.isAnimationObjectGroup?new st.Composite(e,t,i):new st(e,t,i)}static sanitizeNodeName(e){return e.replace(/\s/g,"_").replace(Qv,"")}static parseTrackName(e){const t=sx.exec(e);if(t===null)throw new Error("PropertyBinding: Cannot parse trackName: "+e);const i={nodeName:t[2],objectName:t[3],objectIndex:t[4],propertyName:t[5],propertyIndex:t[6]},n=i.nodeName&&i.nodeName.lastIndexOf(".");if(n!==void 0&&n!==-1){const s=i.nodeName.substring(n+1);rx.indexOf(s)!==-1&&(i.nodeName=i.nodeName.substring(0,n),i.objectName=s)}if(i.propertyName===null||i.propertyName.length===0)throw new Error("PropertyBinding: can not parse propertyName from trackName: "+e);return i}static findNode(e,t){if(t===void 0||t===""||t==="."||t===-1||t===e.name||t===e.uuid)return e;if(e.skeleton){const i=e.skeleton.getBoneByName(t);if(i!==void 0)return i}if(e.children){const i=function(s){for(let a=0;a<s.length;a++){const o=s[a];if(o.name===t||o.uuid===t)return o;const l=i(o.children);if(l)return l}return null},n=i(e.children);if(n)return n}return null}_getValue_unavailable(){}_setValue_unavailable(){}_getValue_direct(e,t){e[t]=this.targetObject[this.propertyName]}_getValue_array(e,t){const i=this.resolvedProperty;for(let n=0,s=i.length;n!==s;++n)e[t++]=i[n]}_getValue_arrayElement(e,t){e[t]=this.resolvedProperty[this.propertyIndex]}_getValue_toArray(e,t){this.resolvedProperty.toArray(e,t)}_setValue_direct(e,t){this.targetObject[this.propertyName]=e[t]}_setValue_direct_setNeedsUpdate(e,t){this.targetObject[this.propertyName]=e[t],this.targetObject.needsUpdate=!0}_setValue_direct_setMatrixWorldNeedsUpdate(e,t){this.targetObject[this.propertyName]=e[t],this.targetObject.matrixWorldNeedsUpdate=!0}_setValue_array(e,t){const i=this.resolvedProperty;for(let n=0,s=i.length;n!==s;++n)i[n]=e[t++]}_setValue_array_setNeedsUpdate(e,t){const i=this.resolvedProperty;for(let n=0,s=i.length;n!==s;++n)i[n]=e[t++];this.targetObject.needsUpdate=!0}_setValue_array_setMatrixWorldNeedsUpdate(e,t){const i=this.resolvedProperty;for(let n=0,s=i.length;n!==s;++n)i[n]=e[t++];this.targetObject.matrixWorldNeedsUpdate=!0}_setValue_arrayElement(e,t){this.resolvedProperty[this.propertyIndex]=e[t]}_setValue_arrayElement_setNeedsUpdate(e,t){this.resolvedProperty[this.propertyIndex]=e[t],this.targetObject.needsUpdate=!0}_setValue_arrayElement_setMatrixWorldNeedsUpdate(e,t){this.resolvedProperty[this.propertyIndex]=e[t],this.targetObject.matrixWorldNeedsUpdate=!0}_setValue_fromArray(e,t){this.resolvedProperty.fromArray(e,t)}_setValue_fromArray_setNeedsUpdate(e,t){this.resolvedProperty.fromArray(e,t),this.targetObject.needsUpdate=!0}_setValue_fromArray_setMatrixWorldNeedsUpdate(e,t){this.resolvedProperty.fromArray(e,t),this.targetObject.matrixWorldNeedsUpdate=!0}_getValue_unbound(e,t){this.bind(),this.getValue(e,t)}_setValue_unbound(e,t){this.bind(),this.setValue(e,t)}bind(){let e=this.node;const t=this.parsedPath,i=t.objectName,n=t.propertyName;let s=t.propertyIndex;if(e||(e=st.findNode(this.rootNode,t.nodeName),this.node=e),this.getValue=this._getValue_unavailable,this.setValue=this._setValue_unavailable,!e){console.warn("THREE.PropertyBinding: No target node found for track: "+this.path+".");return}if(i){let c=t.objectIndex;switch(i){case"materials":if(!e.material){console.error("THREE.PropertyBinding: Can not bind to material as node does not have a material.",this);return}if(!e.material.materials){console.error("THREE.PropertyBinding: Can not bind to material.materials as node.material does not have a materials array.",this);return}e=e.material.materials;break;case"bones":if(!e.skeleton){console.error("THREE.PropertyBinding: Can not bind to bones as node does not have a skeleton.",this);return}e=e.skeleton.bones;for(let h=0;h<e.length;h++)if(e[h].name===c){c=h;break}break;case"map":if("map"in e){e=e.map;break}if(!e.material){console.error("THREE.PropertyBinding: Can not bind to material as node does not have a material.",this);return}if(!e.material.map){console.error("THREE.PropertyBinding: Can not bind to material.map as node.material does not have a map.",this);return}e=e.material.map;break;default:if(e[i]===void 0){console.error("THREE.PropertyBinding: Can not bind to objectName of node undefined.",this);return}e=e[i]}if(c!==void 0){if(e[c]===void 0){console.error("THREE.PropertyBinding: Trying to bind to objectIndex of objectName, but is undefined.",this,e);return}e=e[c]}}const a=e[n];if(a===void 0){const c=t.nodeName;console.error("THREE.PropertyBinding: Trying to update property for track: "+c+"."+n+" but it wasn't found.",e);return}let o=this.Versioning.None;this.targetObject=e,e.needsUpdate!==void 0?o=this.Versioning.NeedsUpdate:e.matrixWorldNeedsUpdate!==void 0&&(o=this.Versioning.MatrixWorldNeedsUpdate);let l=this.BindingType.Direct;if(s!==void 0){if(n==="morphTargetInfluences"){if(!e.geometry){console.error("THREE.PropertyBinding: Can not bind to morphTargetInfluences because node does not have a geometry.",this);return}if(!e.geometry.morphAttributes){console.error("THREE.PropertyBinding: Can not bind to morphTargetInfluences because node does not have a geometry.morphAttributes.",this);return}e.morphTargetDictionary[s]!==void 0&&(s=e.morphTargetDictionary[s])}l=this.BindingType.ArrayElement,this.resolvedProperty=a,this.propertyIndex=s}else a.fromArray!==void 0&&a.toArray!==void 0?(l=this.BindingType.HasFromToArray,this.resolvedProperty=a):Array.isArray(a)?(l=this.BindingType.EntireArray,this.resolvedProperty=a):this.propertyName=n;this.getValue=this.GetterByBindingType[l],this.setValue=this.SetterByBindingTypeAndVersioning[l][o]}unbind(){this.node=null,this.getValue=this._getValue_unbound,this.setValue=this._setValue_unbound}}st.Composite=ax;st.prototype.BindingType={Direct:0,EntireArray:1,ArrayElement:2,HasFromToArray:3};st.prototype.Versioning={None:0,NeedsUpdate:1,MatrixWorldNeedsUpdate:2};st.prototype.GetterByBindingType=[st.prototype._getValue_direct,st.prototype._getValue_array,st.prototype._getValue_arrayElement,st.prototype._getValue_toArray];st.prototype.SetterByBindingTypeAndVersioning=[[st.prototype._setValue_direct,st.prototype._setValue_direct_setNeedsUpdate,st.prototype._setValue_direct_setMatrixWorldNeedsUpdate],[st.prototype._setValue_array,st.prototype._setValue_array_setNeedsUpdate,st.prototype._setValue_array_setMatrixWorldNeedsUpdate],[st.prototype._setValue_arrayElement,st.prototype._setValue_arrayElement_setNeedsUpdate,st.prototype._setValue_arrayElement_setMatrixWorldNeedsUpdate],[st.prototype._setValue_fromArray,st.prototype._setValue_fromArray_setNeedsUpdate,st.prototype._setValue_fromArray_setMatrixWorldNeedsUpdate]];class ox{constructor(e,t,i=null,n=t.blendMode){this._mixer=e,this._clip=t,this._localRoot=i,this.blendMode=n;const s=t.tracks,a=s.length,o=new Array(a),l={endingStart:Wn,endingEnd:Wn};for(let c=0;c!==a;++c){const h=s[c].createInterpolant(null);o[c]=h,h.settings=l}this._interpolantSettings=l,this._interpolants=o,this._propertyBindings=new Array(a),this._cacheIndex=null,this._byClipCacheIndex=null,this._timeScaleInterpolant=null,this._weightInterpolant=null,this.loop=ad,this._loopCount=-1,this._startTime=null,this.time=0,this.timeScale=1,this._effectiveTimeScale=1,this.weight=1,this._effectiveWeight=1,this.repetitions=1/0,this.paused=!1,this.enabled=!0,this.clampWhenFinished=!1,this.zeroSlopeAtStart=!0,this.zeroSlopeAtEnd=!0}play(){return this._mixer._activateAction(this),this}stop(){return this._mixer._deactivateAction(this),this.reset()}reset(){return this.paused=!1,this.enabled=!0,this.time=0,this._loopCount=-1,this._startTime=null,this.stopFading().stopWarping()}isRunning(){return this.enabled&&!this.paused&&this.timeScale!==0&&this._startTime===null&&this._mixer._isActiveAction(this)}isScheduled(){return this._mixer._isActiveAction(this)}startAt(e){return this._startTime=e,this}setLoop(e,t){return this.loop=e,this.repetitions=t,this}setEffectiveWeight(e){return this.weight=e,this._effectiveWeight=this.enabled?e:0,this.stopFading()}getEffectiveWeight(){return this._effectiveWeight}fadeIn(e){return this._scheduleFading(e,0,1)}fadeOut(e){return this._scheduleFading(e,1,0)}crossFadeFrom(e,t,i){if(e.fadeOut(t),this.fadeIn(t),i){const n=this._clip.duration,s=e._clip.duration,a=s/n,o=n/s;e.warp(1,a,t),this.warp(o,1,t)}return this}crossFadeTo(e,t,i){return e.crossFadeFrom(this,t,i)}stopFading(){const e=this._weightInterpolant;return e!==null&&(this._weightInterpolant=null,this._mixer._takeBackControlInterpolant(e)),this}setEffectiveTimeScale(e){return this.timeScale=e,this._effectiveTimeScale=this.paused?0:e,this.stopWarping()}getEffectiveTimeScale(){return this._effectiveTimeScale}setDuration(e){return this.timeScale=this._clip.duration/e,this.stopWarping()}syncWith(e){return this.time=e.time,this.timeScale=e.timeScale,this.stopWarping()}halt(e){return this.warp(this._effectiveTimeScale,0,e)}warp(e,t,i){const n=this._mixer,s=n.time,a=this.timeScale;let o=this._timeScaleInterpolant;o===null&&(o=n._lendControlInterpolant(),this._timeScaleInterpolant=o);const l=o.parameterPositions,c=o.sampleValues;return l[0]=s,l[1]=s+i,c[0]=e/a,c[1]=t/a,this}stopWarping(){const e=this._timeScaleInterpolant;return e!==null&&(this._timeScaleInterpolant=null,this._mixer._takeBackControlInterpolant(e)),this}getMixer(){return this._mixer}getClip(){return this._clip}getRoot(){return this._localRoot||this._mixer._root}_update(e,t,i,n){if(!this.enabled){this._updateWeight(e);return}const s=this._startTime;if(s!==null){const l=(e-s)*i;l<0||i===0?t=0:(this._startTime=null,t=i*l)}t*=this._updateTimeScale(e);const a=this._updateTime(t),o=this._updateWeight(e);if(o>0){const l=this._interpolants,c=this._propertyBindings;switch(this.blendMode){case ld:for(let h=0,d=l.length;h!==d;++h)l[h].evaluate(a),c[h].accumulateAdditive(o);break;case sl:default:for(let h=0,d=l.length;h!==d;++h)l[h].evaluate(a),c[h].accumulate(n,o)}}}_updateWeight(e){let t=0;if(this.enabled){t=this.weight;const i=this._weightInterpolant;if(i!==null){const n=i.evaluate(e)[0];t*=n,e>i.parameterPositions[1]&&(this.stopFading(),n===0&&(this.enabled=!1))}}return this._effectiveWeight=t,t}_updateTimeScale(e){let t=0;if(!this.paused){t=this.timeScale;const i=this._timeScaleInterpolant;if(i!==null){const n=i.evaluate(e)[0];t*=n,e>i.parameterPositions[1]&&(this.stopWarping(),t===0?this.paused=!0:this.timeScale=t)}}return this._effectiveTimeScale=t,t}_updateTime(e){const t=this._clip.duration,i=this.loop;let n=this.time+e,s=this._loopCount;const a=i===od;if(e===0)return s===-1?n:a&&(s&1)===1?t-n:n;if(i===Fh){s===-1&&(this._loopCount=0,this._setEndings(!0,!0,!1));e:{if(n>=t)n=t;else if(n<0)n=0;else{this.time=n;break e}this.clampWhenFinished?this.paused=!0:this.enabled=!1,this.time=n,this._mixer.dispatchEvent({type:"finished",action:this,direction:e<0?-1:1})}}else{if(s===-1&&(e>=0?(s=0,this._setEndings(!0,this.repetitions===0,a)):this._setEndings(this.repetitions===0,!0,a)),n>=t||n<0){const o=Math.floor(n/t);n-=t*o,s+=Math.abs(o);const l=this.repetitions-s;if(l<=0)this.clampWhenFinished?this.paused=!0:this.enabled=!1,n=e>0?t:0,this.time=n,this._mixer.dispatchEvent({type:"finished",action:this,direction:e>0?1:-1});else{if(l===1){const c=e<0;this._setEndings(c,!c,a)}else this._setEndings(!1,!1,a);this._loopCount=s,this.time=n,this._mixer.dispatchEvent({type:"loop",action:this,loopDelta:o})}}else this.time=n;if(a&&(s&1)===1)return t-n}return n}_setEndings(e,t,i){const n=this._interpolantSettings;i?(n.endingStart=Vn,n.endingEnd=Vn):(e?n.endingStart=this.zeroSlopeAtStart?Vn:Wn:n.endingStart=Xr,t?n.endingEnd=this.zeroSlopeAtEnd?Vn:Wn:n.endingEnd=Xr)}_scheduleFading(e,t,i){const n=this._mixer,s=n.time;let a=this._weightInterpolant;a===null&&(a=n._lendControlInterpolant(),this._weightInterpolant=a);const o=a.parameterPositions,l=a.sampleValues;return o[0]=s,l[0]=t,o[1]=s+e,l[1]=i,this}}const lx=new Float32Array(1);class cx extends yn{constructor(e){super(),this._root=e,this._initMemoryManager(),this._accuIndex=0,this.time=0,this.timeScale=1}_bindAction(e,t){const i=e._localRoot||this._root,n=e._clip.tracks,s=n.length,a=e._propertyBindings,o=e._interpolants,l=i.uuid,c=this._bindingsByRootAndName;let h=c[l];h===void 0&&(h={},c[l]=h);for(let d=0;d!==s;++d){const u=n[d],f=u.name;let g=h[f];if(g!==void 0)++g.referenceCount,a[d]=g;else{if(g=a[d],g!==void 0){g._cacheIndex===null&&(++g.referenceCount,this._addInactiveBinding(g,l,f));continue}const v=t&&t._propertyBindings[d].binding.parsedPath;g=new Jv(st.create(i,f,v),u.ValueTypeName,u.getValueSize()),++g.referenceCount,this._addInactiveBinding(g,l,f),a[d]=g}o[d].resultBuffer=g.buffer}}_activateAction(e){if(!this._isActiveAction(e)){if(e._cacheIndex===null){const i=(e._localRoot||this._root).uuid,n=e._clip.uuid,s=this._actionsByClip[n];this._bindAction(e,s&&s.knownActions[0]),this._addInactiveAction(e,n,i)}const t=e._propertyBindings;for(let i=0,n=t.length;i!==n;++i){const s=t[i];s.useCount++===0&&(this._lendBinding(s),s.saveOriginalState())}this._lendAction(e)}}_deactivateAction(e){if(this._isActiveAction(e)){const t=e._propertyBindings;for(let i=0,n=t.length;i!==n;++i){const s=t[i];--s.useCount===0&&(s.restoreOriginalState(),this._takeBackBinding(s))}this._takeBackAction(e)}}_initMemoryManager(){this._actions=[],this._nActiveActions=0,this._actionsByClip={},this._bindings=[],this._nActiveBindings=0,this._bindingsByRootAndName={},this._controlInterpolants=[],this._nActiveControlInterpolants=0;const e=this;this.stats={actions:{get total(){return e._actions.length},get inUse(){return e._nActiveActions}},bindings:{get total(){return e._bindings.length},get inUse(){return e._nActiveBindings}},controlInterpolants:{get total(){return e._controlInterpolants.length},get inUse(){return e._nActiveControlInterpolants}}}}_isActiveAction(e){const t=e._cacheIndex;return t!==null&&t<this._nActiveActions}_addInactiveAction(e,t,i){const n=this._actions,s=this._actionsByClip;let a=s[t];if(a===void 0)a={knownActions:[e],actionByRoot:{}},e._byClipCacheIndex=0,s[t]=a;else{const o=a.knownActions;e._byClipCacheIndex=o.length,o.push(e)}e._cacheIndex=n.length,n.push(e),a.actionByRoot[i]=e}_removeInactiveAction(e){const t=this._actions,i=t[t.length-1],n=e._cacheIndex;i._cacheIndex=n,t[n]=i,t.pop(),e._cacheIndex=null;const s=e._clip.uuid,a=this._actionsByClip,o=a[s],l=o.knownActions,c=l[l.length-1],h=e._byClipCacheIndex;c._byClipCacheIndex=h,l[h]=c,l.pop(),e._byClipCacheIndex=null;const d=o.actionByRoot,u=(e._localRoot||this._root).uuid;delete d[u],l.length===0&&delete a[s],this._removeInactiveBindingsForAction(e)}_removeInactiveBindingsForAction(e){const t=e._propertyBindings;for(let i=0,n=t.length;i!==n;++i){const s=t[i];--s.referenceCount===0&&this._removeInactiveBinding(s)}}_lendAction(e){const t=this._actions,i=e._cacheIndex,n=this._nActiveActions++,s=t[n];e._cacheIndex=n,t[n]=e,s._cacheIndex=i,t[i]=s}_takeBackAction(e){const t=this._actions,i=e._cacheIndex,n=--this._nActiveActions,s=t[n];e._cacheIndex=n,t[n]=e,s._cacheIndex=i,t[i]=s}_addInactiveBinding(e,t,i){const n=this._bindingsByRootAndName,s=this._bindings;let a=n[t];a===void 0&&(a={},n[t]=a),a[i]=e,e._cacheIndex=s.length,s.push(e)}_removeInactiveBinding(e){const t=this._bindings,i=e.binding,n=i.rootNode.uuid,s=i.path,a=this._bindingsByRootAndName,o=a[n],l=t[t.length-1],c=e._cacheIndex;l._cacheIndex=c,t[c]=l,t.pop(),delete o[s],Object.keys(o).length===0&&delete a[n]}_lendBinding(e){const t=this._bindings,i=e._cacheIndex,n=this._nActiveBindings++,s=t[n];e._cacheIndex=n,t[n]=e,s._cacheIndex=i,t[i]=s}_takeBackBinding(e){const t=this._bindings,i=e._cacheIndex,n=--this._nActiveBindings,s=t[n];e._cacheIndex=n,t[n]=e,s._cacheIndex=i,t[i]=s}_lendControlInterpolant(){const e=this._controlInterpolants,t=this._nActiveControlInterpolants++;let i=e[t];return i===void 0&&(i=new xu(new Float32Array(2),new Float32Array(2),1,lx),i.__cacheIndex=t,e[t]=i),i}_takeBackControlInterpolant(e){const t=this._controlInterpolants,i=e.__cacheIndex,n=--this._nActiveControlInterpolants,s=t[n];e.__cacheIndex=n,t[n]=e,s.__cacheIndex=i,t[i]=s}clipAction(e,t,i){const n=t||this._root,s=n.uuid;let a=typeof e=="string"?Wo.findByName(n,e):e;const o=a!==null?a.uuid:e,l=this._actionsByClip[o];let c=null;if(i===void 0&&(a!==null?i=a.blendMode:i=sl),l!==void 0){const d=l.actionByRoot[s];if(d!==void 0&&d.blendMode===i)return d;c=l.knownActions[0],a===null&&(a=c._clip)}if(a===null)return null;const h=new ox(this,a,t,i);return this._bindAction(h,c),this._addInactiveAction(h,o,s),h}existingAction(e,t){const i=t||this._root,n=i.uuid,s=typeof e=="string"?Wo.findByName(i,e):e,a=s?s.uuid:e,o=this._actionsByClip[a];return o!==void 0&&o.actionByRoot[n]||null}stopAllAction(){const e=this._actions,t=this._nActiveActions;for(let i=t-1;i>=0;--i)e[i].stop();return this}update(e){e*=this.timeScale;const t=this._actions,i=this._nActiveActions,n=this.time+=e,s=Math.sign(e),a=this._accuIndex^=1;for(let c=0;c!==i;++c)t[c]._update(n,e,s,a);const o=this._bindings,l=this._nActiveBindings;for(let c=0;c!==l;++c)o[c].apply(a);return this}setTime(e){this.time=0;for(let t=0;t<this._actions.length;t++)this._actions[t].time=0;return this.update(e)}getRoot(){return this._root}uncacheClip(e){const t=this._actions,i=e.uuid,n=this._actionsByClip,s=n[i];if(s!==void 0){const a=s.knownActions;for(let o=0,l=a.length;o!==l;++o){const c=a[o];this._deactivateAction(c);const h=c._cacheIndex,d=t[t.length-1];c._cacheIndex=null,c._byClipCacheIndex=null,d._cacheIndex=h,t[h]=d,t.pop(),this._removeInactiveBindingsForAction(c)}delete n[i]}}uncacheRoot(e){const t=e.uuid,i=this._actionsByClip;for(const a in i){const o=i[a].actionByRoot,l=o[t];l!==void 0&&(this._deactivateAction(l),this._removeInactiveAction(l))}const n=this._bindingsByRootAndName,s=n[t];if(s!==void 0)for(const a in s){const o=s[a];o.restoreOriginalState(),this._removeInactiveBinding(o)}}uncacheAction(e,t){const i=this.existingAction(e,t);i!==null&&(this._deactivateAction(i),this._removeInactiveAction(i))}}const eh=new Oe;class hx{constructor(e,t,i=0,n=1/0){this.ray=new qs(e,t),this.near=i,this.far=n,this.camera=null,this.layers=new al,this.params={Mesh:{},Line:{threshold:1},LOD:{},Points:{threshold:1},Sprite:{}}}set(e,t){this.ray.set(e,t)}setFromCamera(e,t){t.isPerspectiveCamera?(this.ray.origin.setFromMatrixPosition(t.matrixWorld),this.ray.direction.set(e.x,e.y,.5).unproject(t).sub(this.ray.origin).normalize(),this.camera=t):t.isOrthographicCamera?(this.ray.origin.set(e.x,e.y,(t.near+t.far)/(t.near-t.far)).unproject(t),this.ray.direction.set(0,0,-1).transformDirection(t.matrixWorld),this.camera=t):console.error("THREE.Raycaster: Unsupported camera type: "+t.type)}setFromXRController(e){return eh.identity().extractRotation(e.matrixWorld),this.ray.origin.setFromMatrixPosition(e.matrixWorld),this.ray.direction.set(0,0,-1).applyMatrix4(eh),this}intersectObject(e,t=!0,i=[]){return Xo(e,this,i,t),i.sort(th),i}intersectObjects(e,t=!0,i=[]){for(let n=0,s=e.length;n<s;n++)Xo(e[n],this,i,t);return i.sort(th),i}}function th(r,e){return r.distance-e.distance}function Xo(r,e,t,i){let n=!0;if(r.layers.test(e.layers)&&r.raycast(e,t)===!1&&(n=!1),n===!0&&i===!0){const s=r.children;for(let a=0,o=s.length;a<o;a++)Xo(s[a],e,t,!0)}}typeof __THREE_DEVTOOLS__<"u"&&__THREE_DEVTOOLS__.dispatchEvent(new CustomEvent("register",{detail:{revision:Ko}}));typeof window<"u"&&(window.__THREE__?console.warn("WARNING: Multiple instances of Three.js being imported."):window.__THREE__=Ko);const bu={name:"CopyShader",uniforms:{tDiffuse:{value:null},opacity:{value:1}},vertexShader:`

		varying vec2 vUv;

		void main() {

			vUv = uv;
			gl_Position = projectionMatrix * modelViewMatrix * vec4( position, 1.0 );

		}`,fragmentShader:`

		uniform float opacity;

		uniform sampler2D tDiffuse;

		varying vec2 vUv;

		void main() {

			vec4 texel = texture2D( tDiffuse, vUv );
			gl_FragColor = opacity * texel;


		}`};class wn{constructor(){this.isPass=!0,this.enabled=!0,this.needsSwap=!0,this.clear=!1,this.renderToScreen=!1}setSize(){}render(){console.error("THREE.Pass: .render() must be implemented in derived pass.")}dispose(){}}const ux=new $r(-1,1,1,-1,0,1);class dx extends vt{constructor(){super(),this.setAttribute("position",new et([-1,3,0,-1,-1,0,3,-1,0],3)),this.setAttribute("uv",new et([0,2,0,0,2,0],2))}}const fx=new dx;class aa{constructor(e){this._mesh=new Fe(fx,e)}dispose(){this._mesh.geometry.dispose()}render(e){e.render(this._mesh,ux)}get material(){return this._mesh.material}set material(e){this._mesh.material=e}}class Tu extends wn{constructor(e,t){super(),this.textureID=t!==void 0?t:"tDiffuse",e instanceof gt?(this.uniforms=e.uniforms,this.material=e):e&&(this.uniforms=yi.clone(e.uniforms),this.material=new gt({name:e.name!==void 0?e.name:"unspecified",defines:Object.assign({},e.defines),uniforms:this.uniforms,vertexShader:e.vertexShader,fragmentShader:e.fragmentShader})),this.fsQuad=new aa(this.material)}render(e,t,i){this.uniforms[this.textureID]&&(this.uniforms[this.textureID].value=i.texture),this.fsQuad.material=this.material,this.renderToScreen?(e.setRenderTarget(null),this.fsQuad.render(e)):(e.setRenderTarget(t),this.clear&&e.clear(e.autoClearColor,e.autoClearDepth,e.autoClearStencil),this.fsQuad.render(e))}dispose(){this.material.dispose(),this.fsQuad.dispose()}}class ih extends wn{constructor(e,t){super(),this.scene=e,this.camera=t,this.clear=!0,this.needsSwap=!1,this.inverse=!1}render(e,t,i){const n=e.getContext(),s=e.state;s.buffers.color.setMask(!1),s.buffers.depth.setMask(!1),s.buffers.color.setLocked(!0),s.buffers.depth.setLocked(!0);let a,o;this.inverse?(a=0,o=1):(a=1,o=0),s.buffers.stencil.setTest(!0),s.buffers.stencil.setOp(n.REPLACE,n.REPLACE,n.REPLACE),s.buffers.stencil.setFunc(n.ALWAYS,a,4294967295),s.buffers.stencil.setClear(o),s.buffers.stencil.setLocked(!0),e.setRenderTarget(i),this.clear&&e.clear(),e.render(this.scene,this.camera),e.setRenderTarget(t),this.clear&&e.clear(),e.render(this.scene,this.camera),s.buffers.color.setLocked(!1),s.buffers.depth.setLocked(!1),s.buffers.color.setMask(!0),s.buffers.depth.setMask(!0),s.buffers.stencil.setLocked(!1),s.buffers.stencil.setFunc(n.EQUAL,1,4294967295),s.buffers.stencil.setOp(n.KEEP,n.KEEP,n.KEEP),s.buffers.stencil.setLocked(!0)}}class px extends wn{constructor(){super(),this.needsSwap=!1}render(e){e.state.buffers.stencil.setLocked(!1),e.state.buffers.stencil.setTest(!1)}}class mx{constructor(e,t){if(this.renderer=e,this._pixelRatio=e.getPixelRatio(),t===void 0){const i=e.getSize(new Q);this._width=i.width,this._height=i.height,t=new Zt(this._width*this._pixelRatio,this._height*this._pixelRatio,{type:ri}),t.texture.name="EffectComposer.rt1"}else this._width=t.width,this._height=t.height;this.renderTarget1=t,this.renderTarget2=t.clone(),this.renderTarget2.texture.name="EffectComposer.rt2",this.writeBuffer=this.renderTarget1,this.readBuffer=this.renderTarget2,this.renderToScreen=!0,this.passes=[],this.copyPass=new Tu(bu),this.copyPass.material.blending=Bi,this.clock=new Su}swapBuffers(){const e=this.readBuffer;this.readBuffer=this.writeBuffer,this.writeBuffer=e}addPass(e){this.passes.push(e),e.setSize(this._width*this._pixelRatio,this._height*this._pixelRatio)}insertPass(e,t){this.passes.splice(t,0,e),e.setSize(this._width*this._pixelRatio,this._height*this._pixelRatio)}removePass(e){const t=this.passes.indexOf(e);t!==-1&&this.passes.splice(t,1)}isLastEnabledPass(e){for(let t=e+1;t<this.passes.length;t++)if(this.passes[t].enabled)return!1;return!0}render(e){e===void 0&&(e=this.clock.getDelta());const t=this.renderer.getRenderTarget();let i=!1;for(let n=0,s=this.passes.length;n<s;n++){const a=this.passes[n];if(a.enabled!==!1){if(a.renderToScreen=this.renderToScreen&&this.isLastEnabledPass(n),a.render(this.renderer,this.writeBuffer,this.readBuffer,e,i),a.needsSwap){if(i){const o=this.renderer.getContext(),l=this.renderer.state.buffers.stencil;l.setFunc(o.NOTEQUAL,1,4294967295),this.copyPass.render(this.renderer,this.writeBuffer,this.readBuffer,e),l.setFunc(o.EQUAL,1,4294967295)}this.swapBuffers()}ih!==void 0&&(a instanceof ih?i=!0:a instanceof px&&(i=!1))}}this.renderer.setRenderTarget(t)}reset(e){if(e===void 0){const t=this.renderer.getSize(new Q);this._pixelRatio=this.renderer.getPixelRatio(),this._width=t.width,this._height=t.height,e=this.renderTarget1.clone(),e.setSize(this._width*this._pixelRatio,this._height*this._pixelRatio)}this.renderTarget1.dispose(),this.renderTarget2.dispose(),this.renderTarget1=e,this.renderTarget2=e.clone(),this.writeBuffer=this.renderTarget1,this.readBuffer=this.renderTarget2}setSize(e,t){this._width=e,this._height=t;const i=this._width*this._pixelRatio,n=this._height*this._pixelRatio;this.renderTarget1.setSize(i,n),this.renderTarget2.setSize(i,n);for(let s=0;s<this.passes.length;s++)this.passes[s].setSize(i,n)}setPixelRatio(e){this._pixelRatio=e,this.setSize(this._width,this._height)}dispose(){this.renderTarget1.dispose(),this.renderTarget2.dispose(),this.copyPass.dispose()}}class gx extends wn{constructor(e,t,i=null,n=null,s=null){super(),this.scene=e,this.camera=t,this.overrideMaterial=i,this.clearColor=n,this.clearAlpha=s,this.clear=!0,this.clearDepth=!1,this.needsSwap=!1,this._oldClearColor=new ge}render(e,t,i){const n=e.autoClear;e.autoClear=!1;let s,a;this.overrideMaterial!==null&&(a=this.scene.overrideMaterial,this.scene.overrideMaterial=this.overrideMaterial),this.clearColor!==null&&(e.getClearColor(this._oldClearColor),e.setClearColor(this.clearColor,e.getClearAlpha())),this.clearAlpha!==null&&(s=e.getClearAlpha(),e.setClearAlpha(this.clearAlpha)),this.clearDepth==!0&&e.clearDepth(),e.setRenderTarget(this.renderToScreen?null:i),this.clear===!0&&e.clear(e.autoClearColor,e.autoClearDepth,e.autoClearStencil),e.render(this.scene,this.camera),this.clearColor!==null&&e.setClearColor(this._oldClearColor),this.clearAlpha!==null&&e.setClearAlpha(s),this.overrideMaterial!==null&&(this.scene.overrideMaterial=a),e.autoClear=n}}const vx={uniforms:{tDiffuse:{value:null},luminosityThreshold:{value:1},smoothWidth:{value:1},defaultColor:{value:new ge(0)},defaultOpacity:{value:0}},vertexShader:`

		varying vec2 vUv;

		void main() {

			vUv = uv;

			gl_Position = projectionMatrix * modelViewMatrix * vec4( position, 1.0 );

		}`,fragmentShader:`

		uniform sampler2D tDiffuse;
		uniform vec3 defaultColor;
		uniform float defaultOpacity;
		uniform float luminosityThreshold;
		uniform float smoothWidth;

		varying vec2 vUv;

		void main() {

			vec4 texel = texture2D( tDiffuse, vUv );

			float v = luminance( texel.xyz );

			vec4 outputColor = vec4( defaultColor.rgb, defaultOpacity );

			float alpha = smoothstep( luminosityThreshold, luminosityThreshold + smoothWidth, v );

			gl_FragColor = mix( outputColor, texel, alpha );

		}`};class ls extends wn{constructor(e,t,i,n){super(),this.strength=t!==void 0?t:1,this.radius=i,this.threshold=n,this.resolution=e!==void 0?new Q(e.x,e.y):new Q(256,256),this.clearColor=new ge(0,0,0),this.renderTargetsHorizontal=[],this.renderTargetsVertical=[],this.nMips=5;let s=Math.round(this.resolution.x/2),a=Math.round(this.resolution.y/2);this.renderTargetBright=new Zt(s,a,{type:ri}),this.renderTargetBright.texture.name="UnrealBloomPass.bright",this.renderTargetBright.texture.generateMipmaps=!1;for(let d=0;d<this.nMips;d++){const u=new Zt(s,a,{type:ri});u.texture.name="UnrealBloomPass.h"+d,u.texture.generateMipmaps=!1,this.renderTargetsHorizontal.push(u);const f=new Zt(s,a,{type:ri});f.texture.name="UnrealBloomPass.v"+d,f.texture.generateMipmaps=!1,this.renderTargetsVertical.push(f),s=Math.round(s/2),a=Math.round(a/2)}const o=vx;this.highPassUniforms=yi.clone(o.uniforms),this.highPassUniforms.luminosityThreshold.value=n,this.highPassUniforms.smoothWidth.value=.01,this.materialHighPassFilter=new gt({uniforms:this.highPassUniforms,vertexShader:o.vertexShader,fragmentShader:o.fragmentShader}),this.separableBlurMaterials=[];const l=[3,5,7,9,11];s=Math.round(this.resolution.x/2),a=Math.round(this.resolution.y/2);for(let d=0;d<this.nMips;d++)this.separableBlurMaterials.push(this.getSeperableBlurMaterial(l[d])),this.separableBlurMaterials[d].uniforms.invSize.value=new Q(1/s,1/a),s=Math.round(s/2),a=Math.round(a/2);this.compositeMaterial=this.getCompositeMaterial(this.nMips),this.compositeMaterial.uniforms.blurTexture1.value=this.renderTargetsVertical[0].texture,this.compositeMaterial.uniforms.blurTexture2.value=this.renderTargetsVertical[1].texture,this.compositeMaterial.uniforms.blurTexture3.value=this.renderTargetsVertical[2].texture,this.compositeMaterial.uniforms.blurTexture4.value=this.renderTargetsVertical[3].texture,this.compositeMaterial.uniforms.blurTexture5.value=this.renderTargetsVertical[4].texture,this.compositeMaterial.uniforms.bloomStrength.value=t,this.compositeMaterial.uniforms.bloomRadius.value=.1;const c=[1,.8,.6,.4,.2];this.compositeMaterial.uniforms.bloomFactors.value=c,this.bloomTintColors=[new y(1,1,1),new y(1,1,1),new y(1,1,1),new y(1,1,1),new y(1,1,1)],this.compositeMaterial.uniforms.bloomTintColors.value=this.bloomTintColors;const h=bu;this.copyUniforms=yi.clone(h.uniforms),this.blendMaterial=new gt({uniforms:this.copyUniforms,vertexShader:h.vertexShader,fragmentShader:h.fragmentShader,blending:Qn,depthTest:!1,depthWrite:!1,transparent:!0}),this.enabled=!0,this.needsSwap=!1,this._oldClearColor=new ge,this.oldClearAlpha=1,this.basic=new Ut,this.fsQuad=new aa(null)}dispose(){for(let e=0;e<this.renderTargetsHorizontal.length;e++)this.renderTargetsHorizontal[e].dispose();for(let e=0;e<this.renderTargetsVertical.length;e++)this.renderTargetsVertical[e].dispose();this.renderTargetBright.dispose();for(let e=0;e<this.separableBlurMaterials.length;e++)this.separableBlurMaterials[e].dispose();this.compositeMaterial.dispose(),this.blendMaterial.dispose(),this.basic.dispose(),this.fsQuad.dispose()}setSize(e,t){let i=Math.round(e/2),n=Math.round(t/2);this.renderTargetBright.setSize(i,n);for(let s=0;s<this.nMips;s++)this.renderTargetsHorizontal[s].setSize(i,n),this.renderTargetsVertical[s].setSize(i,n),this.separableBlurMaterials[s].uniforms.invSize.value=new Q(1/i,1/n),i=Math.round(i/2),n=Math.round(n/2)}render(e,t,i,n,s){e.getClearColor(this._oldClearColor),this.oldClearAlpha=e.getClearAlpha();const a=e.autoClear;e.autoClear=!1,e.setClearColor(this.clearColor,0),s&&e.state.buffers.stencil.setTest(!1),this.renderToScreen&&(this.fsQuad.material=this.basic,this.basic.map=i.texture,e.setRenderTarget(null),e.clear(),this.fsQuad.render(e)),this.highPassUniforms.tDiffuse.value=i.texture,this.highPassUniforms.luminosityThreshold.value=this.threshold,this.fsQuad.material=this.materialHighPassFilter,e.setRenderTarget(this.renderTargetBright),e.clear(),this.fsQuad.render(e);let o=this.renderTargetBright;for(let l=0;l<this.nMips;l++)this.fsQuad.material=this.separableBlurMaterials[l],this.separableBlurMaterials[l].uniforms.colorTexture.value=o.texture,this.separableBlurMaterials[l].uniforms.direction.value=ls.BlurDirectionX,e.setRenderTarget(this.renderTargetsHorizontal[l]),e.clear(),this.fsQuad.render(e),this.separableBlurMaterials[l].uniforms.colorTexture.value=this.renderTargetsHorizontal[l].texture,this.separableBlurMaterials[l].uniforms.direction.value=ls.BlurDirectionY,e.setRenderTarget(this.renderTargetsVertical[l]),e.clear(),this.fsQuad.render(e),o=this.renderTargetsVertical[l];this.fsQuad.material=this.compositeMaterial,this.compositeMaterial.uniforms.bloomStrength.value=this.strength,this.compositeMaterial.uniforms.bloomRadius.value=this.radius,this.compositeMaterial.uniforms.bloomTintColors.value=this.bloomTintColors,e.setRenderTarget(this.renderTargetsHorizontal[0]),e.clear(),this.fsQuad.render(e),this.fsQuad.material=this.blendMaterial,this.copyUniforms.tDiffuse.value=this.renderTargetsHorizontal[0].texture,s&&e.state.buffers.stencil.setTest(!0),this.renderToScreen?(e.setRenderTarget(null),this.fsQuad.render(e)):(e.setRenderTarget(i),this.fsQuad.render(e)),e.setClearColor(this._oldClearColor,this.oldClearAlpha),e.autoClear=a}getSeperableBlurMaterial(e){const t=[];for(let i=0;i<e;i++)t.push(.39894*Math.exp(-.5*i*i/(e*e))/e);return new gt({defines:{KERNEL_RADIUS:e},uniforms:{colorTexture:{value:null},invSize:{value:new Q(.5,.5)},direction:{value:new Q(.5,.5)},gaussianCoefficients:{value:t}},vertexShader:`varying vec2 vUv;
				void main() {
					vUv = uv;
					gl_Position = projectionMatrix * modelViewMatrix * vec4( position, 1.0 );
				}`,fragmentShader:`#include <common>
				varying vec2 vUv;
				uniform sampler2D colorTexture;
				uniform vec2 invSize;
				uniform vec2 direction;
				uniform float gaussianCoefficients[KERNEL_RADIUS];

				void main() {
					float weightSum = gaussianCoefficients[0];
					vec3 diffuseSum = texture2D( colorTexture, vUv ).rgb * weightSum;
					for( int i = 1; i < KERNEL_RADIUS; i ++ ) {
						float x = float(i);
						float w = gaussianCoefficients[i];
						vec2 uvOffset = direction * invSize * x;
						vec3 sample1 = texture2D( colorTexture, vUv + uvOffset ).rgb;
						vec3 sample2 = texture2D( colorTexture, vUv - uvOffset ).rgb;
						diffuseSum += (sample1 + sample2) * w;
						weightSum += 2.0 * w;
					}
					gl_FragColor = vec4(diffuseSum/weightSum, 1.0);
				}`})}getCompositeMaterial(e){return new gt({defines:{NUM_MIPS:e},uniforms:{blurTexture1:{value:null},blurTexture2:{value:null},blurTexture3:{value:null},blurTexture4:{value:null},blurTexture5:{value:null},bloomStrength:{value:1},bloomFactors:{value:null},bloomTintColors:{value:null},bloomRadius:{value:0}},vertexShader:`varying vec2 vUv;
				void main() {
					vUv = uv;
					gl_Position = projectionMatrix * modelViewMatrix * vec4( position, 1.0 );
				}`,fragmentShader:`varying vec2 vUv;
				uniform sampler2D blurTexture1;
				uniform sampler2D blurTexture2;
				uniform sampler2D blurTexture3;
				uniform sampler2D blurTexture4;
				uniform sampler2D blurTexture5;
				uniform float bloomStrength;
				uniform float bloomRadius;
				uniform float bloomFactors[NUM_MIPS];
				uniform vec3 bloomTintColors[NUM_MIPS];

				float lerpBloomFactor(const in float factor) {
					float mirrorFactor = 1.2 - factor;
					return mix(factor, mirrorFactor, bloomRadius);
				}

				void main() {
					gl_FragColor = bloomStrength * ( lerpBloomFactor(bloomFactors[0]) * vec4(bloomTintColors[0], 1.0) * texture2D(blurTexture1, vUv) +
						lerpBloomFactor(bloomFactors[1]) * vec4(bloomTintColors[1], 1.0) * texture2D(blurTexture2, vUv) +
						lerpBloomFactor(bloomFactors[2]) * vec4(bloomTintColors[2], 1.0) * texture2D(blurTexture3, vUv) +
						lerpBloomFactor(bloomFactors[3]) * vec4(bloomTintColors[3], 1.0) * texture2D(blurTexture4, vUv) +
						lerpBloomFactor(bloomFactors[4]) * vec4(bloomTintColors[4], 1.0) * texture2D(blurTexture5, vUv) );
				}`})}}ls.BlurDirectionX=new Q(1,0);ls.BlurDirectionY=new Q(0,1);const xx={name:"OutputShader",uniforms:{tDiffuse:{value:null},toneMappingExposure:{value:1}},vertexShader:`
		precision highp float;

		uniform mat4 modelViewMatrix;
		uniform mat4 projectionMatrix;

		attribute vec3 position;
		attribute vec2 uv;

		varying vec2 vUv;

		void main() {

			vUv = uv;
			gl_Position = projectionMatrix * modelViewMatrix * vec4( position, 1.0 );

		}`,fragmentShader:`
	
		precision highp float;

		uniform sampler2D tDiffuse;

		#include <tonemapping_pars_fragment>
		#include <colorspace_pars_fragment>

		varying vec2 vUv;

		void main() {

			gl_FragColor = texture2D( tDiffuse, vUv );

			// tone mapping

			#ifdef LINEAR_TONE_MAPPING

				gl_FragColor.rgb = LinearToneMapping( gl_FragColor.rgb );

			#elif defined( REINHARD_TONE_MAPPING )

				gl_FragColor.rgb = ReinhardToneMapping( gl_FragColor.rgb );

			#elif defined( CINEON_TONE_MAPPING )

				gl_FragColor.rgb = CineonToneMapping( gl_FragColor.rgb );

			#elif defined( ACES_FILMIC_TONE_MAPPING )

				gl_FragColor.rgb = ACESFilmicToneMapping( gl_FragColor.rgb );

			#elif defined( AGX_TONE_MAPPING )

				gl_FragColor.rgb = AgXToneMapping( gl_FragColor.rgb );

			#elif defined( NEUTRAL_TONE_MAPPING )

				gl_FragColor.rgb = NeutralToneMapping( gl_FragColor.rgb );

			#endif

			// color space

			#ifdef SRGB_TRANSFER

				gl_FragColor = sRGBTransferOETF( gl_FragColor );

			#endif

		}`};class _x extends wn{constructor(){super();const e=xx;this.uniforms=yi.clone(e.uniforms),this.material=new Dv({name:e.name,uniforms:this.uniforms,vertexShader:e.vertexShader,fragmentShader:e.fragmentShader}),this.fsQuad=new aa(this.material),this._outputColorSpace=null,this._toneMapping=null}render(e,t,i){this.uniforms.tDiffuse.value=i.texture,this.uniforms.toneMappingExposure.value=e.toneMappingExposure,(this._outputColorSpace!==e.outputColorSpace||this._toneMapping!==e.toneMapping)&&(this._outputColorSpace=e.outputColorSpace,this._toneMapping=e.toneMapping,this.material.defines={},je.getTransfer(this._outputColorSpace)===at&&(this.material.defines.SRGB_TRANSFER=""),this._toneMapping===yh?this.material.defines.LINEAR_TONE_MAPPING="":this._toneMapping===Mh?this.material.defines.REINHARD_TONE_MAPPING="":this._toneMapping===wh?this.material.defines.CINEON_TONE_MAPPING="":this._toneMapping===jo?this.material.defines.ACES_FILMIC_TONE_MAPPING="":this._toneMapping===Sh?this.material.defines.AGX_TONE_MAPPING="":this._toneMapping===bh&&(this.material.defines.NEUTRAL_TONE_MAPPING=""),this.material.needsUpdate=!0),this.renderToScreen===!0?(e.setRenderTarget(null),this.fsQuad.render(e)):(e.setRenderTarget(t),this.clear&&e.clear(e.autoClearColor,e.autoClearDepth,e.autoClearStencil),this.fsQuad.render(e))}dispose(){this.material.dispose(),this.fsQuad.dispose()}}const Lr={defines:{SMAA_THRESHOLD:"0.1"},uniforms:{tDiffuse:{value:null},resolution:{value:new Q(1/1024,1/512)}},vertexShader:`

		uniform vec2 resolution;

		varying vec2 vUv;
		varying vec4 vOffset[ 3 ];

		void SMAAEdgeDetectionVS( vec2 texcoord ) {
			vOffset[ 0 ] = texcoord.xyxy + resolution.xyxy * vec4( -1.0, 0.0, 0.0,  1.0 ); // WebGL port note: Changed sign in W component
			vOffset[ 1 ] = texcoord.xyxy + resolution.xyxy * vec4(  1.0, 0.0, 0.0, -1.0 ); // WebGL port note: Changed sign in W component
			vOffset[ 2 ] = texcoord.xyxy + resolution.xyxy * vec4( -2.0, 0.0, 0.0,  2.0 ); // WebGL port note: Changed sign in W component
		}

		void main() {

			vUv = uv;

			SMAAEdgeDetectionVS( vUv );

			gl_Position = projectionMatrix * modelViewMatrix * vec4( position, 1.0 );

		}`,fragmentShader:`

		uniform sampler2D tDiffuse;

		varying vec2 vUv;
		varying vec4 vOffset[ 3 ];

		vec4 SMAAColorEdgeDetectionPS( vec2 texcoord, vec4 offset[3], sampler2D colorTex ) {
			vec2 threshold = vec2( SMAA_THRESHOLD, SMAA_THRESHOLD );

			// Calculate color deltas:
			vec4 delta;
			vec3 C = texture2D( colorTex, texcoord ).rgb;

			vec3 Cleft = texture2D( colorTex, offset[0].xy ).rgb;
			vec3 t = abs( C - Cleft );
			delta.x = max( max( t.r, t.g ), t.b );

			vec3 Ctop = texture2D( colorTex, offset[0].zw ).rgb;
			t = abs( C - Ctop );
			delta.y = max( max( t.r, t.g ), t.b );

			// We do the usual threshold:
			vec2 edges = step( threshold, delta.xy );

			// Then discard if there is no edge:
			if ( dot( edges, vec2( 1.0, 1.0 ) ) == 0.0 )
				discard;

			// Calculate right and bottom deltas:
			vec3 Cright = texture2D( colorTex, offset[1].xy ).rgb;
			t = abs( C - Cright );
			delta.z = max( max( t.r, t.g ), t.b );

			vec3 Cbottom  = texture2D( colorTex, offset[1].zw ).rgb;
			t = abs( C - Cbottom );
			delta.w = max( max( t.r, t.g ), t.b );

			// Calculate the maximum delta in the direct neighborhood:
			float maxDelta = max( max( max( delta.x, delta.y ), delta.z ), delta.w );

			// Calculate left-left and top-top deltas:
			vec3 Cleftleft  = texture2D( colorTex, offset[2].xy ).rgb;
			t = abs( C - Cleftleft );
			delta.z = max( max( t.r, t.g ), t.b );

			vec3 Ctoptop = texture2D( colorTex, offset[2].zw ).rgb;
			t = abs( C - Ctoptop );
			delta.w = max( max( t.r, t.g ), t.b );

			// Calculate the final maximum delta:
			maxDelta = max( max( maxDelta, delta.z ), delta.w );

			// Local contrast adaptation in action:
			edges.xy *= step( 0.5 * maxDelta, delta.xy );

			return vec4( edges, 0.0, 0.0 );
		}

		void main() {

			gl_FragColor = SMAAColorEdgeDetectionPS( vUv, vOffset, tDiffuse );

		}`},Pr={defines:{SMAA_MAX_SEARCH_STEPS:"8",SMAA_AREATEX_MAX_DISTANCE:"16",SMAA_AREATEX_PIXEL_SIZE:"( 1.0 / vec2( 160.0, 560.0 ) )",SMAA_AREATEX_SUBTEX_SIZE:"( 1.0 / 7.0 )"},uniforms:{tDiffuse:{value:null},tArea:{value:null},tSearch:{value:null},resolution:{value:new Q(1/1024,1/512)}},vertexShader:`

		uniform vec2 resolution;

		varying vec2 vUv;
		varying vec4 vOffset[ 3 ];
		varying vec2 vPixcoord;

		void SMAABlendingWeightCalculationVS( vec2 texcoord ) {
			vPixcoord = texcoord / resolution;

			// We will use these offsets for the searches later on (see @PSEUDO_GATHER4):
			vOffset[ 0 ] = texcoord.xyxy + resolution.xyxy * vec4( -0.25, 0.125, 1.25, 0.125 ); // WebGL port note: Changed sign in Y and W components
			vOffset[ 1 ] = texcoord.xyxy + resolution.xyxy * vec4( -0.125, 0.25, -0.125, -1.25 ); // WebGL port note: Changed sign in Y and W components

			// And these for the searches, they indicate the ends of the loops:
			vOffset[ 2 ] = vec4( vOffset[ 0 ].xz, vOffset[ 1 ].yw ) + vec4( -2.0, 2.0, -2.0, 2.0 ) * resolution.xxyy * float( SMAA_MAX_SEARCH_STEPS );

		}

		void main() {

			vUv = uv;

			SMAABlendingWeightCalculationVS( vUv );

			gl_Position = projectionMatrix * modelViewMatrix * vec4( position, 1.0 );

		}`,fragmentShader:`

		#define SMAASampleLevelZeroOffset( tex, coord, offset ) texture2D( tex, coord + float( offset ) * resolution, 0.0 )

		uniform sampler2D tDiffuse;
		uniform sampler2D tArea;
		uniform sampler2D tSearch;
		uniform vec2 resolution;

		varying vec2 vUv;
		varying vec4 vOffset[3];
		varying vec2 vPixcoord;

		#if __VERSION__ == 100
		vec2 round( vec2 x ) {
			return sign( x ) * floor( abs( x ) + 0.5 );
		}
		#endif

		float SMAASearchLength( sampler2D searchTex, vec2 e, float bias, float scale ) {
			// Not required if searchTex accesses are set to point:
			// float2 SEARCH_TEX_PIXEL_SIZE = 1.0 / float2(66.0, 33.0);
			// e = float2(bias, 0.0) + 0.5 * SEARCH_TEX_PIXEL_SIZE +
			//     e * float2(scale, 1.0) * float2(64.0, 32.0) * SEARCH_TEX_PIXEL_SIZE;
			e.r = bias + e.r * scale;
			return 255.0 * texture2D( searchTex, e, 0.0 ).r;
		}

		float SMAASearchXLeft( sampler2D edgesTex, sampler2D searchTex, vec2 texcoord, float end ) {
			/**
				* @PSEUDO_GATHER4
				* This texcoord has been offset by (-0.25, -0.125) in the vertex shader to
				* sample between edge, thus fetching four edges in a row.
				* Sampling with different offsets in each direction allows to disambiguate
				* which edges are active from the four fetched ones.
				*/
			vec2 e = vec2( 0.0, 1.0 );

			for ( int i = 0; i < SMAA_MAX_SEARCH_STEPS; i ++ ) { // WebGL port note: Changed while to for
				e = texture2D( edgesTex, texcoord, 0.0 ).rg;
				texcoord -= vec2( 2.0, 0.0 ) * resolution;
				if ( ! ( texcoord.x > end && e.g > 0.8281 && e.r == 0.0 ) ) break;
			}

			// We correct the previous (-0.25, -0.125) offset we applied:
			texcoord.x += 0.25 * resolution.x;

			// The searches are bias by 1, so adjust the coords accordingly:
			texcoord.x += resolution.x;

			// Disambiguate the length added by the last step:
			texcoord.x += 2.0 * resolution.x; // Undo last step
			texcoord.x -= resolution.x * SMAASearchLength(searchTex, e, 0.0, 0.5);

			return texcoord.x;
		}

		float SMAASearchXRight( sampler2D edgesTex, sampler2D searchTex, vec2 texcoord, float end ) {
			vec2 e = vec2( 0.0, 1.0 );

			for ( int i = 0; i < SMAA_MAX_SEARCH_STEPS; i ++ ) { // WebGL port note: Changed while to for
				e = texture2D( edgesTex, texcoord, 0.0 ).rg;
				texcoord += vec2( 2.0, 0.0 ) * resolution;
				if ( ! ( texcoord.x < end && e.g > 0.8281 && e.r == 0.0 ) ) break;
			}

			texcoord.x -= 0.25 * resolution.x;
			texcoord.x -= resolution.x;
			texcoord.x -= 2.0 * resolution.x;
			texcoord.x += resolution.x * SMAASearchLength( searchTex, e, 0.5, 0.5 );

			return texcoord.x;
		}

		float SMAASearchYUp( sampler2D edgesTex, sampler2D searchTex, vec2 texcoord, float end ) {
			vec2 e = vec2( 1.0, 0.0 );

			for ( int i = 0; i < SMAA_MAX_SEARCH_STEPS; i ++ ) { // WebGL port note: Changed while to for
				e = texture2D( edgesTex, texcoord, 0.0 ).rg;
				texcoord += vec2( 0.0, 2.0 ) * resolution; // WebGL port note: Changed sign
				if ( ! ( texcoord.y > end && e.r > 0.8281 && e.g == 0.0 ) ) break;
			}

			texcoord.y -= 0.25 * resolution.y; // WebGL port note: Changed sign
			texcoord.y -= resolution.y; // WebGL port note: Changed sign
			texcoord.y -= 2.0 * resolution.y; // WebGL port note: Changed sign
			texcoord.y += resolution.y * SMAASearchLength( searchTex, e.gr, 0.0, 0.5 ); // WebGL port note: Changed sign

			return texcoord.y;
		}

		float SMAASearchYDown( sampler2D edgesTex, sampler2D searchTex, vec2 texcoord, float end ) {
			vec2 e = vec2( 1.0, 0.0 );

			for ( int i = 0; i < SMAA_MAX_SEARCH_STEPS; i ++ ) { // WebGL port note: Changed while to for
				e = texture2D( edgesTex, texcoord, 0.0 ).rg;
				texcoord -= vec2( 0.0, 2.0 ) * resolution; // WebGL port note: Changed sign
				if ( ! ( texcoord.y < end && e.r > 0.8281 && e.g == 0.0 ) ) break;
			}

			texcoord.y += 0.25 * resolution.y; // WebGL port note: Changed sign
			texcoord.y += resolution.y; // WebGL port note: Changed sign
			texcoord.y += 2.0 * resolution.y; // WebGL port note: Changed sign
			texcoord.y -= resolution.y * SMAASearchLength( searchTex, e.gr, 0.5, 0.5 ); // WebGL port note: Changed sign

			return texcoord.y;
		}

		vec2 SMAAArea( sampler2D areaTex, vec2 dist, float e1, float e2, float offset ) {
			// Rounding prevents precision errors of bilinear filtering:
			vec2 texcoord = float( SMAA_AREATEX_MAX_DISTANCE ) * round( 4.0 * vec2( e1, e2 ) ) + dist;

			// We do a scale and bias for mapping to texel space:
			texcoord = SMAA_AREATEX_PIXEL_SIZE * texcoord + ( 0.5 * SMAA_AREATEX_PIXEL_SIZE );

			// Move to proper place, according to the subpixel offset:
			texcoord.y += SMAA_AREATEX_SUBTEX_SIZE * offset;

			return texture2D( areaTex, texcoord, 0.0 ).rg;
		}

		vec4 SMAABlendingWeightCalculationPS( vec2 texcoord, vec2 pixcoord, vec4 offset[ 3 ], sampler2D edgesTex, sampler2D areaTex, sampler2D searchTex, ivec4 subsampleIndices ) {
			vec4 weights = vec4( 0.0, 0.0, 0.0, 0.0 );

			vec2 e = texture2D( edgesTex, texcoord ).rg;

			if ( e.g > 0.0 ) { // Edge at north
				vec2 d;

				// Find the distance to the left:
				vec2 coords;
				coords.x = SMAASearchXLeft( edgesTex, searchTex, offset[ 0 ].xy, offset[ 2 ].x );
				coords.y = offset[ 1 ].y; // offset[1].y = texcoord.y - 0.25 * resolution.y (@CROSSING_OFFSET)
				d.x = coords.x;

				// Now fetch the left crossing edges, two at a time using bilinear
				// filtering. Sampling at -0.25 (see @CROSSING_OFFSET) enables to
				// discern what value each edge has:
				float e1 = texture2D( edgesTex, coords, 0.0 ).r;

				// Find the distance to the right:
				coords.x = SMAASearchXRight( edgesTex, searchTex, offset[ 0 ].zw, offset[ 2 ].y );
				d.y = coords.x;

				// We want the distances to be in pixel units (doing this here allow to
				// better interleave arithmetic and memory accesses):
				d = d / resolution.x - pixcoord.x;

				// SMAAArea below needs a sqrt, as the areas texture is compressed
				// quadratically:
				vec2 sqrt_d = sqrt( abs( d ) );

				// Fetch the right crossing edges:
				coords.y -= 1.0 * resolution.y; // WebGL port note: Added
				float e2 = SMAASampleLevelZeroOffset( edgesTex, coords, ivec2( 1, 0 ) ).r;

				// Ok, we know how this pattern looks like, now it is time for getting
				// the actual area:
				weights.rg = SMAAArea( areaTex, sqrt_d, e1, e2, float( subsampleIndices.y ) );
			}

			if ( e.r > 0.0 ) { // Edge at west
				vec2 d;

				// Find the distance to the top:
				vec2 coords;

				coords.y = SMAASearchYUp( edgesTex, searchTex, offset[ 1 ].xy, offset[ 2 ].z );
				coords.x = offset[ 0 ].x; // offset[1].x = texcoord.x - 0.25 * resolution.x;
				d.x = coords.y;

				// Fetch the top crossing edges:
				float e1 = texture2D( edgesTex, coords, 0.0 ).g;

				// Find the distance to the bottom:
				coords.y = SMAASearchYDown( edgesTex, searchTex, offset[ 1 ].zw, offset[ 2 ].w );
				d.y = coords.y;

				// We want the distances to be in pixel units:
				d = d / resolution.y - pixcoord.y;

				// SMAAArea below needs a sqrt, as the areas texture is compressed
				// quadratically:
				vec2 sqrt_d = sqrt( abs( d ) );

				// Fetch the bottom crossing edges:
				coords.y -= 1.0 * resolution.y; // WebGL port note: Added
				float e2 = SMAASampleLevelZeroOffset( edgesTex, coords, ivec2( 0, 1 ) ).g;

				// Get the area for this direction:
				weights.ba = SMAAArea( areaTex, sqrt_d, e1, e2, float( subsampleIndices.x ) );
			}

			return weights;
		}

		void main() {

			gl_FragColor = SMAABlendingWeightCalculationPS( vUv, vPixcoord, vOffset, tDiffuse, tArea, tSearch, ivec4( 0.0 ) );

		}`},Xa={uniforms:{tDiffuse:{value:null},tColor:{value:null},resolution:{value:new Q(1/1024,1/512)}},vertexShader:`

		uniform vec2 resolution;

		varying vec2 vUv;
		varying vec4 vOffset[ 2 ];

		void SMAANeighborhoodBlendingVS( vec2 texcoord ) {
			vOffset[ 0 ] = texcoord.xyxy + resolution.xyxy * vec4( -1.0, 0.0, 0.0, 1.0 ); // WebGL port note: Changed sign in W component
			vOffset[ 1 ] = texcoord.xyxy + resolution.xyxy * vec4( 1.0, 0.0, 0.0, -1.0 ); // WebGL port note: Changed sign in W component
		}

		void main() {

			vUv = uv;

			SMAANeighborhoodBlendingVS( vUv );

			gl_Position = projectionMatrix * modelViewMatrix * vec4( position, 1.0 );

		}`,fragmentShader:`

		uniform sampler2D tDiffuse;
		uniform sampler2D tColor;
		uniform vec2 resolution;

		varying vec2 vUv;
		varying vec4 vOffset[ 2 ];

		vec4 SMAANeighborhoodBlendingPS( vec2 texcoord, vec4 offset[ 2 ], sampler2D colorTex, sampler2D blendTex ) {
			// Fetch the blending weights for current pixel:
			vec4 a;
			a.xz = texture2D( blendTex, texcoord ).xz;
			a.y = texture2D( blendTex, offset[ 1 ].zw ).g;
			a.w = texture2D( blendTex, offset[ 1 ].xy ).a;

			// Is there any blending weight with a value greater than 0.0?
			if ( dot(a, vec4( 1.0, 1.0, 1.0, 1.0 )) < 1e-5 ) {
				return texture2D( colorTex, texcoord, 0.0 );
			} else {
				// Up to 4 lines can be crossing a pixel (one through each edge). We
				// favor blending by choosing the line with the maximum weight for each
				// direction:
				vec2 offset;
				offset.x = a.a > a.b ? a.a : -a.b; // left vs. right
				offset.y = a.g > a.r ? -a.g : a.r; // top vs. bottom // WebGL port note: Changed signs

				// Then we go in the direction that has the maximum weight:
				if ( abs( offset.x ) > abs( offset.y )) { // horizontal vs. vertical
					offset.y = 0.0;
				} else {
					offset.x = 0.0;
				}

				// Fetch the opposite color and lerp by hand:
				vec4 C = texture2D( colorTex, texcoord, 0.0 );
				texcoord += sign( offset ) * resolution;
				vec4 Cop = texture2D( colorTex, texcoord, 0.0 );
				float s = abs( offset.x ) > abs( offset.y ) ? abs( offset.x ) : abs( offset.y );

				// WebGL port note: Added gamma correction
				C.xyz = pow(C.xyz, vec3(2.2));
				Cop.xyz = pow(Cop.xyz, vec3(2.2));
				vec4 mixed = mix(C, Cop, s);
				mixed.xyz = pow(mixed.xyz, vec3(1.0 / 2.2));

				return mixed;
			}
		}

		void main() {

			gl_FragColor = SMAANeighborhoodBlendingPS( vUv, vOffset, tColor, tDiffuse );

		}`};class yx extends wn{constructor(e,t){super(),this.edgesRT=new Zt(e,t,{depthBuffer:!1,type:ri}),this.edgesRT.texture.name="SMAAPass.edges",this.weightsRT=new Zt(e,t,{depthBuffer:!1,type:ri}),this.weightsRT.texture.name="SMAAPass.weights";const i=this,n=new Image;n.src=this.getAreaTexture(),n.onload=function(){i.areaTexture.needsUpdate=!0},this.areaTexture=new wt,this.areaTexture.name="SMAAPass.area",this.areaTexture.image=n,this.areaTexture.minFilter=Yt,this.areaTexture.generateMipmaps=!1,this.areaTexture.flipY=!1;const s=new Image;s.src=this.getSearchTexture(),s.onload=function(){i.searchTexture.needsUpdate=!0},this.searchTexture=new wt,this.searchTexture.name="SMAAPass.search",this.searchTexture.image=s,this.searchTexture.magFilter=Rt,this.searchTexture.minFilter=Rt,this.searchTexture.generateMipmaps=!1,this.searchTexture.flipY=!1,this.uniformsEdges=yi.clone(Lr.uniforms),this.uniformsEdges.resolution.value.set(1/e,1/t),this.materialEdges=new gt({defines:Object.assign({},Lr.defines),uniforms:this.uniformsEdges,vertexShader:Lr.vertexShader,fragmentShader:Lr.fragmentShader}),this.uniformsWeights=yi.clone(Pr.uniforms),this.uniformsWeights.resolution.value.set(1/e,1/t),this.uniformsWeights.tDiffuse.value=this.edgesRT.texture,this.uniformsWeights.tArea.value=this.areaTexture,this.uniformsWeights.tSearch.value=this.searchTexture,this.materialWeights=new gt({defines:Object.assign({},Pr.defines),uniforms:this.uniformsWeights,vertexShader:Pr.vertexShader,fragmentShader:Pr.fragmentShader}),this.uniformsBlend=yi.clone(Xa.uniforms),this.uniformsBlend.resolution.value.set(1/e,1/t),this.uniformsBlend.tDiffuse.value=this.weightsRT.texture,this.materialBlend=new gt({uniforms:this.uniformsBlend,vertexShader:Xa.vertexShader,fragmentShader:Xa.fragmentShader}),this.fsQuad=new aa(null)}render(e,t,i){this.uniformsEdges.tDiffuse.value=i.texture,this.fsQuad.material=this.materialEdges,e.setRenderTarget(this.edgesRT),this.clear&&e.clear(),this.fsQuad.render(e),this.fsQuad.material=this.materialWeights,e.setRenderTarget(this.weightsRT),this.clear&&e.clear(),this.fsQuad.render(e),this.uniformsBlend.tColor.value=i.texture,this.fsQuad.material=this.materialBlend,this.renderToScreen?(e.setRenderTarget(null),this.fsQuad.render(e)):(e.setRenderTarget(t),this.clear&&e.clear(),this.fsQuad.render(e))}setSize(e,t){this.edgesRT.setSize(e,t),this.weightsRT.setSize(e,t),this.materialEdges.uniforms.resolution.value.set(1/e,1/t),this.materialWeights.uniforms.resolution.value.set(1/e,1/t),this.materialBlend.uniforms.resolution.value.set(1/e,1/t)}getAreaTexture(){return"data:image/png;base64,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"}getSearchTexture(){return"data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAEIAAAAhCAAAAABIXyLAAAAAOElEQVRIx2NgGAWjYBSMglEwEICREYRgFBZBqDCSLA2MGPUIVQETE9iNUAqLR5gIeoQKRgwXjwAAGn4AtaFeYLEAAAAASUVORK5CYII="}dispose(){this.edgesRT.dispose(),this.weightsRT.dispose(),this.areaTexture.dispose(),this.searchTexture.dispose(),this.materialEdges.dispose(),this.materialWeights.dispose(),this.materialBlend.dispose(),this.fsQuad.dispose()}}function Mx(r,e=!1){const t=r[0].index!==null,i=new Set(Object.keys(r[0].attributes)),n=new Set(Object.keys(r[0].morphAttributes)),s={},a={},o=r[0].morphTargetsRelative,l=new vt;let c=0;for(let h=0;h<r.length;++h){const d=r[h];let u=0;if(t!==(d.index!==null))return console.error("THREE.BufferGeometryUtils: .mergeGeometries() failed with geometry at index "+h+". All geometries must have compatible attributes; make sure index attribute exists among all geometries, or in none of them."),null;for(const f in d.attributes){if(!i.has(f))return console.error("THREE.BufferGeometryUtils: .mergeGeometries() failed with geometry at index "+h+'. All geometries must have compatible attributes; make sure "'+f+'" attribute exists among all geometries, or in none of them.'),null;s[f]===void 0&&(s[f]=[]),s[f].push(d.attributes[f]),u++}if(u!==i.size)return console.error("THREE.BufferGeometryUtils: .mergeGeometries() failed with geometry at index "+h+". Make sure all geometries have the same number of attributes."),null;if(o!==d.morphTargetsRelative)return console.error("THREE.BufferGeometryUtils: .mergeGeometries() failed with geometry at index "+h+". .morphTargetsRelative must be consistent throughout all geometries."),null;for(const f in d.morphAttributes){if(!n.has(f))return console.error("THREE.BufferGeometryUtils: .mergeGeometries() failed with geometry at index "+h+".  .morphAttributes must be consistent throughout all geometries."),null;a[f]===void 0&&(a[f]=[]),a[f].push(d.morphAttributes[f])}if(e){let f;if(t)f=d.index.count;else if(d.attributes.position!==void 0)f=d.attributes.position.count;else return console.error("THREE.BufferGeometryUtils: .mergeGeometries() failed with geometry at index "+h+". The geometry must have either an index or a position attribute"),null;l.addGroup(c,f,h),c+=f}}if(t){let h=0;const d=[];for(let u=0;u<r.length;++u){const f=r[u].index;for(let g=0;g<f.count;++g)d.push(f.getX(g)+h);h+=r[u].attributes.position.count}l.setIndex(d)}for(const h in s){const d=nh(s[h]);if(!d)return console.error("THREE.BufferGeometryUtils: .mergeGeometries() failed while trying to merge the "+h+" attribute."),null;l.setAttribute(h,d)}for(const h in a){const d=a[h][0].length;if(d===0)break;l.morphAttributes=l.morphAttributes||{},l.morphAttributes[h]=[];for(let u=0;u<d;++u){const f=[];for(let v=0;v<a[h].length;++v)f.push(a[h][v][u]);const g=nh(f);if(!g)return console.error("THREE.BufferGeometryUtils: .mergeGeometries() failed while trying to merge the "+h+" morphAttribute."),null;l.morphAttributes[h].push(g)}}return l}function nh(r){let e,t,i,n=-1,s=0;for(let c=0;c<r.length;++c){const h=r[c];if(e===void 0&&(e=h.array.constructor),e!==h.array.constructor)return console.error("THREE.BufferGeometryUtils: .mergeAttributes() failed. BufferAttribute.array must be of consistent array types across matching attributes."),null;if(t===void 0&&(t=h.itemSize),t!==h.itemSize)return console.error("THREE.BufferGeometryUtils: .mergeAttributes() failed. BufferAttribute.itemSize must be consistent across matching attributes."),null;if(i===void 0&&(i=h.normalized),i!==h.normalized)return console.error("THREE.BufferGeometryUtils: .mergeAttributes() failed. BufferAttribute.normalized must be consistent across matching attributes."),null;if(n===-1&&(n=h.gpuType),n!==h.gpuType)return console.error("THREE.BufferGeometryUtils: .mergeAttributes() failed. BufferAttribute.gpuType must be consistent across matching attributes."),null;s+=h.count*t}const a=new e(s),o=new Mt(a,t,i);let l=0;for(let c=0;c<r.length;++c){const h=r[c];if(h.isInterleavedBufferAttribute){const d=l/t;for(let u=0,f=h.count;u<f;u++)for(let g=0;g<t;g++){const v=h.getComponent(u,g);o.setComponent(u+d,g,v)}}else a.set(h.array,l);l+=h.count*t}return n!==void 0&&(o.gpuType=n),o}function sh(r,e){if(e===cd)return console.warn("THREE.BufferGeometryUtils.toTrianglesDrawMode(): Geometry already defined as triangles."),r;if(e===Do||e===Bh){let t=r.getIndex();if(t===null){const a=[],o=r.getAttribute("position");if(o!==void 0){for(let l=0;l<o.count;l++)a.push(l);r.setIndex(a),t=r.getIndex()}else return console.error("THREE.BufferGeometryUtils.toTrianglesDrawMode(): Undefined position attribute. Processing not possible."),r}const i=t.count-2,n=[];if(e===Do)for(let a=1;a<=i;a++)n.push(t.getX(0)),n.push(t.getX(a)),n.push(t.getX(a+1));else for(let a=0;a<i;a++)a%2===0?(n.push(t.getX(a)),n.push(t.getX(a+1)),n.push(t.getX(a+2))):(n.push(t.getX(a+2)),n.push(t.getX(a+1)),n.push(t.getX(a)));n.length/3!==i&&console.error("THREE.BufferGeometryUtils.toTrianglesDrawMode(): Unable to generate correct amount of triangles.");const s=r.clone();return s.setIndex(n),s.clearGroups(),s}else return console.error("THREE.BufferGeometryUtils.toTrianglesDrawMode(): Unknown draw mode:",e),r}class wx extends ps{constructor(e){super(e),this.dracoLoader=null,this.ktx2Loader=null,this.meshoptDecoder=null,this.pluginCallbacks=[],this.register(function(t){return new Ex(t)}),this.register(function(t){return new Cx(t)}),this.register(function(t){return new Bx(t)}),this.register(function(t){return new Ox(t)}),this.register(function(t){return new kx(t)}),this.register(function(t){return new Ix(t)}),this.register(function(t){return new Lx(t)}),this.register(function(t){return new Px(t)}),this.register(function(t){return new Dx(t)}),this.register(function(t){return new Ax(t)}),this.register(function(t){return new Nx(t)}),this.register(function(t){return new Rx(t)}),this.register(function(t){return new Fx(t)}),this.register(function(t){return new Ux(t)}),this.register(function(t){return new bx(t)}),this.register(function(t){return new zx(t)}),this.register(function(t){return new Gx(t)})}load(e,t,i,n){const s=this;let a;if(this.resourcePath!=="")a=this.resourcePath;else if(this.path!==""){const c=Os.extractUrlBase(e);a=Os.resolveURL(c,this.path)}else a=Os.extractUrlBase(e);this.manager.itemStart(e);const o=function(c){n?n(c):console.error(c),s.manager.itemError(e),s.manager.itemEnd(e)},l=new yu(this.manager);l.setPath(this.path),l.setResponseType("arraybuffer"),l.setRequestHeader(this.requestHeader),l.setWithCredentials(this.withCredentials),l.load(e,function(c){try{s.parse(c,a,function(h){t(h),s.manager.itemEnd(e)},o)}catch(h){o(h)}},i,o)}setDRACOLoader(e){return this.dracoLoader=e,this}setKTX2Loader(e){return this.ktx2Loader=e,this}setMeshoptDecoder(e){return this.meshoptDecoder=e,this}register(e){return this.pluginCallbacks.indexOf(e)===-1&&this.pluginCallbacks.push(e),this}unregister(e){return this.pluginCallbacks.indexOf(e)!==-1&&this.pluginCallbacks.splice(this.pluginCallbacks.indexOf(e),1),this}parse(e,t,i,n){let s;const a={},o={},l=new TextDecoder;if(typeof e=="string")s=JSON.parse(e);else if(e instanceof ArrayBuffer)if(l.decode(new Uint8Array(e,0,4))===Au){try{a[qe.KHR_BINARY_GLTF]=new Hx(e)}catch(d){n&&n(d);return}s=JSON.parse(a[qe.KHR_BINARY_GLTF].content)}else s=JSON.parse(l.decode(e));else s=e;if(s.asset===void 0||s.asset.version[0]<2){n&&n(new Error("THREE.GLTFLoader: Unsupported asset. glTF versions >=2.0 are supported."));return}const c=new t_(s,{path:t||this.resourcePath||"",crossOrigin:this.crossOrigin,requestHeader:this.requestHeader,manager:this.manager,ktx2Loader:this.ktx2Loader,meshoptDecoder:this.meshoptDecoder});c.fileLoader.setRequestHeader(this.requestHeader);for(let h=0;h<this.pluginCallbacks.length;h++){const d=this.pluginCallbacks[h](c);d.name||console.error("THREE.GLTFLoader: Invalid plugin found: missing name"),o[d.name]=d,a[d.name]=!0}if(s.extensionsUsed)for(let h=0;h<s.extensionsUsed.length;++h){const d=s.extensionsUsed[h],u=s.extensionsRequired||[];switch(d){case qe.KHR_MATERIALS_UNLIT:a[d]=new Tx;break;case qe.KHR_DRACO_MESH_COMPRESSION:a[d]=new Wx(s,this.dracoLoader);break;case qe.KHR_TEXTURE_TRANSFORM:a[d]=new Vx;break;case qe.KHR_MESH_QUANTIZATION:a[d]=new Xx;break;default:u.indexOf(d)>=0&&o[d]===void 0&&console.warn('THREE.GLTFLoader: Unknown extension "'+d+'".')}}c.setExtensions(a),c.setPlugins(o),c.parse(i,n)}parseAsync(e,t){const i=this;return new Promise(function(n,s){i.parse(e,t,n,s)})}}function Sx(){let r={};return{get:function(e){return r[e]},add:function(e,t){r[e]=t},remove:function(e){delete r[e]},removeAll:function(){r={}}}}const qe={KHR_BINARY_GLTF:"KHR_binary_glTF",KHR_DRACO_MESH_COMPRESSION:"KHR_draco_mesh_compression",KHR_LIGHTS_PUNCTUAL:"KHR_lights_punctual",KHR_MATERIALS_CLEARCOAT:"KHR_materials_clearcoat",KHR_MATERIALS_DISPERSION:"KHR_materials_dispersion",KHR_MATERIALS_IOR:"KHR_materials_ior",KHR_MATERIALS_SHEEN:"KHR_materials_sheen",KHR_MATERIALS_SPECULAR:"KHR_materials_specular",KHR_MATERIALS_TRANSMISSION:"KHR_materials_transmission",KHR_MATERIALS_IRIDESCENCE:"KHR_materials_iridescence",KHR_MATERIALS_ANISOTROPY:"KHR_materials_anisotropy",KHR_MATERIALS_UNLIT:"KHR_materials_unlit",KHR_MATERIALS_VOLUME:"KHR_materials_volume",KHR_TEXTURE_BASISU:"KHR_texture_basisu",KHR_TEXTURE_TRANSFORM:"KHR_texture_transform",KHR_MESH_QUANTIZATION:"KHR_mesh_quantization",KHR_MATERIALS_EMISSIVE_STRENGTH:"KHR_materials_emissive_strength",EXT_MATERIALS_BUMP:"EXT_materials_bump",EXT_TEXTURE_WEBP:"EXT_texture_webp",EXT_TEXTURE_AVIF:"EXT_texture_avif",EXT_MESHOPT_COMPRESSION:"EXT_meshopt_compression",EXT_MESH_GPU_INSTANCING:"EXT_mesh_gpu_instancing"};class bx{constructor(e){this.parser=e,this.name=qe.KHR_LIGHTS_PUNCTUAL,this.cache={refs:{},uses:{}}}_markDefs(){const e=this.parser,t=this.parser.json.nodes||[];for(let i=0,n=t.length;i<n;i++){const s=t[i];s.extensions&&s.extensions[this.name]&&s.extensions[this.name].light!==void 0&&e._addNodeRef(this.cache,s.extensions[this.name].light)}}_loadLight(e){const t=this.parser,i="light:"+e;let n=t.cache.get(i);if(n)return n;const s=t.json,l=((s.extensions&&s.extensions[this.name]||{}).lights||[])[e];let c;const h=new ge(16777215);l.color!==void 0&&h.setRGB(l.color[0],l.color[1],l.color[2],Gt);const d=l.range!==void 0?l.range:0;switch(l.type){case"directional":c=new wu(h),c.target.position.set(0,0,-1),c.add(c.target);break;case"point":c=new Vo(h),c.distance=d;break;case"spot":c=new Zv(h),c.distance=d,l.spot=l.spot||{},l.spot.innerConeAngle=l.spot.innerConeAngle!==void 0?l.spot.innerConeAngle:0,l.spot.outerConeAngle=l.spot.outerConeAngle!==void 0?l.spot.outerConeAngle:Math.PI/4,c.angle=l.spot.outerConeAngle,c.penumbra=1-l.spot.innerConeAngle/l.spot.outerConeAngle,c.target.position.set(0,0,-1),c.add(c.target);break;default:throw new Error("THREE.GLTFLoader: Unexpected light type: "+l.type)}return c.position.set(0,0,0),c.decay=2,Ni(c,l),l.intensity!==void 0&&(c.intensity=l.intensity),c.name=t.createUniqueName(l.name||"light_"+e),n=Promise.resolve(c),t.cache.add(i,n),n}getDependency(e,t){if(e==="light")return this._loadLight(t)}createNodeAttachment(e){const t=this,i=this.parser,s=i.json.nodes[e],o=(s.extensions&&s.extensions[this.name]||{}).light;return o===void 0?null:this._loadLight(o).then(function(l){return i._getNodeRef(t.cache,o,l)})}}class Tx{constructor(){this.name=qe.KHR_MATERIALS_UNLIT}getMaterialType(){return Ut}extendParams(e,t,i){const n=[];e.color=new ge(1,1,1),e.opacity=1;const s=t.pbrMetallicRoughness;if(s){if(Array.isArray(s.baseColorFactor)){const a=s.baseColorFactor;e.color.setRGB(a[0],a[1],a[2],Gt),e.opacity=a[3]}s.baseColorTexture!==void 0&&n.push(i.assignTexture(e,"map",s.baseColorTexture,yt))}return Promise.all(n)}}class Ax{constructor(e){this.parser=e,this.name=qe.KHR_MATERIALS_EMISSIVE_STRENGTH}extendMaterialParams(e,t){const n=this.parser.json.materials[e];if(!n.extensions||!n.extensions[this.name])return Promise.resolve();const s=n.extensions[this.name].emissiveStrength;return s!==void 0&&(t.emissiveIntensity=s),Promise.resolve()}}class Ex{constructor(e){this.parser=e,this.name=qe.KHR_MATERIALS_CLEARCOAT}getMaterialType(e){const i=this.parser.json.materials[e];return!i.extensions||!i.extensions[this.name]?null:Si}extendMaterialParams(e,t){const i=this.parser,n=i.json.materials[e];if(!n.extensions||!n.extensions[this.name])return Promise.resolve();const s=[],a=n.extensions[this.name];if(a.clearcoatFactor!==void 0&&(t.clearcoat=a.clearcoatFactor),a.clearcoatTexture!==void 0&&s.push(i.assignTexture(t,"clearcoatMap",a.clearcoatTexture)),a.clearcoatRoughnessFactor!==void 0&&(t.clearcoatRoughness=a.clearcoatRoughnessFactor),a.clearcoatRoughnessTexture!==void 0&&s.push(i.assignTexture(t,"clearcoatRoughnessMap",a.clearcoatRoughnessTexture)),a.clearcoatNormalTexture!==void 0&&(s.push(i.assignTexture(t,"clearcoatNormalMap",a.clearcoatNormalTexture)),a.clearcoatNormalTexture.scale!==void 0)){const o=a.clearcoatNormalTexture.scale;t.clearcoatNormalScale=new Q(o,o)}return Promise.all(s)}}class Cx{constructor(e){this.parser=e,this.name=qe.KHR_MATERIALS_DISPERSION}getMaterialType(e){const i=this.parser.json.materials[e];return!i.extensions||!i.extensions[this.name]?null:Si}extendMaterialParams(e,t){const n=this.parser.json.materials[e];if(!n.extensions||!n.extensions[this.name])return Promise.resolve();const s=n.extensions[this.name];return t.dispersion=s.dispersion!==void 0?s.dispersion:0,Promise.resolve()}}class Rx{constructor(e){this.parser=e,this.name=qe.KHR_MATERIALS_IRIDESCENCE}getMaterialType(e){const i=this.parser.json.materials[e];return!i.extensions||!i.extensions[this.name]?null:Si}extendMaterialParams(e,t){const i=this.parser,n=i.json.materials[e];if(!n.extensions||!n.extensions[this.name])return Promise.resolve();const s=[],a=n.extensions[this.name];return a.iridescenceFactor!==void 0&&(t.iridescence=a.iridescenceFactor),a.iridescenceTexture!==void 0&&s.push(i.assignTexture(t,"iridescenceMap",a.iridescenceTexture)),a.iridescenceIor!==void 0&&(t.iridescenceIOR=a.iridescenceIor),t.iridescenceThicknessRange===void 0&&(t.iridescenceThicknessRange=[100,400]),a.iridescenceThicknessMinimum!==void 0&&(t.iridescenceThicknessRange[0]=a.iridescenceThicknessMinimum),a.iridescenceThicknessMaximum!==void 0&&(t.iridescenceThicknessRange[1]=a.iridescenceThicknessMaximum),a.iridescenceThicknessTexture!==void 0&&s.push(i.assignTexture(t,"iridescenceThicknessMap",a.iridescenceThicknessTexture)),Promise.all(s)}}class Ix{constructor(e){this.parser=e,this.name=qe.KHR_MATERIALS_SHEEN}getMaterialType(e){const i=this.parser.json.materials[e];return!i.extensions||!i.extensions[this.name]?null:Si}extendMaterialParams(e,t){const i=this.parser,n=i.json.materials[e];if(!n.extensions||!n.extensions[this.name])return Promise.resolve();const s=[];t.sheenColor=new ge(0,0,0),t.sheenRoughness=0,t.sheen=1;const a=n.extensions[this.name];if(a.sheenColorFactor!==void 0){const o=a.sheenColorFactor;t.sheenColor.setRGB(o[0],o[1],o[2],Gt)}return a.sheenRoughnessFactor!==void 0&&(t.sheenRoughness=a.sheenRoughnessFactor),a.sheenColorTexture!==void 0&&s.push(i.assignTexture(t,"sheenColorMap",a.sheenColorTexture,yt)),a.sheenRoughnessTexture!==void 0&&s.push(i.assignTexture(t,"sheenRoughnessMap",a.sheenRoughnessTexture)),Promise.all(s)}}class Lx{constructor(e){this.parser=e,this.name=qe.KHR_MATERIALS_TRANSMISSION}getMaterialType(e){const i=this.parser.json.materials[e];return!i.extensions||!i.extensions[this.name]?null:Si}extendMaterialParams(e,t){const i=this.parser,n=i.json.materials[e];if(!n.extensions||!n.extensions[this.name])return Promise.resolve();const s=[],a=n.extensions[this.name];return a.transmissionFactor!==void 0&&(t.transmission=a.transmissionFactor),a.transmissionTexture!==void 0&&s.push(i.assignTexture(t,"transmissionMap",a.transmissionTexture)),Promise.all(s)}}class Px{constructor(e){this.parser=e,this.name=qe.KHR_MATERIALS_VOLUME}getMaterialType(e){const i=this.parser.json.materials[e];return!i.extensions||!i.extensions[this.name]?null:Si}extendMaterialParams(e,t){const i=this.parser,n=i.json.materials[e];if(!n.extensions||!n.extensions[this.name])return Promise.resolve();const s=[],a=n.extensions[this.name];t.thickness=a.thicknessFactor!==void 0?a.thicknessFactor:0,a.thicknessTexture!==void 0&&s.push(i.assignTexture(t,"thicknessMap",a.thicknessTexture)),t.attenuationDistance=a.attenuationDistance||1/0;const o=a.attenuationColor||[1,1,1];return t.attenuationColor=new ge().setRGB(o[0],o[1],o[2],Gt),Promise.all(s)}}class Dx{constructor(e){this.parser=e,this.name=qe.KHR_MATERIALS_IOR}getMaterialType(e){const i=this.parser.json.materials[e];return!i.extensions||!i.extensions[this.name]?null:Si}extendMaterialParams(e,t){const n=this.parser.json.materials[e];if(!n.extensions||!n.extensions[this.name])return Promise.resolve();const s=n.extensions[this.name];return t.ior=s.ior!==void 0?s.ior:1.5,Promise.resolve()}}class Nx{constructor(e){this.parser=e,this.name=qe.KHR_MATERIALS_SPECULAR}getMaterialType(e){const i=this.parser.json.materials[e];return!i.extensions||!i.extensions[this.name]?null:Si}extendMaterialParams(e,t){const i=this.parser,n=i.json.materials[e];if(!n.extensions||!n.extensions[this.name])return Promise.resolve();const s=[],a=n.extensions[this.name];t.specularIntensity=a.specularFactor!==void 0?a.specularFactor:1,a.specularTexture!==void 0&&s.push(i.assignTexture(t,"specularIntensityMap",a.specularTexture));const o=a.specularColorFactor||[1,1,1];return t.specularColor=new ge().setRGB(o[0],o[1],o[2],Gt),a.specularColorTexture!==void 0&&s.push(i.assignTexture(t,"specularColorMap",a.specularColorTexture,yt)),Promise.all(s)}}class Ux{constructor(e){this.parser=e,this.name=qe.EXT_MATERIALS_BUMP}getMaterialType(e){const i=this.parser.json.materials[e];return!i.extensions||!i.extensions[this.name]?null:Si}extendMaterialParams(e,t){const i=this.parser,n=i.json.materials[e];if(!n.extensions||!n.extensions[this.name])return Promise.resolve();const s=[],a=n.extensions[this.name];return t.bumpScale=a.bumpFactor!==void 0?a.bumpFactor:1,a.bumpTexture!==void 0&&s.push(i.assignTexture(t,"bumpMap",a.bumpTexture)),Promise.all(s)}}class Fx{constructor(e){this.parser=e,this.name=qe.KHR_MATERIALS_ANISOTROPY}getMaterialType(e){const i=this.parser.json.materials[e];return!i.extensions||!i.extensions[this.name]?null:Si}extendMaterialParams(e,t){const i=this.parser,n=i.json.materials[e];if(!n.extensions||!n.extensions[this.name])return Promise.resolve();const s=[],a=n.extensions[this.name];return a.anisotropyStrength!==void 0&&(t.anisotropy=a.anisotropyStrength),a.anisotropyRotation!==void 0&&(t.anisotropyRotation=a.anisotropyRotation),a.anisotropyTexture!==void 0&&s.push(i.assignTexture(t,"anisotropyMap",a.anisotropyTexture)),Promise.all(s)}}class Bx{constructor(e){this.parser=e,this.name=qe.KHR_TEXTURE_BASISU}loadTexture(e){const t=this.parser,i=t.json,n=i.textures[e];if(!n.extensions||!n.extensions[this.name])return null;const s=n.extensions[this.name],a=t.options.ktx2Loader;if(!a){if(i.extensionsRequired&&i.extensionsRequired.indexOf(this.name)>=0)throw new Error("THREE.GLTFLoader: setKTX2Loader must be called before loading KTX2 textures");return null}return t.loadTextureImage(e,s.source,a)}}class Ox{constructor(e){this.parser=e,this.name=qe.EXT_TEXTURE_WEBP,this.isSupported=null}loadTexture(e){const t=this.name,i=this.parser,n=i.json,s=n.textures[e];if(!s.extensions||!s.extensions[t])return null;const a=s.extensions[t],o=n.images[a.source];let l=i.textureLoader;if(o.uri){const c=i.options.manager.getHandler(o.uri);c!==null&&(l=c)}return this.detectSupport().then(function(c){if(c)return i.loadTextureImage(e,a.source,l);if(n.extensionsRequired&&n.extensionsRequired.indexOf(t)>=0)throw new Error("THREE.GLTFLoader: WebP required by asset but unsupported.");return i.loadTexture(e)})}detectSupport(){return this.isSupported||(this.isSupported=new Promise(function(e){const t=new Image;t.src="data:image/webp;base64,UklGRiIAAABXRUJQVlA4IBYAAAAwAQCdASoBAAEADsD+JaQAA3AAAAAA",t.onload=t.onerror=function(){e(t.height===1)}})),this.isSupported}}class kx{constructor(e){this.parser=e,this.name=qe.EXT_TEXTURE_AVIF,this.isSupported=null}loadTexture(e){const t=this.name,i=this.parser,n=i.json,s=n.textures[e];if(!s.extensions||!s.extensions[t])return null;const a=s.extensions[t],o=n.images[a.source];let l=i.textureLoader;if(o.uri){const c=i.options.manager.getHandler(o.uri);c!==null&&(l=c)}return this.detectSupport().then(function(c){if(c)return i.loadTextureImage(e,a.source,l);if(n.extensionsRequired&&n.extensionsRequired.indexOf(t)>=0)throw new Error("THREE.GLTFLoader: AVIF required by asset but unsupported.");return i.loadTexture(e)})}detectSupport(){return this.isSupported||(this.isSupported=new Promise(function(e){const t=new Image;t.src="data:image/avif;base64,AAAAIGZ0eXBhdmlmAAAAAGF2aWZtaWYxbWlhZk1BMUIAAADybWV0YQAAAAAAAAAoaGRscgAAAAAAAAAAcGljdAAAAAAAAAAAAAAAAGxpYmF2aWYAAAAADnBpdG0AAAAAAAEAAAAeaWxvYwAAAABEAAABAAEAAAABAAABGgAAABcAAAAoaWluZgAAAAAAAQAAABppbmZlAgAAAAABAABhdjAxQ29sb3IAAAAAamlwcnAAAABLaXBjbwAAABRpc3BlAAAAAAAAAAEAAAABAAAAEHBpeGkAAAAAAwgICAAAAAxhdjFDgQAMAAAAABNjb2xybmNseAACAAIABoAAAAAXaXBtYQAAAAAAAAABAAEEAQKDBAAAAB9tZGF0EgAKCBgABogQEDQgMgkQAAAAB8dSLfI=",t.onload=t.onerror=function(){e(t.height===1)}})),this.isSupported}}class zx{constructor(e){this.name=qe.EXT_MESHOPT_COMPRESSION,this.parser=e}loadBufferView(e){const t=this.parser.json,i=t.bufferViews[e];if(i.extensions&&i.extensions[this.name]){const n=i.extensions[this.name],s=this.parser.getDependency("buffer",n.buffer),a=this.parser.options.meshoptDecoder;if(!a||!a.supported){if(t.extensionsRequired&&t.extensionsRequired.indexOf(this.name)>=0)throw new Error("THREE.GLTFLoader: setMeshoptDecoder must be called before loading compressed files");return null}return s.then(function(o){const l=n.byteOffset||0,c=n.byteLength||0,h=n.count,d=n.byteStride,u=new Uint8Array(o,l,c);return a.decodeGltfBufferAsync?a.decodeGltfBufferAsync(h,d,u,n.mode,n.filter).then(function(f){return f.buffer}):a.ready.then(function(){const f=new ArrayBuffer(h*d);return a.decodeGltfBuffer(new Uint8Array(f),h,d,u,n.mode,n.filter),f})})}else return null}}class Gx{constructor(e){this.name=qe.EXT_MESH_GPU_INSTANCING,this.parser=e}createNodeMesh(e){const t=this.parser.json,i=t.nodes[e];if(!i.extensions||!i.extensions[this.name]||i.mesh===void 0)return null;const n=t.meshes[i.mesh];for(const c of n.primitives)if(c.mode!==ti.TRIANGLES&&c.mode!==ti.TRIANGLE_STRIP&&c.mode!==ti.TRIANGLE_FAN&&c.mode!==void 0)return null;const a=i.extensions[this.name].attributes,o=[],l={};for(const c in a)o.push(this.parser.getDependency("accessor",a[c]).then(h=>(l[c]=h,l[c])));return o.length<1?null:(o.push(this.parser.createNodeMesh(e)),Promise.all(o).then(c=>{const h=c.pop(),d=h.isGroup?h.children:[h],u=c[0].count,f=[];for(const g of d){const v=new Oe,m=new y,p=new Qt,w=new y(1,1,1),M=new lu(g.geometry,g.material,u);for(let x=0;x<u;x++)l.TRANSLATION&&m.fromBufferAttribute(l.TRANSLATION,x),l.ROTATION&&p.fromBufferAttribute(l.ROTATION,x),l.SCALE&&w.fromBufferAttribute(l.SCALE,x),M.setMatrixAt(x,v.compose(m,p,w));for(const x in l)if(x==="_COLOR_0"){const R=l[x];M.instanceColor=new Bo(R.array,R.itemSize,R.normalized)}else x!=="TRANSLATION"&&x!=="ROTATION"&&x!=="SCALE"&&g.geometry.setAttribute(x,l[x]);ft.prototype.copy.call(M,g),this.parser.assignFinalMaterial(M),f.push(M)}return h.isGroup?(h.clear(),h.add(...f),h):f[0]}))}}const Au="glTF",Cs=12,rh={JSON:1313821514,BIN:5130562};class Hx{constructor(e){this.name=qe.KHR_BINARY_GLTF,this.content=null,this.body=null;const t=new DataView(e,0,Cs),i=new TextDecoder;if(this.header={magic:i.decode(new Uint8Array(e.slice(0,4))),version:t.getUint32(4,!0),length:t.getUint32(8,!0)},this.header.magic!==Au)throw new Error("THREE.GLTFLoader: Unsupported glTF-Binary header.");if(this.header.version<2)throw new Error("THREE.GLTFLoader: Legacy binary file detected.");const n=this.header.length-Cs,s=new DataView(e,Cs);let a=0;for(;a<n;){const o=s.getUint32(a,!0);a+=4;const l=s.getUint32(a,!0);if(a+=4,l===rh.JSON){const c=new Uint8Array(e,Cs+a,o);this.content=i.decode(c)}else if(l===rh.BIN){const c=Cs+a;this.body=e.slice(c,c+o)}a+=o}if(this.content===null)throw new Error("THREE.GLTFLoader: JSON content not found.")}}class Wx{constructor(e,t){if(!t)throw new Error("THREE.GLTFLoader: No DRACOLoader instance provided.");this.name=qe.KHR_DRACO_MESH_COMPRESSION,this.json=e,this.dracoLoader=t,this.dracoLoader.preload()}decodePrimitive(e,t){const i=this.json,n=this.dracoLoader,s=e.extensions[this.name].bufferView,a=e.extensions[this.name].attributes,o={},l={},c={};for(const h in a){const d=Yo[h]||h.toLowerCase();o[d]=a[h]}for(const h in e.attributes){const d=Yo[h]||h.toLowerCase();if(a[h]!==void 0){const u=i.accessors[e.attributes[h]],f=Jn[u.componentType];c[d]=f.name,l[d]=u.normalized===!0}}return t.getDependency("bufferView",s).then(function(h){return new Promise(function(d,u){n.decodeDracoFile(h,function(f){for(const g in f.attributes){const v=f.attributes[g],m=l[g];m!==void 0&&(v.normalized=m)}d(f)},o,c,Gt,u)})})}}class Vx{constructor(){this.name=qe.KHR_TEXTURE_TRANSFORM}extendTexture(e,t){return(t.texCoord===void 0||t.texCoord===e.channel)&&t.offset===void 0&&t.rotation===void 0&&t.scale===void 0||(e=e.clone(),t.texCoord!==void 0&&(e.channel=t.texCoord),t.offset!==void 0&&e.offset.fromArray(t.offset),t.rotation!==void 0&&(e.rotation=t.rotation),t.scale!==void 0&&e.repeat.fromArray(t.scale),e.needsUpdate=!0),e}}class Xx{constructor(){this.name=qe.KHR_MESH_QUANTIZATION}}class Eu extends Ks{constructor(e,t,i,n){super(e,t,i,n)}copySampleValue_(e){const t=this.resultBuffer,i=this.sampleValues,n=this.valueSize,s=e*n*3+n;for(let a=0;a!==n;a++)t[a]=i[s+a];return t}interpolate_(e,t,i,n){const s=this.resultBuffer,a=this.sampleValues,o=this.valueSize,l=o*2,c=o*3,h=n-t,d=(i-t)/h,u=d*d,f=u*d,g=e*c,v=g-c,m=-2*f+3*u,p=f-u,w=1-m,M=p-u+d;for(let x=0;x!==o;x++){const R=a[v+x+o],E=a[v+x+l]*h,C=a[g+x+o],L=a[g+x]*h;s[x]=w*R+M*E+m*C+p*L}return s}}const Yx=new Qt;class Zx extends Eu{interpolate_(e,t,i,n){const s=super.interpolate_(e,t,i,n);return Yx.fromArray(s).normalize().toArray(s),s}}const ti={POINTS:0,LINES:1,LINE_LOOP:2,LINE_STRIP:3,TRIANGLES:4,TRIANGLE_STRIP:5,TRIANGLE_FAN:6},Jn={5120:Int8Array,5121:Uint8Array,5122:Int16Array,5123:Uint16Array,5125:Uint32Array,5126:Float32Array},ah={9728:Rt,9729:Yt,9984:Ah,9985:Fr,9986:Rs,9987:Ui},oh={33071:Vt,33648:Vr,10497:tn},Ya={SCALAR:1,VEC2:2,VEC3:3,VEC4:4,MAT2:4,MAT3:9,MAT4:16},Yo={POSITION:"position",NORMAL:"normal",TANGENT:"tangent",TEXCOORD_0:"uv",TEXCOORD_1:"uv1",TEXCOORD_2:"uv2",TEXCOORD_3:"uv3",COLOR_0:"color",WEIGHTS_0:"skinWeight",JOINTS_0:"skinIndex"},ji={scale:"scale",translation:"position",rotation:"quaternion",weights:"morphTargetInfluences"},qx={CUBICSPLINE:void 0,LINEAR:Hs,STEP:Gs},Za={OPAQUE:"OPAQUE",MASK:"MASK",BLEND:"BLEND"};function Kx(r){return r.DefaultMaterial===void 0&&(r.DefaultMaterial=new pt({color:16777215,emissive:0,metalness:1,roughness:1,transparent:!1,depthTest:!0,side:ki})),r.DefaultMaterial}function un(r,e,t){for(const i in t.extensions)r[i]===void 0&&(e.userData.gltfExtensions=e.userData.gltfExtensions||{},e.userData.gltfExtensions[i]=t.extensions[i])}function Ni(r,e){e.extras!==void 0&&(typeof e.extras=="object"?Object.assign(r.userData,e.extras):console.warn("THREE.GLTFLoader: Ignoring primitive type .extras, "+e.extras))}function jx(r,e,t){let i=!1,n=!1,s=!1;for(let c=0,h=e.length;c<h;c++){const d=e[c];if(d.POSITION!==void 0&&(i=!0),d.NORMAL!==void 0&&(n=!0),d.COLOR_0!==void 0&&(s=!0),i&&n&&s)break}if(!i&&!n&&!s)return Promise.resolve(r);const a=[],o=[],l=[];for(let c=0,h=e.length;c<h;c++){const d=e[c];if(i){const u=d.POSITION!==void 0?t.getDependency("accessor",d.POSITION):r.attributes.position;a.push(u)}if(n){const u=d.NORMAL!==void 0?t.getDependency("accessor",d.NORMAL):r.attributes.normal;o.push(u)}if(s){const u=d.COLOR_0!==void 0?t.getDependency("accessor",d.COLOR_0):r.attributes.color;l.push(u)}}return Promise.all([Promise.all(a),Promise.all(o),Promise.all(l)]).then(function(c){const h=c[0],d=c[1],u=c[2];return i&&(r.morphAttributes.position=h),n&&(r.morphAttributes.normal=d),s&&(r.morphAttributes.color=u),r.morphTargetsRelative=!0,r})}function Jx(r,e){if(r.updateMorphTargets(),e.weights!==void 0)for(let t=0,i=e.weights.length;t<i;t++)r.morphTargetInfluences[t]=e.weights[t];if(e.extras&&Array.isArray(e.extras.targetNames)){const t=e.extras.targetNames;if(r.morphTargetInfluences.length===t.length){r.morphTargetDictionary={};for(let i=0,n=t.length;i<n;i++)r.morphTargetDictionary[t[i]]=i}else console.warn("THREE.GLTFLoader: Invalid extras.targetNames length. Ignoring names.")}}function Qx(r){let e;const t=r.extensions&&r.extensions[qe.KHR_DRACO_MESH_COMPRESSION];if(t?e="draco:"+t.bufferView+":"+t.indices+":"+qa(t.attributes):e=r.indices+":"+qa(r.attributes)+":"+r.mode,r.targets!==void 0)for(let i=0,n=r.targets.length;i<n;i++)e+=":"+qa(r.targets[i]);return e}function qa(r){let e="";const t=Object.keys(r).sort();for(let i=0,n=t.length;i<n;i++)e+=t[i]+":"+r[t[i]]+";";return e}function Zo(r){switch(r){case Int8Array:return 1/127;case Uint8Array:return 1/255;case Int16Array:return 1/32767;case Uint16Array:return 1/65535;default:throw new Error("THREE.GLTFLoader: Unsupported normalized accessor component type.")}}function $x(r){return r.search(/\.jpe?g($|\?)/i)>0||r.search(/^data\:image\/jpeg/)===0?"image/jpeg":r.search(/\.webp($|\?)/i)>0||r.search(/^data\:image\/webp/)===0?"image/webp":r.search(/\.ktx2($|\?)/i)>0||r.search(/^data\:image\/ktx2/)===0?"image/ktx2":"image/png"}const e_=new Oe;class t_{constructor(e={},t={}){this.json=e,this.extensions={},this.plugins={},this.options=t,this.cache=new Sx,this.associations=new Map,this.primitiveCache={},this.nodeCache={},this.meshCache={refs:{},uses:{}},this.cameraCache={refs:{},uses:{}},this.lightCache={refs:{},uses:{}},this.sourceCache={},this.textureCache={},this.nodeNamesUsed={};let i=!1,n=-1,s=!1,a=-1;if(typeof navigator<"u"){const o=navigator.userAgent;i=/^((?!chrome|android).)*safari/i.test(o)===!0;const l=o.match(/Version\/(\d+)/);n=i&&l?parseInt(l[1],10):-1,s=o.indexOf("Firefox")>-1,a=s?o.match(/Firefox\/([0-9]+)\./)[1]:-1}typeof createImageBitmap>"u"||i&&n<17||s&&a<98?this.textureLoader=new Mu(this.options.manager):this.textureLoader=new jv(this.options.manager),this.textureLoader.setCrossOrigin(this.options.crossOrigin),this.textureLoader.setRequestHeader(this.options.requestHeader),this.fileLoader=new yu(this.options.manager),this.fileLoader.setResponseType("arraybuffer"),this.options.crossOrigin==="use-credentials"&&this.fileLoader.setWithCredentials(!0)}setExtensions(e){this.extensions=e}setPlugins(e){this.plugins=e}parse(e,t){const i=this,n=this.json,s=this.extensions;this.cache.removeAll(),this.nodeCache={},this._invokeAll(function(a){return a._markDefs&&a._markDefs()}),Promise.all(this._invokeAll(function(a){return a.beforeRoot&&a.beforeRoot()})).then(function(){return Promise.all([i.getDependencies("scene"),i.getDependencies("animation"),i.getDependencies("camera")])}).then(function(a){const o={scene:a[0][n.scene||0],scenes:a[0],animations:a[1],cameras:a[2],asset:n.asset,parser:i,userData:{}};return un(s,o,n),Ni(o,n),Promise.all(i._invokeAll(function(l){return l.afterRoot&&l.afterRoot(o)})).then(function(){for(const l of o.scenes)l.updateMatrixWorld();e(o)})}).catch(t)}_markDefs(){const e=this.json.nodes||[],t=this.json.skins||[],i=this.json.meshes||[];for(let n=0,s=t.length;n<s;n++){const a=t[n].joints;for(let o=0,l=a.length;o<l;o++)e[a[o]].isBone=!0}for(let n=0,s=e.length;n<s;n++){const a=e[n];a.mesh!==void 0&&(this._addNodeRef(this.meshCache,a.mesh),a.skin!==void 0&&(i[a.mesh].isSkinnedMesh=!0)),a.camera!==void 0&&this._addNodeRef(this.cameraCache,a.camera)}}_addNodeRef(e,t){t!==void 0&&(e.refs[t]===void 0&&(e.refs[t]=e.uses[t]=0),e.refs[t]++)}_getNodeRef(e,t,i){if(e.refs[t]<=1)return i;const n=i.clone(),s=(a,o)=>{const l=this.associations.get(a);l!=null&&this.associations.set(o,l);for(const[c,h]of a.children.entries())s(h,o.children[c])};return s(i,n),n.name+="_instance_"+e.uses[t]++,n}_invokeOne(e){const t=Object.values(this.plugins);t.push(this);for(let i=0;i<t.length;i++){const n=e(t[i]);if(n)return n}return null}_invokeAll(e){const t=Object.values(this.plugins);t.unshift(this);const i=[];for(let n=0;n<t.length;n++){const s=e(t[n]);s&&i.push(s)}return i}getDependency(e,t){const i=e+":"+t;let n=this.cache.get(i);if(!n){switch(e){case"scene":n=this.loadScene(t);break;case"node":n=this._invokeOne(function(s){return s.loadNode&&s.loadNode(t)});break;case"mesh":n=this._invokeOne(function(s){return s.loadMesh&&s.loadMesh(t)});break;case"accessor":n=this.loadAccessor(t);break;case"bufferView":n=this._invokeOne(function(s){return s.loadBufferView&&s.loadBufferView(t)});break;case"buffer":n=this.loadBuffer(t);break;case"material":n=this._invokeOne(function(s){return s.loadMaterial&&s.loadMaterial(t)});break;case"texture":n=this._invokeOne(function(s){return s.loadTexture&&s.loadTexture(t)});break;case"skin":n=this.loadSkin(t);break;case"animation":n=this._invokeOne(function(s){return s.loadAnimation&&s.loadAnimation(t)});break;case"camera":n=this.loadCamera(t);break;default:if(n=this._invokeOne(function(s){return s!=this&&s.getDependency&&s.getDependency(e,t)}),!n)throw new Error("Unknown type: "+e);break}this.cache.add(i,n)}return n}getDependencies(e){let t=this.cache.get(e);if(!t){const i=this,n=this.json[e+(e==="mesh"?"es":"s")]||[];t=Promise.all(n.map(function(s,a){return i.getDependency(e,a)})),this.cache.add(e,t)}return t}loadBuffer(e){const t=this.json.buffers[e],i=this.fileLoader;if(t.type&&t.type!=="arraybuffer")throw new Error("THREE.GLTFLoader: "+t.type+" buffer type is not supported.");if(t.uri===void 0&&e===0)return Promise.resolve(this.extensions[qe.KHR_BINARY_GLTF].body);const n=this.options;return new Promise(function(s,a){i.load(Os.resolveURL(t.uri,n.path),s,void 0,function(){a(new Error('THREE.GLTFLoader: Failed to load buffer "'+t.uri+'".'))})})}loadBufferView(e){const t=this.json.bufferViews[e];return this.getDependency("buffer",t.buffer).then(function(i){const n=t.byteLength||0,s=t.byteOffset||0;return i.slice(s,s+n)})}loadAccessor(e){const t=this,i=this.json,n=this.json.accessors[e];if(n.bufferView===void 0&&n.sparse===void 0){const a=Ya[n.type],o=Jn[n.componentType],l=n.normalized===!0,c=new o(n.count*a);return Promise.resolve(new Mt(c,a,l))}const s=[];return n.bufferView!==void 0?s.push(this.getDependency("bufferView",n.bufferView)):s.push(null),n.sparse!==void 0&&(s.push(this.getDependency("bufferView",n.sparse.indices.bufferView)),s.push(this.getDependency("bufferView",n.sparse.values.bufferView))),Promise.all(s).then(function(a){const o=a[0],l=Ya[n.type],c=Jn[n.componentType],h=c.BYTES_PER_ELEMENT,d=h*l,u=n.byteOffset||0,f=n.bufferView!==void 0?i.bufferViews[n.bufferView].byteStride:void 0,g=n.normalized===!0;let v,m;if(f&&f!==d){const p=Math.floor(u/f),w="InterleavedBuffer:"+n.bufferView+":"+n.componentType+":"+p+":"+n.count;let M=t.cache.get(w);M||(v=new c(o,p*f,n.count*f/h),M=new nu(v,f/h),t.cache.add(w,M)),m=new Vs(M,l,u%f/h,g)}else o===null?v=new c(n.count*l):v=new c(o,u,n.count*l),m=new Mt(v,l,g);if(n.sparse!==void 0){const p=Ya.SCALAR,w=Jn[n.sparse.indices.componentType],M=n.sparse.indices.byteOffset||0,x=n.sparse.values.byteOffset||0,R=new w(a[1],M,n.sparse.count*p),E=new c(a[2],x,n.sparse.count*l);o!==null&&(m=new Mt(m.array.slice(),m.itemSize,m.normalized)),m.normalized=!1;for(let C=0,L=R.length;C<L;C++){const _=R[C];if(m.setX(_,E[C*l]),l>=2&&m.setY(_,E[C*l+1]),l>=3&&m.setZ(_,E[C*l+2]),l>=4&&m.setW(_,E[C*l+3]),l>=5)throw new Error("THREE.GLTFLoader: Unsupported itemSize in sparse BufferAttribute.")}m.normalized=g}return m})}loadTexture(e){const t=this.json,i=this.options,s=t.textures[e].source,a=t.images[s];let o=this.textureLoader;if(a.uri){const l=i.manager.getHandler(a.uri);l!==null&&(o=l)}return this.loadTextureImage(e,s,o)}loadTextureImage(e,t,i){const n=this,s=this.json,a=s.textures[e],o=s.images[t],l=(o.uri||o.bufferView)+":"+a.sampler;if(this.textureCache[l])return this.textureCache[l];const c=this.loadImageSource(t,i).then(function(h){h.flipY=!1,h.name=a.name||o.name||"",h.name===""&&typeof o.uri=="string"&&o.uri.startsWith("data:image/")===!1&&(h.name=o.uri);const u=(s.samplers||{})[a.sampler]||{};return h.magFilter=ah[u.magFilter]||Yt,h.minFilter=ah[u.minFilter]||Ui,h.wrapS=oh[u.wrapS]||tn,h.wrapT=oh[u.wrapT]||tn,h.generateMipmaps=!h.isCompressedTexture&&h.minFilter!==Rt&&h.minFilter!==Yt,n.associations.set(h,{textures:e}),h}).catch(function(){return null});return this.textureCache[l]=c,c}loadImageSource(e,t){const i=this,n=this.json,s=this.options;if(this.sourceCache[e]!==void 0)return this.sourceCache[e].then(d=>d.clone());const a=n.images[e],o=self.URL||self.webkitURL;let l=a.uri||"",c=!1;if(a.bufferView!==void 0)l=i.getDependency("bufferView",a.bufferView).then(function(d){c=!0;const u=new Blob([d],{type:a.mimeType});return l=o.createObjectURL(u),l});else if(a.uri===void 0)throw new Error("THREE.GLTFLoader: Image "+e+" is missing URI and bufferView");const h=Promise.resolve(l).then(function(d){return new Promise(function(u,f){let g=u;t.isImageBitmapLoader===!0&&(g=function(v){const m=new wt(v);m.needsUpdate=!0,u(m)}),t.load(Os.resolveURL(d,s.path),g,void 0,f)})}).then(function(d){return c===!0&&o.revokeObjectURL(l),Ni(d,a),d.userData.mimeType=a.mimeType||$x(a.uri),d}).catch(function(d){throw console.error("THREE.GLTFLoader: Couldn't load texture",l),d});return this.sourceCache[e]=h,h}assignTexture(e,t,i,n){const s=this;return this.getDependency("texture",i.index).then(function(a){if(!a)return null;if(i.texCoord!==void 0&&i.texCoord>0&&(a=a.clone(),a.channel=i.texCoord),s.extensions[qe.KHR_TEXTURE_TRANSFORM]){const o=i.extensions!==void 0?i.extensions[qe.KHR_TEXTURE_TRANSFORM]:void 0;if(o){const l=s.associations.get(a);a=s.extensions[qe.KHR_TEXTURE_TRANSFORM].extendTexture(a,o),s.associations.set(a,l)}}return n!==void 0&&(a.colorSpace=n),e[t]=a,a})}assignFinalMaterial(e){const t=e.geometry;let i=e.material;const n=t.attributes.tangent===void 0,s=t.attributes.color!==void 0,a=t.attributes.normal===void 0;if(e.isPoints){const o="PointsMaterial:"+i.uuid;let l=this.cache.get(o);l||(l=new ta,mi.prototype.copy.call(l,i),l.color.copy(i.color),l.map=i.map,l.sizeAttenuation=!1,this.cache.add(o,l)),i=l}else if(e.isLine){const o="LineBasicMaterial:"+i.uuid;let l=this.cache.get(o);l||(l=new cu,mi.prototype.copy.call(l,i),l.color.copy(i.color),l.map=i.map,this.cache.add(o,l)),i=l}if(n||s||a){let o="ClonedMaterial:"+i.uuid+":";n&&(o+="derivative-tangents:"),s&&(o+="vertex-colors:"),a&&(o+="flat-shading:");let l=this.cache.get(o);l||(l=i.clone(),s&&(l.vertexColors=!0),a&&(l.flatShading=!0),n&&(l.normalScale&&(l.normalScale.y*=-1),l.clearcoatNormalScale&&(l.clearcoatNormalScale.y*=-1)),this.cache.add(o,l),this.associations.set(l,this.associations.get(i))),i=l}e.material=i}getMaterialType(){return pt}loadMaterial(e){const t=this,i=this.json,n=this.extensions,s=i.materials[e];let a;const o={},l=s.extensions||{},c=[];if(l[qe.KHR_MATERIALS_UNLIT]){const d=n[qe.KHR_MATERIALS_UNLIT];a=d.getMaterialType(),c.push(d.extendParams(o,s,t))}else{const d=s.pbrMetallicRoughness||{};if(o.color=new ge(1,1,1),o.opacity=1,Array.isArray(d.baseColorFactor)){const u=d.baseColorFactor;o.color.setRGB(u[0],u[1],u[2],Gt),o.opacity=u[3]}d.baseColorTexture!==void 0&&c.push(t.assignTexture(o,"map",d.baseColorTexture,yt)),o.metalness=d.metallicFactor!==void 0?d.metallicFactor:1,o.roughness=d.roughnessFactor!==void 0?d.roughnessFactor:1,d.metallicRoughnessTexture!==void 0&&(c.push(t.assignTexture(o,"metalnessMap",d.metallicRoughnessTexture)),c.push(t.assignTexture(o,"roughnessMap",d.metallicRoughnessTexture))),a=this._invokeOne(function(u){return u.getMaterialType&&u.getMaterialType(e)}),c.push(Promise.all(this._invokeAll(function(u){return u.extendMaterialParams&&u.extendMaterialParams(e,o)})))}s.doubleSided===!0&&(o.side=zt);const h=s.alphaMode||Za.OPAQUE;if(h===Za.BLEND?(o.transparent=!0,o.depthWrite=!1):(o.transparent=!1,h===Za.MASK&&(o.alphaTest=s.alphaCutoff!==void 0?s.alphaCutoff:.5)),s.normalTexture!==void 0&&a!==Ut&&(c.push(t.assignTexture(o,"normalMap",s.normalTexture)),o.normalScale=new Q(1,1),s.normalTexture.scale!==void 0)){const d=s.normalTexture.scale;o.normalScale.set(d,d)}if(s.occlusionTexture!==void 0&&a!==Ut&&(c.push(t.assignTexture(o,"aoMap",s.occlusionTexture)),s.occlusionTexture.strength!==void 0&&(o.aoMapIntensity=s.occlusionTexture.strength)),s.emissiveFactor!==void 0&&a!==Ut){const d=s.emissiveFactor;o.emissive=new ge().setRGB(d[0],d[1],d[2],Gt)}return s.emissiveTexture!==void 0&&a!==Ut&&c.push(t.assignTexture(o,"emissiveMap",s.emissiveTexture,yt)),Promise.all(c).then(function(){const d=new a(o);return s.name&&(d.name=s.name),Ni(d,s),t.associations.set(d,{materials:e}),s.extensions&&un(n,d,s),d})}createUniqueName(e){const t=st.sanitizeNodeName(e||"");return t in this.nodeNamesUsed?t+"_"+ ++this.nodeNamesUsed[t]:(this.nodeNamesUsed[t]=0,t)}loadGeometries(e){const t=this,i=this.extensions,n=this.primitiveCache;function s(o){return i[qe.KHR_DRACO_MESH_COMPRESSION].decodePrimitive(o,t).then(function(l){return lh(l,o,t)})}const a=[];for(let o=0,l=e.length;o<l;o++){const c=e[o],h=Qx(c),d=n[h];if(d)a.push(d.promise);else{let u;c.extensions&&c.extensions[qe.KHR_DRACO_MESH_COMPRESSION]?u=s(c):u=lh(new vt,c,t),n[h]={primitive:c,promise:u},a.push(u)}}return Promise.all(a)}loadMesh(e){const t=this,i=this.json,n=this.extensions,s=i.meshes[e],a=s.primitives,o=[];for(let l=0,c=a.length;l<c;l++){const h=a[l].material===void 0?Kx(this.cache):this.getDependency("material",a[l].material);o.push(h)}return o.push(t.loadGeometries(a)),Promise.all(o).then(function(l){const c=l.slice(0,l.length-1),h=l[l.length-1],d=[];for(let f=0,g=h.length;f<g;f++){const v=h[f],m=a[f];let p;const w=c[f];if(m.mode===ti.TRIANGLES||m.mode===ti.TRIANGLE_STRIP||m.mode===ti.TRIANGLE_FAN||m.mode===void 0)p=s.isSkinnedMesh===!0?new J0(v,w):new Fe(v,w),p.isSkinnedMesh===!0&&p.normalizeSkinWeights(),m.mode===ti.TRIANGLE_STRIP?p.geometry=sh(p.geometry,Bh):m.mode===ti.TRIANGLE_FAN&&(p.geometry=sh(p.geometry,Do));else if(m.mode===ti.LINES)p=new ev(v,w);else if(m.mode===ti.LINE_STRIP)p=new ul(v,w);else if(m.mode===ti.LINE_LOOP)p=new tv(v,w);else if(m.mode===ti.POINTS)p=new dl(v,w);else throw new Error("THREE.GLTFLoader: Primitive mode unsupported: "+m.mode);Object.keys(p.geometry.morphAttributes).length>0&&Jx(p,s),p.name=t.createUniqueName(s.name||"mesh_"+e),Ni(p,s),m.extensions&&un(n,p,m),t.assignFinalMaterial(p),d.push(p)}for(let f=0,g=d.length;f<g;f++)t.associations.set(d[f],{meshes:e,primitives:f});if(d.length===1)return s.extensions&&un(n,d[0],s),d[0];const u=new bt;s.extensions&&un(n,u,s),t.associations.set(u,{meshes:e});for(let f=0,g=d.length;f<g;f++)u.add(d[f]);return u})}loadCamera(e){let t;const i=this.json.cameras[e],n=i[i.type];if(!n){console.warn("THREE.GLTFLoader: Missing camera parameters.");return}return i.type==="perspective"?t=new kt(zh.radToDeg(n.yfov),n.aspectRatio||1,n.znear||1,n.zfar||2e6):i.type==="orthographic"&&(t=new $r(-n.xmag,n.xmag,n.ymag,-n.ymag,n.znear,n.zfar)),i.name&&(t.name=this.createUniqueName(i.name)),Ni(t,i),Promise.resolve(t)}loadSkin(e){const t=this.json.skins[e],i=[];for(let n=0,s=t.joints.length;n<s;n++)i.push(this._loadNodeShallow(t.joints[n]));return t.inverseBindMatrices!==void 0?i.push(this.getDependency("accessor",t.inverseBindMatrices)):i.push(null),Promise.all(i).then(function(n){const s=n.pop(),a=n,o=[],l=[];for(let c=0,h=a.length;c<h;c++){const d=a[c];if(d){o.push(d);const u=new Oe;s!==null&&u.fromArray(s.array,c*16),l.push(u)}else console.warn('THREE.GLTFLoader: Joint "%s" could not be found.',t.joints[c])}return new hl(o,l)})}loadAnimation(e){const t=this.json,i=this,n=t.animations[e],s=n.name?n.name:"animation_"+e,a=[],o=[],l=[],c=[],h=[];for(let d=0,u=n.channels.length;d<u;d++){const f=n.channels[d],g=n.samplers[f.sampler],v=f.target,m=v.node,p=n.parameters!==void 0?n.parameters[g.input]:g.input,w=n.parameters!==void 0?n.parameters[g.output]:g.output;v.node!==void 0&&(a.push(this.getDependency("node",m)),o.push(this.getDependency("accessor",p)),l.push(this.getDependency("accessor",w)),c.push(g),h.push(v))}return Promise.all([Promise.all(a),Promise.all(o),Promise.all(l),Promise.all(c),Promise.all(h)]).then(function(d){const u=d[0],f=d[1],g=d[2],v=d[3],m=d[4],p=[];for(let w=0,M=u.length;w<M;w++){const x=u[w],R=f[w],E=g[w],C=v[w],L=m[w];if(x===void 0)continue;x.updateMatrix&&x.updateMatrix();const _=i._createAnimationTracks(x,R,E,C,L);if(_)for(let b=0;b<_.length;b++)p.push(_[b])}return new Wo(s,void 0,p)})}createNodeMesh(e){const t=this.json,i=this,n=t.nodes[e];return n.mesh===void 0?null:i.getDependency("mesh",n.mesh).then(function(s){const a=i._getNodeRef(i.meshCache,n.mesh,s);return n.weights!==void 0&&a.traverse(function(o){if(o.isMesh)for(let l=0,c=n.weights.length;l<c;l++)o.morphTargetInfluences[l]=n.weights[l]}),a})}loadNode(e){const t=this.json,i=this,n=t.nodes[e],s=i._loadNodeShallow(e),a=[],o=n.children||[];for(let c=0,h=o.length;c<h;c++)a.push(i.getDependency("node",o[c]));const l=n.skin===void 0?Promise.resolve(null):i.getDependency("skin",n.skin);return Promise.all([s,Promise.all(a),l]).then(function(c){const h=c[0],d=c[1],u=c[2];u!==null&&h.traverse(function(f){f.isSkinnedMesh&&f.bind(u,e_)});for(let f=0,g=d.length;f<g;f++)h.add(d[f]);return h})}_loadNodeShallow(e){const t=this.json,i=this.extensions,n=this;if(this.nodeCache[e]!==void 0)return this.nodeCache[e];const s=t.nodes[e],a=s.name?n.createUniqueName(s.name):"",o=[],l=n._invokeOne(function(c){return c.createNodeMesh&&c.createNodeMesh(e)});return l&&o.push(l),s.camera!==void 0&&o.push(n.getDependency("camera",s.camera).then(function(c){return n._getNodeRef(n.cameraCache,s.camera,c)})),n._invokeAll(function(c){return c.createNodeAttachment&&c.createNodeAttachment(e)}).forEach(function(c){o.push(c)}),this.nodeCache[e]=Promise.all(o).then(function(c){let h;if(s.isBone===!0?h=new au:c.length>1?h=new bt:c.length===1?h=c[0]:h=new ft,h!==c[0])for(let d=0,u=c.length;d<u;d++)h.add(c[d]);if(s.name&&(h.userData.name=s.name,h.name=a),Ni(h,s),s.extensions&&un(i,h,s),s.matrix!==void 0){const d=new Oe;d.fromArray(s.matrix),h.applyMatrix4(d)}else s.translation!==void 0&&h.position.fromArray(s.translation),s.rotation!==void 0&&h.quaternion.fromArray(s.rotation),s.scale!==void 0&&h.scale.fromArray(s.scale);return n.associations.has(h)||n.associations.set(h,{}),n.associations.get(h).nodes=e,h}),this.nodeCache[e]}loadScene(e){const t=this.extensions,i=this.json.scenes[e],n=this,s=new bt;i.name&&(s.name=n.createUniqueName(i.name)),Ni(s,i),i.extensions&&un(t,s,i);const a=i.nodes||[],o=[];for(let l=0,c=a.length;l<c;l++)o.push(n.getDependency("node",a[l]));return Promise.all(o).then(function(l){for(let h=0,d=l.length;h<d;h++)s.add(l[h]);const c=h=>{const d=new Map;for(const[u,f]of n.associations)(u instanceof mi||u instanceof wt)&&d.set(u,f);return h.traverse(u=>{const f=n.associations.get(u);f!=null&&d.set(u,f)}),d};return n.associations=c(s),s})}_createAnimationTracks(e,t,i,n,s){const a=[],o=e.name?e.name:e.uuid,l=[];ji[s.path]===ji.weights?e.traverse(function(u){u.morphTargetInfluences&&l.push(u.name?u.name:u.uuid)}):l.push(o);let c;switch(ji[s.path]){case ji.weights:c=rs;break;case ji.rotation:c=as;break;case ji.position:case ji.scale:c=os;break;default:switch(i.itemSize){case 1:c=rs;break;case 2:case 3:default:c=os;break}break}const h=n.interpolation!==void 0?qx[n.interpolation]:Hs,d=this._getArrayFromAccessor(i);for(let u=0,f=l.length;u<f;u++){const g=new c(l[u]+"."+ji[s.path],t.array,d,h);n.interpolation==="CUBICSPLINE"&&this._createCubicSplineTrackInterpolant(g),a.push(g)}return a}_getArrayFromAccessor(e){let t=e.array;if(e.normalized){const i=Zo(t.constructor),n=new Float32Array(t.length);for(let s=0,a=t.length;s<a;s++)n[s]=t[s]*i;t=n}return t}_createCubicSplineTrackInterpolant(e){e.createInterpolant=function(i){const n=this instanceof as?Zx:Eu;return new n(this.times,this.values,this.getValueSize()/3,i)},e.createInterpolant.isInterpolantFactoryMethodGLTFCubicSpline=!0}}function i_(r,e,t){const i=e.attributes,n=new Gi;if(i.POSITION!==void 0){const o=t.json.accessors[i.POSITION],l=o.min,c=o.max;if(l!==void 0&&c!==void 0){if(n.set(new y(l[0],l[1],l[2]),new y(c[0],c[1],c[2])),o.normalized){const h=Zo(Jn[o.componentType]);n.min.multiplyScalar(h),n.max.multiplyScalar(h)}}else{console.warn("THREE.GLTFLoader: Missing min/max properties for accessor POSITION.");return}}else return;const s=e.targets;if(s!==void 0){const o=new y,l=new y;for(let c=0,h=s.length;c<h;c++){const d=s[c];if(d.POSITION!==void 0){const u=t.json.accessors[d.POSITION],f=u.min,g=u.max;if(f!==void 0&&g!==void 0){if(l.setX(Math.max(Math.abs(f[0]),Math.abs(g[0]))),l.setY(Math.max(Math.abs(f[1]),Math.abs(g[1]))),l.setZ(Math.max(Math.abs(f[2]),Math.abs(g[2]))),u.normalized){const v=Zo(Jn[u.componentType]);l.multiplyScalar(v)}o.max(l)}else console.warn("THREE.GLTFLoader: Missing min/max properties for accessor POSITION.")}}n.expandByVector(o)}r.boundingBox=n;const a=new Mi;n.getCenter(a.center),a.radius=n.min.distanceTo(n.max)/2,r.boundingSphere=a}function lh(r,e,t){const i=e.attributes,n=[];function s(a,o){return t.getDependency("accessor",a).then(function(l){r.setAttribute(o,l)})}for(const a in i){const o=Yo[a]||a.toLowerCase();o in r.attributes||n.push(s(i[a],o))}if(e.indices!==void 0&&!r.index){const a=t.getDependency("accessor",e.indices).then(function(o){r.setIndex(o)});n.push(a)}return je.workingColorSpace!==Gt&&"COLOR_0"in i&&console.warn(`THREE.GLTFLoader: Converting vertex colors from "srgb-linear" to "${je.workingColorSpace}" not supported.`),Ni(r,e),i_(r,e,t),Promise.all(n).then(function(){return e.targets!==void 0?jx(r,e.targets,t):r})}function n_(r){const e=new Map,t=new Map,i=r.clone();return Cu(r,i,function(n,s){e.set(s,n),t.set(n,s)}),i.traverse(function(n){if(!n.isSkinnedMesh)return;const s=n,a=e.get(n),o=a.skeleton.bones;s.skeleton=a.skeleton.clone(),s.bindMatrix.copy(a.bindMatrix),s.skeleton.bones=o.map(function(l){return t.get(l)}),s.bind(s.skeleton,s.bindMatrix)}),i}function Cu(r,e,t){t(r,e);for(let i=0;i<r.children.length;i++)Cu(r.children[i],e.children[i],t)}function s_(r){return{uTime:{value:0},uCausticsMap:{value:r},uFurnaceHeat:{value:.45},uSunStrength:{value:1},uDuskFactor:{value:0}}}function Jt(r,e,t={}){const i=t.wetFloor?1:0,n=t.receiveCaustics!==void 0?t.receiveCaustics:!t.isTerrain&&!t.isFoliage,s=n?1:0,a=t.isSubterranean?1:0,o=t.isCharacter?1:0,l=t.isSkin?1:0,c=t.isTerrain?1:0,h=t.isFoliage?1:0,d=!!(t.windSway??t.isFoliage),u=!!(t.foliageTranslucency??t.isFoliage),f=d?1:0,g=u?1:0;return r.customProgramCacheKey=()=>`aquae_sulis_hdr_gi_v3_${i}_${s}_${a}_${o}_${l}_${c}_${h}_${f}_${g}`,r.onBeforeCompile=v=>{v.uniforms.uTime=e.uTime,v.uniforms.uCausticsMap=e.uCausticsMap,v.uniforms.uFurnaceHeat=e.uFurnaceHeat,v.uniforms.uSunStrength=e.uSunStrength,v.uniforms.uDuskFactor=e.uDuskFactor,v.vertexShader=v.vertexShader.replace("#include <common>",`
        #include <common>
        ${d?"uniform float uTime;":""}
        varying vec3 vRomanWorldPos;
        varying vec3 vRomanWorldNormal;
        `).replace("#include <begin_vertex>",`
        #include <begin_vertex>
        ${d?`
          {
            // Gentle Somerset breeze sway for 3D oaks, cypresses, willows & riverside reeds!
            // Supports regular meshes, InstancedMesh, and BatchedMesh while anchoring roots at y = 0.
            vec4 rWindOrig = vec4(0.0, 0.0, 0.0, 1.0);
            #ifdef USE_BATCHING
              rWindOrig = batchingMatrix * rWindOrig;
            #endif
            #ifdef USE_INSTANCING
              rWindOrig = instanceMatrix * rWindOrig;
            #endif
            vec3 rAnchor = (modelMatrix * rWindOrig).xyz;
            vec3 rWindRef = rAnchor + position;

            // Grounded stems/reeds stay pinned at position.y == 0; centered canopy clusters sway gently outward
            float rSwayMask = position.y >= 0.0
              ? smoothstep(0.04, 1.45, position.y)
              : smoothstep(-0.04, -1.25, position.y) * 0.62;

            float rPhase = rAnchor.x * 0.17 + rAnchor.z * 0.13 + position.x * 0.45 + position.z * 0.38;
            float rGust = 0.68 + 0.32 * sin(uTime * 0.46 + rWindRef.x * 0.052 - rWindRef.z * 0.041);
            float rPrimary = sin(uTime * 1.38 + rPhase) * 0.072 * rGust;
            float rCross   = cos(uTime * 1.08 + rPhase * 1.27 + 1.15) * 0.042 * rGust;
            float rFlutter = sin(uTime * 3.6 + position.x * 3.1 + position.y * 2.5 + rAnchor.z) * 0.017;

            transformed.x += (rPrimary + rFlutter) * rSwayMask;
            transformed.z += (rCross + rFlutter * 0.72) * rSwayMask;
            transformed.y += sin(uTime * 2.05 + rPhase) * 0.011 * rSwayMask;
          }
        `:""}
        `).replace("#include <worldpos_vertex>",`
        #include <worldpos_vertex>
        {
          vec4 rWp = vec4(transformed, 1.0);
          vec3 rWn = objectNormal;
          #ifdef USE_BATCHING
            rWp = batchingMatrix * rWp;
            rWn = mat3(batchingMatrix) * rWn;
          #endif
          #ifdef USE_INSTANCING
            rWp = instanceMatrix * rWp;
            rWn = mat3(instanceMatrix) * rWn;
          #endif
          rWp = modelMatrix * rWp;
          vRomanWorldPos = rWp.xyz;
          vRomanWorldNormal = normalize(mat3(modelMatrix) * rWn);
        }
        `),v.fragmentShader=v.fragmentShader.replace("#include <common>",`
        #include <common>
        uniform float uTime;
        uniform sampler2D uCausticsMap;
        uniform float uFurnaceHeat;
        uniform float uSunStrength;
        uniform float uDuskFactor;
        varying vec3 vRomanWorldPos;
        varying vec3 vRomanWorldNormal;

        float romanHash2(vec2 p) {
          return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453123);
        }

        float romanNoise2(vec2 p) {
          vec2 i = floor(p);
          vec2 f = fract(p);
          vec2 u = f * f * (3.0 - 2.0 * f);
          return mix(
            mix(romanHash2(i + vec2(0.0, 0.0)), romanHash2(i + vec2(1.0, 0.0)), u.x),
            mix(romanHash2(i + vec2(0.0, 1.0)), romanHash2(i + vec2(1.0, 1.0)), u.x),
            u.y
          );
        }

        float romanBoxDist(vec2 p, vec2 bMin, vec2 bMax) {
          vec2 c = (bMin + bMax) * 0.5;
          vec2 e = (bMax - bMin) * 0.5;
          vec2 q = abs(p - c) - e;
          return length(max(q, 0.0)) + min(max(q.x, q.y), 0.0);
        }

        // Exact signed distance to all Aquae Sulis v3 1:1 thermal water basins + Sacred Spring reservoir!
        float romanNearestPoolDist(vec2 xz) {
          // 1. The Great Bath (23.6m x 10.8m Mendip lead pool)
          float d = romanBoxDist(xz, vec2(-11.8, -5.4), vec2(11.8, 5.4));
          // 2. The Circular Bath (Frigidarium cold plunge, R = 4.25m centered at -22.45, 0.0)
          d = min(d, length(xz - vec2(-22.45, 0.0)) - 4.25);
          // 3. The Lucas Bath (Women's East Wing warm rectangular pool)
          d = min(d, romanBoxDist(xz, vec2(19.6, -5.5), vec2(25.1, 5.5)));
          // 4. Men's Oblong Hot Immersion Bath (West Suite)
          d = min(d, romanBoxDist(xz, vec2(-36.5, -5.0), vec2(-29.6, -1.2)));
          // 5. Men's Far-West Rectangular Bath (West Suite)
          d = min(d, romanBoxDist(xz, vec2(-50.8, -3.1), vec2(-46.1, 5.6)));
          // 6. Women's Lucas North & South Domed Plunges (R = 2.95m centered at 22.35, +/-10.5)
          d = min(d, length(xz - vec2(22.35, -10.5)) - 2.95);
          d = min(d, length(xz - vec2(22.35,  10.5)) - 2.95);
          // 7. Women's East Caldarium Twin NE Hot Plunges (R = 1.95m centered at 30.2 & 38.4, -9.8)
          d = min(d, length(xz - vec2(30.2, -9.8)) - 1.95);
          d = min(d, length(xz - vec2(38.4, -9.8)) - 1.95);
          // 8. The Sacred Spring (King's Spring irregular octagonal geothermal reservoir)
          d = min(d, romanBoxDist(xz, vec2(-31.0, -23.2), vec2(-14.2, -11.4)));
          return d;
        }

        void addRomanFireLight(
          vec3 wp, vec3 wn, vec3 viewDir,
          vec3 lp, vec3 color, float radius, float flick, float rough,
          inout vec3 diffOut, inout vec3 specOut
        ) {
          vec3 L = lp - wp;
          float d2 = dot(L, L);
          float r2 = radius * radius;
          if (d2 >= r2) return;
          float dist = sqrt(d2 + 0.0001);
          vec3 lDir = L / dist;
          float win = 1.0 - d2 / r2;
          float atten = (win * win) / (0.38 + d2 * 0.22) * flick;
          float ndl = dot(wn, lDir);
          float wrapNdl = max(0.0, (ndl + 0.24) / 1.24);
          diffOut += color * wrapNdl * atten;
          if (ndl > 0.0) {
            vec3 H = normalize(lDir + viewDir);
            float gloss = 1.0 - clamp(rough, 0.06, 0.96);
            float specPow = mix(10.0, 96.0, gloss * gloss);
            float spec = pow(max(dot(wn, H), 0.0), specPow) * mix(0.05, 0.95, gloss * gloss);
            specOut += color * spec * atten * 0.85;
          }
        }
        `).replace("#include <roughnessmap_fragment>",`
        #include <roughnessmap_fragment>
        ${!t.isCharacter&&!t.isTerrain&&!t.isFoliage?`
          // Micro-detail world-space Bath limestone weathering variation (6-12m scale, zero tiling!)
          {
            float rDielectric = 1.0 - clamp(metalness, 0.0, 1.0);
            if (rDielectric > 0.05) {
              vec2 rStoneCoord = vRomanWorldPos.xz + vec2(vRomanWorldPos.y * 0.62, -vRomanWorldPos.y * 0.48);
              float rBlotchMacro = romanNoise2(rStoneCoord * 0.105);       // ~9.5m warm-cool quarry block drift
              float rBlotchMed   = romanNoise2(rStoneCoord * 0.23 + 17.3); // ~4.3m subtle lichen/weathering blotch
              float rBlotch = rBlotchMacro * 0.66 + rBlotchMed * 0.34;
              vec3 rCoolStone = vec3(0.945, 0.960, 0.988);
              vec3 rWarmStone = vec3(1.045, 1.014, 0.962);
              vec3 rStoneTint = mix(rCoolStone, rWarmStone, smoothstep(0.18, 0.82, rBlotch));
              float rValDrift = 0.945 + 0.11 * rBlotch;
              diffuseColor.rgb *= mix(vec3(1.0), rStoneTint * rValDrift, rDielectric * 0.85);
              roughnessFactor = clamp(roughnessFactor + (0.5 - rBlotchMed) * 0.075 * rDielectric, 0.08, 0.98);
            }
          }
        `:""}
        ${t.isTerrain?`
          // Multi-scale Somerset valley & Cotswold hills organic meadow/limestone variation (zero tiling!)
          {
            vec2 rTerrP = vRomanWorldPos.xz;
            float rMacro = romanNoise2(rTerrP * 0.065);
            float rMed   = romanNoise2(rTerrP * 0.18 + 31.7);
            float rFine  = romanNoise2(rTerrP * 0.55 - 11.4);
            float rMix   = rMacro * 0.55 + rMed * 0.32 + rFine * 0.13;
            vec3 rMeadowLush = vec3(0.86, 0.98, 0.85);
            vec3 rMeadowGold = vec3(1.09, 1.03, 0.86);
            vec3 rTerrTint   = mix(rMeadowLush, rMeadowGold, smoothstep(0.22, 0.78, rMix));
            // Subtle warm Cotswold limestone outcrop tint on steeper valley slopes
            float rSlope = smoothstep(0.16, 0.48, 1.0 - abs(normalize(vRomanWorldNormal).y));
            rTerrTint = mix(rTerrTint, vec3(1.05, 0.99, 0.90), rSlope * 0.45);
            // Richer damp river-valley soil & lush bank moss near River Avon elevation
            float rLowDamp = 1.0 - smoothstep(-2.4, 0.4, vRomanWorldPos.y);
            diffuseColor.rgb *= rTerrTint * (0.91 + 0.18 * rMix) * mix(1.0, 0.84, rLowDamp * 0.55);
            roughnessFactor = clamp(roughnessFactor + (0.5 - rMed) * 0.09 - rLowDamp * 0.10, 0.28, 0.98);
          }
        `:""}
        ${t.isFoliage?`
          // Natural per-crown & canopy height tonal variation for 3D oaks, cypresses, willows & reeds
          {
            vec2 rFolP = vRomanWorldPos.xz * 0.14 + vec2(vRomanWorldPos.y * 0.19);
            float rCanopyVar = romanNoise2(rFolP) * 0.65 + romanNoise2(rFolP * 2.6 + 9.2) * 0.35;
            vec3 rDeepLeaf = vec3(0.84, 0.94, 0.84);
            vec3 rSunLeaf  = vec3(1.12, 1.06, 0.82);
            float rCrownUp = smoothstep(-0.35, 0.75, normalize(vRomanWorldNormal).y);
            diffuseColor.rgb *= mix(rDeepLeaf, rSunLeaf, clamp(rCanopyVar * 0.72 + rCrownUp * 0.35, 0.0, 1.0));
          }
        `:""}
        ${t.wetFloor?`
          if (vRomanWorldPos.y > -1.75 && vRomanWorldPos.y < 0.90) {
            float pd = romanNearestPoolDist(vRomanWorldPos.xz);
            float wetZone = 1.0 - smoothstep(-0.25, 2.65, pd);
            float puddleNoise = romanNoise2(vRomanWorldPos.xz * 0.95) * 0.65
                              + (sin(vRomanWorldPos.x * 1.7 + cos(vRomanWorldPos.z * 2.1)) * 0.5 + 0.5) * 0.35;
            float wetness = clamp(wetZone * (0.64 + 0.48 * puddleNoise), 0.0, 1.0);
            roughnessFactor = mix(roughnessFactor, 0.085, wetness * 0.88);
            diffuseColor.rgb *= mix(1.0, 0.70, wetness * 0.60);
          }
        `:""}
        // Geometric Specular Anti-Aliasing (Toksvig / Vlachos screen-space normal variance clamping)
        // Eliminates shiny pixel fireflies on finely fluted Corinthian columns, dentil cornices & terracotta tiles!
        {
          vec3 rGeoN = normalize(vRomanWorldNormal);
          vec3 rDndu = dFdx(rGeoN);
          vec3 rDndv = dFdy(rGeoN);
          float rGeoVariance = max(dot(rDndu, rDndu), dot(rDndv, rDndv));
          float rKernelRough2 = min(2.0 * rGeoVariance * 0.25, 0.18);
          float rBaseRough2 = roughnessFactor * roughnessFactor;
          roughnessFactor = sqrt(clamp(rBaseRough2 + rKernelRough2, 0.0025, 1.0));
        }
        `).replace("#include <aomap_fragment>",`
        #include <aomap_fragment>
        ${!t.isCharacter&&!t.isTerrain&&!t.isFoliage?`
          {
            vec3 rWpAo = vRomanWorldPos;
            vec3 rWnAo = normalize(vRomanWorldNormal);
            float rCamDistAo = length(cameraPosition - rWpAo);
            float rAo = 1.0;

            bool rInSanctuary = (rWpAo.x > -57.0 && rWpAo.x < 46.0 && rWpAo.z > -57.0 && rWpAo.z < 30.0);
            float downShade = mix(0.82, 1.0, smoothstep(-0.85, 0.40, rWnAo.y));
            if (rInSanctuary) {
              if (rWpAo.y < -1.60) {
                // Gentle open-top North Great Drain culvert trench grounding without crushing to black
                float drainDepth = smoothstep(-2.15, -0.75, rWpAo.y);
                rAo = mix(0.74, 1.0, drainDepth) * downShade;
              } else {
                // Crisp open-top Stage 1 cutaway ambient grounding
                rAo = mix(0.88, 1.0, downShade);
              }
            } else {
              rAo = mix(0.86, 1.0, downShade);
            }

            // Sculpted relief crevice AO (enhances flutes, coffers, steps, mosaics & mortar joints!)
            float rReliefTilt = clamp(1.0 - max(dot(normal, nonPerturbedNormal), 0.0), 0.0, 1.0);
            float rReliefFade = smoothstep(54.0, 4.0, rCamDistAo);
            float rReliefAo = 1.0 - rReliefTilt * 0.34 * rReliefFade;

            // Fine geometric curvature crevice darkening (fluted columns & carved moldings)
            vec3 rAoDx = dFdx(rWnAo);
            vec3 rAoDy = dFdy(rWnAo);
            float rCurv = clamp((dot(rAoDx, rAoDx) + dot(rAoDy, rAoDy)) * 0.26, 0.0, 0.14) * rReliefFade;
            float rTotalAo = clamp(rAo * rReliefAo * (1.0 - rCurv), 0.58, 1.0);

            reflectedLight.indirectDiffuse *= rTotalAo;
            reflectedLight.indirectSpecular *= mix(1.0, rTotalAo, 0.65);
          }
        `:""}
        ${t.isFoliage?`
          // Volumetric canopy self-occlusion for 3D oaks, cypresses, willows & reeds
          {
            vec3 rFolN = normalize(vRomanWorldNormal);
            float rCanopyAo = mix(0.56, 1.0, smoothstep(-0.75, 0.58, rFolN.y));
            reflectedLight.indirectDiffuse *= rCanopyAo;
            reflectedLight.indirectSpecular *= mix(1.0, rCanopyAo, 0.65);
          }
        `:""}
        ${t.isTerrain?`
          // Subtle valley hollow & slope indirect grounding on Somerset terrain
          {
            vec3 rTerrN = normalize(vRomanWorldNormal);
            float rTerrAo = mix(0.84, 1.0, smoothstep(-0.15, 0.85, rTerrN.y));
            reflectedLight.indirectDiffuse *= rTerrAo;
          }
        `:""}
        `).replace("#include <opaque_fragment>",`
        {
          vec3 wp = vRomanWorldPos;
          vec3 wn = normalize(vRomanWorldNormal);
          vec3 rViewDir = normalize(cameraPosition - wp);
          vec3 fireDiff = vec3(0.0);
          vec3 fireSpec = vec3(0.0);

          bool rNearBathhouse = (wp.x > -57.0 && wp.x < 46.0 && wp.z > -57.0 && wp.z < 30.0);

          if (rNearBathhouse) {
            // 1. Refined Room-Specific Bath Honey-Limestone & Geothermal Emerald Radiosity GI!
            float upBounceMask = clamp(0.64 - wn.y * 0.46, 0.14, 1.0);
            float greatBathGlow  = 1.0 - smoothstep(5.2, 16.5, length((wp.xz - vec2(  0.0,   0.0)) * vec2(0.56, 0.98)));
            float springGlow     = 1.0 - smoothstep(3.5, 11.0, length( wp.xz - vec2(-22.8, -17.4)));
            float circularGlow   = 1.0 - smoothstep(3.2,  8.6, length( wp.xz - vec2(-22.45,  0.0)));
            float lucasGlow      = 1.0 - smoothstep(3.2,  9.6, length((wp.xz - vec2( 22.35,  0.0)) * vec2(1.05, 0.68)));
            float womensEastGlow = 1.0 - smoothstep(3.2, 10.2, length((wp.xz - vec2( 34.3,   1.0)) * vec2(0.95, 0.68)));
            float mensCaldGlow   = 1.0 - smoothstep(3.4, 11.2, length( wp.xz - vec2(-36.5,   5.5)));

            vec3 giBounce = vec3(0.0);
            giBounce += vec3(0.42, 0.76, 0.56) * greatBathGlow * 0.22;  // Emerald-jade bounce on Great Bath piers!
            giBounce += vec3(0.28, 0.72, 0.62) * springGlow * 0.24;     // Steaming 46C Sacred Spring turquoise bounce
            giBounce += vec3(0.34, 0.82, 0.86) * circularGlow * 0.23;   // Cool pale aquamarine Circular Bath bounce!
            giBounce += vec3(0.68, 0.80, 0.56) * lucasGlow * 0.19;      // Warm sunlit mineral-jade Lucas Bath bounce
            giBounce += vec3(0.94, 0.70, 0.42) * womensEastGlow * 0.19; // Warm Bath stone & Hippocamp suite bounce
            giBounce += vec3(0.90, 0.56, 0.34) * mensCaldGlow * 0.20;   // Warm red opus signinum Men's Caldarium glow
            float rReliefGiMask = mix(0.78, 1.0, max(dot(normal, nonPerturbedNormal), 0.0));
            outgoingLight += diffuseColor.rgb * giBounce * upBounceMask * rReliefGiMask * max(0.32, uSunStrength);

            // 2. REFINED LIVE ANIMATED WATER CAUSTICS BOUNCING UP ONTO BATH PIERS, STEPS & CUTAWAY WALLS!
            ${n?`
            bool rIsExteriorCausticZone =
              (wp.z < -24.4) ||
              (wp.x > -12.3 && wp.z < -13.4) ||
              (wp.z > 13.6 && wp.x > -14.0);
            if (wp.y > -1.75 && wp.y < 6.5 && !rIsExteriorCausticZone) {
              float pDist = romanNearestPoolDist(wp.xz);
              float nearPool = 1.0 - smoothstep(-0.5, 5.4, pDist);
              float heightFade = smoothstep(-1.55, 0.18, wp.y) * smoothstep(6.2, 0.9, wp.y);
              float upReceive = clamp(0.46 - wn.y * 0.64 + (abs(wn.x) + abs(wn.z)) * 0.28, 0.0, 1.0);
              float underwaterBoost = wp.y < -0.08 ? 1.42 : 1.0;
              float mask = nearPool * (wp.y < -0.08 ? 1.0 : heightFade * upReceive);
              if (mask > 0.015) {
                vec2 cUv1 = (wp.xz + wp.y * 0.38) * 0.27 + vec2(uTime * 0.032, uTime * 0.019);
                vec2 cUv2 = (wp.xz - wp.y * 0.32) * 0.36 - vec2(uTime * 0.025, -uTime * 0.021);
                float ca1 = texture2D(uCausticsMap, cUv1).r;
                float ca2 = texture2D(uCausticsMap, cUv2).r;
                float caust = pow(clamp((ca1 + ca2) * 0.66, 0.0, 1.0), 2.20);
                // Circular Bath = aquamarine; Lucas Bath = warm jade-teal; Heated Suites = mineral-teal; Great Bath & Spring = emerald-jade!
                vec3 caustTint = (wp.x < -16.8 && wp.x > -28.1 && wp.z > -6.3 && wp.z < 6.3)
                  ? vec3(0.40, 0.94, 1.00)
                  : (wp.x > 16.8 && wp.x < 27.9)
                    ? vec3(0.50, 0.90, 0.72)
                    : (wp.x < -28.1 || wp.x > 27.9)
                      ? vec3(0.76, 0.78, 0.56)
                      : vec3(0.42, 0.92, 0.68);
                outgoingLight += diffuseColor.rgb * caustTint * caust * mask * underwaterBoost * rReliefGiMask * 0.44 * max(0.35, uSunStrength);
              }
            }
            `:""}

            // 3. LOCALIZED FLICKERING ROMAN BRAZIERS, TEMPLE ALTAR & EXTERIOR SUNKEN FURNACES (S1 NE & S2 SW)!
            float f1 = 0.88 + 0.12 * sin(uTime * 11.3 + 0.4) * cos(uTime * 7.1);
            float f2 = 0.88 + 0.12 * sin(uTime * 9.7 + 2.1) * cos(uTime * 6.3);
            float f3 = 0.88 + 0.12 * sin(uTime * 12.8 + 4.3);
            float fireScale = 1.0 + uDuskFactor * 1.05;
            vec3 fireCol = vec3(2.45, 0.95, 0.26) * fireScale;

            // Great Bath Hall 4 corner braziers + Gaius North Alcove brazier
            addRomanFireLight(wp, wn, rViewDir, vec3(-13.4, 1.35, -6.8), fireCol, 9.5, f1, roughnessFactor, fireDiff, fireSpec);
            addRomanFireLight(wp, wn, rViewDir, vec3( 13.4, 1.35, -6.8), fireCol, 9.5, f2, roughnessFactor, fireDiff, fireSpec);
            addRomanFireLight(wp, wn, rViewDir, vec3(-13.4, 1.35,  6.8), fireCol, 9.5, f3, roughnessFactor, fireDiff, fireSpec);
            addRomanFireLight(wp, wn, rViewDir, vec3( 13.4, 1.35,  6.8), fireCol, 9.5, f1, roughnessFactor, fireDiff, fireSpec);
            addRomanFireLight(wp, wn, rViewDir, vec3(  2.4, 1.55, -10.9), fireCol, 8.5, f2, roughnessFactor, fireDiff, fireSpec);

            // Sacred Spring Viewing Passage, Temple Sacrificial Altar (-22.0, 3.2, -38.0) & Temple Pronaos golden glow
            addRomanFireLight(wp, wn, rViewDir, vec3(-22.1, 1.35,  -9.5), fireCol, 8.5, f1, roughnessFactor, fireDiff, fireSpec);
            addRomanFireLight(wp, wn, rViewDir, vec3(-22.0, 3.20, -38.0), fireCol, 11.5, f2, roughnessFactor, fireDiff, fireSpec);
            addRomanFireLight(wp, wn, rViewDir, vec3(-34.2, 4.60, -38.0), vec3(2.6, 1.6, 0.5), 8.0, f1, roughnessFactor, fireDiff, fireSpec);

            // Men's West Suite braziers (Room L, Circular Laconicum M, West Caldarium O/P at Y_HYP_FLOOR = +0.65)
            addRomanFireLight(wp, wn, rViewDir, vec3(-30.5, 2.00,  3.2), fireCol, 9.0, f1, roughnessFactor, fireDiff, fireSpec);
            addRomanFireLight(wp, wn, rViewDir, vec3(-35.2, 2.00, 13.7), fireCol, 8.2, f2, roughnessFactor, fireDiff, fireSpec);
            addRomanFireLight(wp, wn, rViewDir, vec3(-41.5, 2.00, 10.8), fireCol, 9.0, f3, roughnessFactor, fireDiff, fireSpec);

            // Women's East Suite braziers (Room F Caldarium & Room E Tepidarium at Y_HYP_FLOOR = +0.65)
            addRomanFireLight(wp, wn, rViewDir, vec3( 38.6, 2.00, -4.2), fireCol, 9.0, f3, roughnessFactor, fireDiff, fireSpec);
            addRomanFireLight(wp, wn, rViewDir, vec3( 30.2, 2.00,  2.8), fireCol, 9.0, f1, roughnessFactor, fireDiff, fireSpec);

            // Exterior Sunken Staff Furnaces (SW Furnace S2 at -47.0, -0.5, 11.2 & NE Furnace S1 at 34.3, -0.6, -10.0)
            float ffWest = 0.85 + 0.15 * sin(uTime * 15.2) * cos(uTime * 9.4);
            float ffEast = 0.85 + 0.15 * sin(uTime * 13.7 + 1.9) * cos(uTime * 8.6 + 0.8);
            vec3 furnaceFire = vec3(3.6, 0.96, 0.18) * (0.48 + uFurnaceHeat * 1.45);
            addRomanFireLight(wp, wn, rViewDir, vec3(-47.0, -0.5,  11.2), furnaceFire, 11.5, ffWest, roughnessFactor, fireDiff, fireSpec);
            addRomanFireLight(wp, wn, rViewDir, vec3( 34.3, -0.6, -10.0), furnaceFire, 11.5, ffEast, roughnessFactor, fireDiff, fireSpec);
          }

          ${u?`
            // Lush backlit subsurface scattering translucency for Somerset oaks, cypresses, willows & reeds!
            {
              vec3 rSunDir = normalize(vec3(0.42, 0.80, 0.36));
              vec3 rTransLight = normalize(rSunDir + wn * 0.36);
              float rBackScatter = pow(clamp(dot(rViewDir, -rTransLight), 0.0, 1.0), 3.0);
              float rWrapLeaf = clamp((dot(wn, rSunDir) + 0.45) / 1.45, 0.0, 1.0);
              float rCrownLift = smoothstep(-0.35, 0.75, wn.y);
              vec3 rLeafGlowCol = mix(vec3(0.82, 0.96, 0.25), vec3(1.18, 0.60, 0.16), uDuskFactor);
              outgoingLight += diffuseColor.rgb * rLeafGlowCol * (rBackScatter * 0.62 + rWrapLeaf * 0.15 * rCrownLift) * max(0.16, uSunStrength);
            }
          `:""}

          ${t.isSkin?`
            float rim = pow(1.0 - max(dot(wn, rViewDir), 0.0), 2.6);
            outgoingLight += diffuseColor.rgb * vec3(0.32, 0.14, 0.08) * (0.14 + rim * 0.28);
          `:""}

          vec3 specTint = mix(vec3(1.0), diffuseColor.rgb, metalnessFactor);
          outgoingLight += diffuseColor.rgb * fireDiff * 0.56 + specTint * fireSpec * 0.48;
        }
        #include <opaque_fragment>
        `)},r.needsUpdate=!0,r}const r_=["as_great_bath","as_sacred_spring","as_temple_precinct","as_north_plaza_tholos","as_west_baths_mens","as_east_baths_womens","as_south_gym_palaestra","as_subterranean_hypocausts"],a_=["as_somerset_town_valley","tree_oak","tree_cypress","tree_willow","bush_hedgerow","river_reeds"],o_=[...r_,...a_,"column_corinthian","arch_colonnade","alcove_niche","roman_door_frame","roman_door_leaf","door_bar","hypocaust_furnace","hypocaust_pilae"],l_=["statue_classical","bust_imperial","lion_spout","brazier_iron","oil_lamp_hanging","amphora_oil","bench_marble","cubby_rack","linen_stand","aqueduct_valve","steam_damper","firewood_bundle","linen_towel","contract_scroll","tool_pugio","tool_strigil","tool_mallet","tool_skimmer","tool_hemlock"],c_=["char_plebeian","char_merchant","char_senator","char_gaius","char_servus","char_guard"];class h_{materials;lightingUniforms;causticsTex;steamPuffTex;bloodDecalTex;contactShadowTex;edgeAoTex;gltfCache=new Map;textureLoader=new Mu;gltfLoader=new wx;maxAnisotropy=4;async loadAll(e,t){this.maxAnisotropy=Math.min(8,e.capabilities.getMaxAnisotropy());const i=[...o_,...l_,...c_],n=34+i.length;let s=0;const a=pe=>{s++,t&&t(Math.min(100,Math.round(s/n*100)),pe)},o=async(pe,A=!1,S=1,O=1)=>{const q=await this.textureLoader.loadAsync(`./assets/textures/${pe}`);return q.wrapS=tn,q.wrapT=tn,q.repeat.set(S,O),q.anisotropy=this.maxAnisotropy,A&&(q.colorSpace=yt),q},[l,c,h,d,u]=await Promise.all([o("caustics_tile.png",!1,1,1),o("steam_puff.png",!0,1,1),o("blood_decal.png",!0,1,1),o("contact_shadow.png",!0,1,1),o("edge_ao.png",!0,1,1)]);for(const pe of[c,h,d,u])pe.wrapS=Vt,pe.wrapT=Vt;this.causticsTex=l,this.steamPuffTex=c,this.bloodDecalTex=h,this.contactShadowTex=d,this.edgeAoTex=u,this.lightingUniforms=s_(l),a("Loaded optical water caustics & geothermal steam shaders…"),a("Loaded grounded contact shadows & edge AO…");const f=async(pe,A={})=>{const S=A.repeatX??1,O=A.repeatY??1,[q,te,K]=await Promise.all([o(`${pe}_albedo.jpg`,!0,S,O),o(`${pe}_normal.jpg`,!1,S,O),o(`${pe}_roughness.jpg`,!1,S,O)]);if(A.clamp)for(const de of[q,te,K])de.wrapS=Vt,de.wrapT=Vt;a(`Preparing ${pe.replace(/_/g," ")} stonework…`);const Te=new pt({name:A.name??pe,color:A.color??16777215,map:q,normalMap:te,normalScale:new Q(A.normalScale??1,A.normalScale??1),roughnessMap:K,roughness:A.roughness??1,metalness:A.metalness??0,envMapIntensity:A.envMapIntensity??.72});return Jt(Te,this.lightingUniforms,{wetFloor:A.wetFloor,receiveCaustics:A.receiveCaustics,isSubterranean:A.isSubterranean,isTerrain:A.isTerrain})},g=async(pe,A,S=13620920)=>{const O=await this.textureLoader.loadAsync(`./assets/textures/${pe}`);O.flipY=!1,O.colorSpace=yt,O.wrapS=Vt,O.wrapT=Vt,O.anisotropy=this.maxAnisotropy,a(`Preparing ${A.replace(/([A-Z])/g," $1").trim().toLowerCase()} foliage…`);const q=new pt({name:A,color:S,map:O,alphaTest:.4,side:zt,roughness:.78,metalness:0,envMapIntensity:.36});return Jt(q,this.lightingUniforms,{isFoliage:!0,windSway:!0,foliageTranslucency:!0,receiveCaustics:!1})},[v,m,p,w,M,x,R,E,C,L,_,b,P,D,k,Y,j,X,ie,V,he,xe,be,He,Je,J,ae,Ce,me]=await Promise.all([f("bath_limestone",{repeatX:1,repeatY:1,normalScale:1.35,roughness:.92,envMapIntensity:.65}),f("bath_weathered_stone",{repeatX:1,repeatY:1,normalScale:1.35,roughness:.94,envMapIntensity:.68,wetFloor:!0}),f("bath_flagstone",{repeatX:1,repeatY:1,normalScale:1.35,roughness:.85,envMapIntensity:.95,wetFloor:!0}),f("bath_lead",{repeatX:1,repeatY:1,normalScale:1.45,metalness:.45,roughness:.72,envMapIntensity:1.1,wetFloor:!0}),f("bath_opus_signinum",{repeatX:1,repeatY:1,normalScale:1.15,roughness:.92,envMapIntensity:.52}),f("bath_sinter_stone",{repeatX:1,repeatY:1,normalScale:1.5,roughness:.76,envMapIntensity:.9,wetFloor:!0}),f("bath_gorgon_pediment",{clamp:!0,normalScale:1.85,roughness:.88,envMapIntensity:.65,receiveCaustics:!1}),f("bath_hippocamp_mosaic",{clamp:!0,normalScale:1.35,roughness:.65,envMapIntensity:.95,wetFloor:!0}),f("bath_terracotta_roof",{repeatX:1,repeatY:1,normalScale:1.55,roughness:.92,envMapIntensity:.55,receiveCaustics:!1}),f("travertine",{repeatX:2,repeatY:2,normalScale:1.25,envMapIntensity:.65}),f("pompeii_fresco",{clamp:!0,normalScale:.85,envMapIntensity:.55}),f("mosaic_neptune",{clamp:!0,normalScale:1.2,roughness:.52,envMapIntensity:.95,wetFloor:!0}),f("mosaic_geometric",{repeatX:3,repeatY:3,normalScale:1.15,roughness:.58,envMapIntensity:.9,wetFloor:!0}),f("marble_frieze",{repeatX:1,repeatY:1,normalScale:1.55,envMapIntensity:.7}),f("soot_brick",{repeatX:1,repeatY:1,normalScale:1.5,envMapIntensity:.42,receiveCaustics:!1,isSubterranean:!0}),f("pool_marble",{repeatX:2,repeatY:2,normalScale:.95,roughness:.34,envMapIntensity:1.15,wetFloor:!0}),f("coffered_ceiling",{repeatX:1,repeatY:1,normalScale:1.45,envMapIntensity:.55}),f("opus_sectile",{repeatX:4,repeatY:4,normalScale:.95,roughness:.46,envMapIntensity:1.05,wetFloor:!0}),f("cedar_wood",{repeatX:1,repeatY:1,normalScale:1.1,envMapIntensity:.65,receiveCaustics:!1}),f("roman_bronze",{repeatX:1,repeatY:1,metalness:.88,roughness:.42,normalScale:.95,envMapIntensity:1.45}),f("terrain_grass",{name:"SomersetGrass",repeatX:1,repeatY:1,isTerrain:!0,receiveCaustics:!1,roughness:.94,normalScale:1.25,envMapIntensity:.48}),f("terrain_riverbank",{name:"SomersetRiverbank",repeatX:1,repeatY:1,isTerrain:!0,wetFloor:!0,receiveCaustics:!1,roughness:.85,normalScale:1.35,envMapIntensity:.65}),f("terrain_cobble",{name:"RomanCobbleRoad",repeatX:1,repeatY:1,isTerrain:!0,receiveCaustics:!1,roughness:.88,normalScale:1.4,envMapIntensity:.62}),f("foliage_bark_oak",{name:"TreeBarkOak",repeatX:1,repeatY:1,receiveCaustics:!1,roughness:.92,normalScale:1.4,envMapIntensity:.48}),f("foliage_bark_cypress",{name:"TreeBarkCypress",repeatX:1,repeatY:1,receiveCaustics:!1,roughness:.9,normalScale:1.35,envMapIntensity:.48}),g("foliage_oak_leaves.png","LeavesOak",13358256),g("foliage_cypress_leaves.png","LeavesCypress",12898482),g("foliage_willow_leaves.png","LeavesWillow",11977882),g("foliage_river_reeds.png","RiverReeds",12897960)]);a("Calibrating Bath honey-limestone, hollow-voussoir vaults & gilded bronze…");const Ne=Jt(new pt({color:15124648,map:j.map,normalMap:j.normalMap,normalScale:new Q(1.55,1.55),roughnessMap:j.roughnessMap,roughness:.92,envMapIntensity:.55}),this.lightingUniforms),B=Jt(new pt({name:"BathVaultPlaster",color:15459285,normalMap:v.normalMap,normalScale:new Q(.42,.42),roughnessMap:v.roughnessMap,roughness:.86,envMapIntensity:.62}),this.lightingUniforms),G=Jt(new pt({name:"BathGymSand",color:13940348,normalMap:p.normalMap,normalScale:new Q(.55,.55),roughnessMap:p.roughnessMap,roughness:.96,envMapIntensity:.36}),this.lightingUniforms,{receiveCaustics:!1}),re=Jt(new pt({color:15522232,map:D.map,normalMap:D.normalMap,normalScale:new Q(1.5,1.5),roughnessMap:D.roughnessMap,roughness:.86,envMapIntensity:.72}),this.lightingUniforms),ne=Jt(new pt({color:15778386,metalness:.94,roughness:.24,normalMap:V.normalMap,normalScale:new Q(.55,.55),envMapIntensity:1.85}),this.lightingUniforms,{receiveCaustics:!1}),ce=Jt(new pt({color:15720644,map:v.map,normalMap:v.normalMap,normalScale:new Q(1.15,1.15),roughnessMap:v.roughnessMap,roughness:.88,envMapIntensity:.7}),this.lightingUniforms),I=Jt(new pt({color:14995888,map:v.map,normalMap:v.normalMap,normalScale:new Q(1,1),roughness:.62,envMapIntensity:.68}),this.lightingUniforms),se=Jt(new pt({color:3880498,roughness:.48,metalness:.86,normalMap:V.normalMap,normalScale:new Q(.8,.8),envMapIntensity:1.35}),this.lightingUniforms,{receiveCaustics:!1}),$=Jt(new pt({color:16050902,map:v.map,normalMap:v.normalMap,normalScale:new Q(.45,.45),roughness:.28,metalness:.04,envMapIntensity:1.05}),this.lightingUniforms),we=Jt(new pt({color:12365978,map:m.map,normalMap:m.normalMap,normalScale:new Q(.5,.5),roughness:.14,metalness:.08,envMapIntensity:1.35}),this.lightingUniforms),ue=new pt({color:2887944,emissive:new ge(16732682),emissiveIntensity:4.5,roughness:.92});this.materials={bathLimestone:v,bathWeatheredStone:m,bathFlagstone:p,bathLead:w,bathOpusSigninum:M,bathSinterStone:x,bathGorgonPediment:R,bathHippocampMosaic:E,bathTerracottaRoof:C,bathCofferedVault:Ne,bathVaultPlaster:B,bathGymSand:G,bathCarvedFrieze:re,gildedGold:ne,travertine:L,travertineFine:ce,travertineMolding:I,pompeiiFresco:_,mosaicNeptune:b,mosaicGeometric:P,marbleFrieze:D,sootBrick:k,poolMarble:Y,wetMarble:we,cofferedCeiling:j,opusSectile:X,cedarWood:ie,antiqueBronze:V,forgedIron:se,polishedMarble:$,emberGlow:ue,terrainGrass:he,terrainRiverbank:xe,terrainCobble:be,barkOak:He,barkCypress:Je,leavesOak:J,leavesCypress:ae,leavesWillow:Ce,riverReeds:me};const ke=6;for(let pe=0;pe<i.length;pe+=ke){const A=i.slice(pe,pe+ke);await Promise.all(A.map(async S=>{try{const O=await this.gltfLoader.loadAsync(`./assets/models/${S}.glb`),q=S.startsWith("as_"),te=S==="as_somerset_town_valley",K=S.startsWith("tree_"),Te=q||K||S==="column_corinthian"||S==="arch_colonnade"||S==="statue_classical"||S==="brazier_iron"||S==="hypocaust_pilae";this.enhanceGltfMaterials(O.scene,S.startsWith("char_"),Te,te),this.gltfCache.set(S,O)}catch(O){console.warn(`[AssetBank] Failed to load ${S}.glb`,O)}a(`Loading 3D model: ${S.replace(/_/g," ")}…`)}))}}enhanceGltfMaterials(e,t,i=!1,n=!1){e.traverse(s=>{if(!(s instanceof Fe))return;s.castShadow=t||i,s.receiveShadow=!0;const a=s.material;if(!(a instanceof pt))return;const o=a.name||"",l=o.toLowerCase();if(s.userData.sourceMaterial=o,t){const c=l.includes("skin")||l.includes("face");l.includes("lorica")||l.includes("bronze")||l.includes("gold")||l.includes("steel")||l.includes("helmet")||l.includes("greave")?a.envMapIntensity=1.55:c?(a.roughness=Math.min(.62,Math.max(.42,a.roughness)),a.envMapIntensity=.68):a.envMapIntensity=.58,Jt(a,this.lightingUniforms,{isCharacter:!0,isSkin:c,receiveCaustics:!0});return}l.includes("somersetgrass")?(s.material=this.materials.terrainGrass,n&&(s.castShadow=!1)):l.includes("somersetriverbank")?(s.material=this.materials.terrainRiverbank,n&&(s.castShadow=!1)):l.includes("romancobbleroad")?(s.material=this.materials.terrainCobble,n&&(s.castShadow=!1)):l.includes("treebarkoak")?s.material=this.materials.barkOak:l.includes("treebarkcypress")?s.material=this.materials.barkCypress:l.includes("leavesoak")?s.material=this.materials.leavesOak:l.includes("leavescypress")?s.material=this.materials.leavesCypress:l.includes("leaveswillow")?s.material=this.materials.leavesWillow:l.includes("riverreeds")?s.material=this.materials.riverReeds:l.includes("bathlimestone")?s.material=this.materials.bathLimestone:l.includes("bathweatheredstone")?s.material=this.materials.bathWeatheredStone:l.includes("bathflagstone")?s.material=this.materials.bathFlagstone:l.includes("bathmendiplead")?s.material=this.materials.bathLead:l.includes("bathopussigninum")?s.material=this.materials.bathOpusSigninum:l.includes("bathsinterstone")?s.material=this.materials.bathSinterStone:l.includes("bathcofferedvault")?s.material=this.materials.bathCofferedVault:l.includes("bathvaultplaster")?s.material=this.materials.bathVaultPlaster:l.includes("bathgymsand")?s.material=this.materials.bathGymSand:l.includes("bathterracottaroof")?s.material=this.materials.bathTerracottaRoof:l.includes("bathgorgonpediment")?s.material=this.materials.bathGorgonPediment:l.includes("bathhippocampmosaic")?s.material=this.materials.bathHippocampMosaic:l.includes("bathcarvedfrieze")?s.material=this.materials.bathCarvedFrieze:l.includes("bathsootbrick")||l.includes("sootbrick")?s.material=this.materials.sootBrick:l.includes("gildedgold")?s.material=this.materials.gildedGold:l.includes("bathcedarwood")||l.includes("cedar")?s.material=this.materials.cedarWood:l.includes("travertine")||l.includes("carvedmarble")?s.material=this.materials.travertineFine:l.includes("polishedmarble")?s.material=this.materials.polishedMarble:l.includes("antiquebronze")?s.material=this.materials.antiqueBronze:l.includes("forgediron")?s.material=this.materials.forgedIron:l.includes("ember")?s.material=this.materials.emberGlow:(l.includes("steel")||l.includes("gold"))&&(a.envMapIntensity=1.55)})}cloneModel(e){const t=this.gltfCache.get(e);if(!t){const i=new bt,n=new Fe(new Mn(.5,.5,.5),new pt({color:13404228}));return i.add(n),i}return t.scene.clone(!0)}cloneCharacter(e){const t=this.gltfCache.get(e);if(!t){const n=new bt,s=new Fe(new ml(.24,1.15,6,12),new pt({color:14470064}));return s.position.y=.85,n.add(s),{scene:n,animations:[]}}const i=n_(t.scene);return i.traverse(n=>{n instanceof Fe&&(n.castShadow=!0,n.receiveShadow=!0,n.frustumCulled=!1)}),{scene:i,animations:t.animations.map(n=>n.clone())}}makeTiledMaterial(e,t,i){const n=e.clone();return n.onBeforeCompile=e.onBeforeCompile,n.customProgramCacheKey=e.customProgramCacheKey,e.map&&(n.map=e.map.clone(),n.map.repeat.set(t,i),n.map.needsUpdate=!0),e.normalMap&&(n.normalMap=e.normalMap.clone(),n.normalMap.repeat.set(t,i),n.normalMap.needsUpdate=!0),e.roughnessMap&&(n.roughnessMap=e.roughnessMap.clone(),n.roughnessMap.repeat.set(t,i),n.roughnessMap.needsUpdate=!0),n}}class u_{ctx=null;masterGain=null;reverbNode=null;noiseBuffer=null;waterGain=null;furnaceGain=null;steamGain=null;crowdGain=null;tensionGain=null;tensionOsc=null;unlocked=!1;muted=!1;heartbeatTimer=0;unlock(){if(this.unlocked){this.ctx&&this.ctx.state==="suspended"&&this.ctx.resume().catch(()=>{});return}try{const e=window.AudioContext||window.webkitAudioContext;if(!e)return;this.ctx=new e,this.masterGain=this.ctx.createGain(),this.masterGain.gain.value=.55,this.masterGain.connect(this.ctx.destination),this.noiseBuffer=this.createNoiseBuffer(3),this.reverbNode=this.createMarbleReverb(1.8);const t=this.ctx.createGain();t.gain.value=.28,this.reverbNode.connect(t),t.connect(this.masterGain),this.initAmbientLoops(),this.unlocked=!0}catch{}}setMuted(e){this.muted=e,this.masterGain&&this.ctx&&this.masterGain.gain.setTargetAtTime(e?0:.55,this.ctx.currentTime,.08)}createNoiseBuffer(e){const t=this.ctx,i=Math.floor(t.sampleRate*e),n=t.createBuffer(1,i,t.sampleRate),s=n.getChannelData(0);let a=0;for(let o=0;o<i;o++){const l=Math.random()*2-1;a=(a+.04*l)/1.04,s[o]=l*.45+a*2.2}return n}createMarbleReverb(e){const t=this.ctx,i=Math.floor(t.sampleRate*e),n=t.createBuffer(2,i,t.sampleRate);for(let a=0;a<2;a++){const o=n.getChannelData(a);for(let l=0;l<i;l++){const c=l/i;o[l]=(Math.random()*2-1)*Math.pow(1-c,2.4)*.5}}const s=t.createConvolver();return s.buffer=n,s}makeLoopFilter(e,t,i){const n=this.ctx,s=n.createBufferSource();s.buffer=this.noiseBuffer,s.loop=!0;const a=n.createBiquadFilter();a.type=i,a.frequency.value=e,a.Q.value=t;const o=n.createGain();return o.gain.value=1e-4,s.connect(a),a.connect(o),o.connect(this.masterGain),this.reverbNode&&o.connect(this.reverbNode),s.start(),o}initAmbientLoops(){const e=this.ctx;this.waterGain=this.makeLoopFilter(820,.9,"bandpass"),this.furnaceGain=this.makeLoopFilter(155,.8,"lowpass"),this.steamGain=this.makeLoopFilter(2600,.7,"bandpass"),this.crowdGain=this.makeLoopFilter(420,2.1,"bandpass"),this.tensionOsc=e.createOscillator(),this.tensionOsc.type="sawtooth",this.tensionOsc.frequency.value=55;const t=e.createBiquadFilter();t.type="lowpass",t.frequency.value=180,this.tensionGain=e.createGain(),this.tensionGain.gain.value=1e-4,this.tensionOsc.connect(t),t.connect(this.tensionGain),this.tensionGain.connect(this.masterGain),this.tensionOsc.start()}updateAmbience(e,t,i,n,s,a){if(!this.unlocked||!this.ctx||this.muted)return;const o=this.ctx.currentTime,l={sacred_spring:.22,frigidarium:.17,atrium:.15,tepidarium:.1,east_womens:.09,caldarium:.08,south_gym:.05,temple_precinct:.04,north_plaza:.03,praefurnium:.02,tunnel:.02},c={praefurnium:.36,tunnel:.14,caldarium:.11,east_womens:.1,atrium:.015,sacred_spring:.015,temple_precinct:.015,south_gym:.015,frigidarium:.015,tepidarium:.015,north_plaza:.008},h={sacred_spring:.14,caldarium:.22,east_womens:.17,atrium:.045,tepidarium:.04,south_gym:.012,frigidarium:.008,temple_precinct:.008,praefurnium:.008,tunnel:.008,north_plaza:.006},d=l[t],u=c[t]*(.25+i*.95),f=t==="sacred_spring"?h.sacred_spring:h[t]*Math.max(.15,n),g=t==="praefurnium"||t==="tunnel"?.01:t==="north_plaza"?Math.min(.15,s*.024):Math.min(t==="south_gym"?.13:.14,s*.022),v=a*.13;this.waterGain?.gain.setTargetAtTime(d,o,.3),this.furnaceGain?.gain.setTargetAtTime(u,o,.3),this.steamGain?.gain.setTargetAtTime(f,o,.3),this.crowdGain?.gain.setTargetAtTime(g,o,.4),this.tensionGain?.gain.setTargetAtTime(v,o,.25),a>.35&&(this.heartbeatTimer-=e,this.heartbeatTimer<=0&&(this.heartbeatTimer=Math.max(.45,1.05-a*.55),this.playHeartbeat(a*.45)))}playHeartbeat(e){if(!this.ctx||!this.masterGain)return;const t=this.ctx.currentTime;for(const i of[0,.16]){const n=this.ctx.createOscillator(),s=this.ctx.createGain();n.type="sine",n.frequency.setValueAtTime(i===0?58:48,t+i),n.frequency.exponentialRampToValueAtTime(28,t+i+.14),s.gain.setValueAtTime(.001,t+i),s.gain.linearRampToValueAtTime(e,t+i+.02),s.gain.exponentialRampToValueAtTime(.001,t+i+.16),n.connect(s),s.connect(this.masterGain),n.start(t+i),n.stop(t+i+.18)}}playFootstep(e,t){if(!this.unlocked||!this.ctx||!this.masterGain||!this.noiseBuffer||this.muted)return;const i=this.ctx.currentTime,n=t?.06:.16,s=this.ctx.createBufferSource();s.buffer=this.noiseBuffer;const a=this.ctx.createBiquadFilter();a.type="bandpass",a.frequency.value=e==="water"?980:e==="marble"?1450:520,a.Q.value=e==="water"?.9:2.2;const o=this.ctx.createGain();o.gain.setValueAtTime(n,i),o.gain.exponentialRampToValueAtTime(.001,i+(e==="water"?.22:.09)),s.connect(a),a.connect(o),o.connect(this.masterGain),e==="marble"&&this.reverbNode&&o.connect(this.reverbNode),s.start(i,Math.random()*2,.24)}playTone(e,t,i,n="triangle",s=.2,a=!0){if(!this.unlocked||!this.ctx||!this.masterGain||this.muted)return;const o=this.ctx.currentTime,l=this.ctx.createOscillator(),c=this.ctx.createGain();l.type=n,l.frequency.setValueAtTime(e,o),l.frequency.exponentialRampToValueAtTime(Math.max(20,t),o+i),c.gain.setValueAtTime(.001,o),c.gain.linearRampToValueAtTime(s,o+.015),c.gain.exponentialRampToValueAtTime(.001,o+i),l.connect(c),c.connect(this.masterGain),a&&this.reverbNode&&c.connect(this.reverbNode),l.start(o),l.stop(o+i+.02)}playNoiseBurst(e,t,i=.22,n="bandpass"){if(!this.unlocked||!this.ctx||!this.masterGain||!this.noiseBuffer||this.muted)return;const s=this.ctx.currentTime,a=this.ctx.createBufferSource();a.buffer=this.noiseBuffer;const o=this.ctx.createBiquadFilter();o.type=n,o.frequency.value=e;const l=this.ctx.createGain();l.gain.setValueAtTime(i,s),l.gain.exponentialRampToValueAtTime(.001,s+t),a.connect(o),o.connect(l),l.connect(this.masterGain),this.reverbNode&&l.connect(this.reverbNode),a.start(s,Math.random()*1.5,t+.05)}playCoin(){this.playTone(1760,2140,.16,"sine",.14),setTimeout(()=>this.playTone(2340,2680,.22,"sine",.12),65)}playSkillUp(){this.playTone(440,440,.22,"triangle",.16),setTimeout(()=>this.playTone(554,554,.24,"triangle",.16),110),setTimeout(()=>this.playTone(659,660,.45,"triangle",.2),220)}playDoor(e=!1){this.playTone(e?115:180,e?62:110,.24,"sawtooth",.16),this.playNoiseBurst(380,.22,.14,"lowpass")}playBarLatch(){this.playTone(130,58,.18,"square",.2),this.playNoiseBurst(720,.12,.22,"bandpass")}playStab(){this.playNoiseBurst(2400,.14,.28,"highpass"),this.playTone(185,52,.22,"sawtooth",.26,!1)}playDrownBubble(){this.playTone(260+Math.random()*140,520+Math.random()*180,.14,"sine",.15),this.playNoiseBurst(680,.18,.15)}playFurnaceWhoosh(){this.playNoiseBurst(240,.85,.36,"lowpass"),this.playTone(95,42,.65,"sawtooth",.22)}playScrubStroke(){this.playNoiseBurst(1600+Math.random()*500,.12,.13)}playWatchHorn(){this.playTone(220,215,.7,"sawtooth",.24),setTimeout(()=>this.playTone(293,286,.9,"sawtooth",.26),340)}playWitnessScream(){this.playTone(620,920,.26,"sawtooth",.2),setTimeout(()=>this.playTone(860,440,.34,"sawtooth",.18),160)}playPoisonPour(){this.playTone(540,740,.2,"sine",.12),this.playNoiseBurst(1900,.16,.08)}playMalletHit(){this.playTone(210,88,.12,"triangle",.22),this.playNoiseBurst(1100,.08,.18)}}const Ml="thermae_imperium_save_v1";function ks(){return{version:1,day:1,denarii:120,reputation:55,hemlockDoses:2,skills:{craft:0,hospitality:0,subterfuge:0},upgrades:{aqueductFilter:0,furnaceBellows:0,oilAlcoves:0,latchReinforce:0,servusCount:0},crassusOutcome:"pending",totalKills:0,totalCleanKills:0,totalGuestsServed:0,activeContract:null,servusOrders:["atrium","tepidarium"],graphicsQuality:"high"}}function Dr(r){try{localStorage.setItem(Ml,JSON.stringify(r))}catch{}}function ch(){try{const r=localStorage.getItem(Ml);if(!r)return null;const e=JSON.parse(r);if(typeof e.day!="number"||typeof e.denarii!="number")return null;const t=ks();return{...t,...e,skills:{...t.skills,...e.skills||{}},upgrades:{...t.upgrades,...e.upgrades||{}}}}catch{return null}}function d_(){try{localStorage.removeItem(Ml)}catch{}}function f_(r){const e=new Blob([JSON.stringify(r,null,2)],{type:"application/json"}),t=URL.createObjectURL(e),i=document.createElement("a");i.href=t,i.download=`thermae_imperium_day_${r.day}.json`,i.click(),setTimeout(()=>URL.revokeObjectURL(t),1e3)}function p_(r){try{const e=JSON.parse(r);if(typeof e.day!="number"||typeof e.denarii!="number")return null;const t=ks();return{...t,...e,skills:{...t.skills,...e.skills||{}},upgrades:{...t.upgrades,...e.upgrades||{}}}}catch{return null}}const Wt=3.35,Ue=1.15,ii=.45,Re=.65,hh=.55,z=0,cs=-.76,dt=-1.3,Xt=-1.52,hs=-2,m_={atrium:{minX:-16.8,maxX:16.8,minZ:-13.6,maxZ:13.6,yMin:-1.6,yMax:18,label:"The Great Bath Basilica Hall (Datum Z = 0.00m)"},sacred_spring:{minX:-33.7,maxX:-12.3,minZ:-24.6,maxZ:-6.3,yMin:-1.6,yMax:15,label:"Sacred Spring Reservoir (46°C · Priests/Windows Only) & Viewing Passage"},temple_precinct:{minX:-56,maxX:-12.3,minZ:-56,maxZ:-24.6,yMin:.5,yMax:17.5,label:"Temple Sanctuary of Sulis Minerva (+1.15m · Sealed Temenos)"},north_plaza:{minX:-12.3,maxX:45,minZ:-56,maxZ:-13.2,yMin:-.5,yMax:15,label:"NE Tholos Civic Plaza & East Street Approach"},south_gym:{minX:-28.1,maxX:45,minZ:6.3,maxZ:29,yMin:-1,yMax:12,label:"South Vestibule, Forecourt, Latrines (-0.76m) & Outdoor Roman Gym"},frigidarium:{minX:-28.1,maxX:-16.8,minZ:-6.3,maxZ:6.3,yMin:-1.6,yMax:14,label:"Men's Circular Bath (Frigidarium · 15°C)"},caldarium:{minX:-52,maxX:-28.1,minZ:-6.3,maxZ:16.8,yMin:-1.5,yMax:14,label:"Men's West Heated Suite (+0.65m Hypocausts) & Far-West Bath"},tepidarium:{minX:16.8,maxX:27.9,minZ:-13.6,maxZ:13.6,yMin:-1.6,yMax:14.5,label:"Women's Wing — East / Lucas Bath & Twin Domed Plunges"},east_womens:{minX:27.9,maxX:40.7,minZ:-13.2,maxZ:22.5,yMin:-1.2,yMax:14,label:"Women's East Heated Suite (Rooms D -> E -> F, +0.65m) & SE Entrance Hall"},praefurnium:{minX:-50.5,maxX:38.5,minZ:-16.5,maxZ:15.4,yMin:-2.4,yMax:-.6,label:"Staff-Only Exterior Sunken Furnaces (S1 NE -1.52m · S2 SW -1.30m)"}},nn=[{id:"impluvium",roomId:"atrium",name:"The Great Bath (45 Mendip Lead Sheets · 38°C)",minX:-11.8,maxX:11.8,minZ:-5.4,maxZ:5.4,floorY:-1.5,waterY:-.18,stepSide:"all",targetTemp:38,deepEnoughToDrown:!0,waterStyle:"great_bath_emerald"},{id:"frigidarium",roomId:"frigidarium",name:"Circular Cold Plunge (15°C · 1.45m)",minX:-26.7,maxX:-18.2,minZ:-4.25,maxZ:4.25,floorY:-1.45,waterY:-.16,stepSide:"east",targetTemp:15,deepEnoughToDrown:!0,circle:{cx:-22.45,cz:0,radius:4.25},waterStyle:"circular_aqua"},{id:"tepidarium",roomId:"tepidarium",name:"The Lucas Bath (East Warm Pool · 34°C)",minX:19.6,maxX:25.1,minZ:-5.5,maxZ:5.5,floorY:-1.15,waterY:-.16,stepSide:"west",targetTemp:34,deepEnoughToDrown:!1,waterStyle:"lucas_warm"},{id:"caldarium_west",roomId:"caldarium",name:"Men's Oblong Hot Immersion Bath (43°C)",minX:-36.5,maxX:-29.6,minZ:-5,maxZ:-1.2,floorY:Re-1.05,waterY:Re-.16,stepSide:"south",targetTemp:43,deepEnoughToDrown:!0,waterStyle:"caldarium_steam"},{id:"caldarium_east",roomId:"caldarium",name:"Men's Far-West Rectangular Bath (40°C)",minX:-50.8,maxX:-46.1,minZ:-3.1,maxZ:5.6,floorY:-1.15,waterY:-.16,stepSide:"east",targetTemp:40,deepEnoughToDrown:!0,waterStyle:"caldarium_steam"},{id:"east_womens_north",roomId:"tepidarium",name:`Women's Lucas North & South Domed Plunges (5'-0" Deep)`,minX:19.4,maxX:25.3,minZ:-13.4,maxZ:-10.5,floorY:-1.52,waterY:-.16,stepSide:"south",targetTemp:36,deepEnoughToDrown:!0,circle:{cx:22.35,cz:-10.5,radius:2.95},waterStyle:"lucas_warm"},{id:"east_womens_south",roomId:"east_womens",name:"Women's East Caldarium Twin Hot Plunges (43°C)",minX:28.25,maxX:32.15,minZ:-11.75,maxZ:-7.85,floorY:Re-1.05,waterY:Re-.15,stepSide:"south",targetTemp:43,deepEnoughToDrown:!0,circle:{cx:30.2,cz:-9.8,radius:1.95},waterStyle:"caldarium_steam"}],g_=[{id:"door_entrance",label:"Temple Precinct East Sanctuary Gate (T1)",x:-12.3,y:Ue,z:-38,rotY:Math.PI/2,width:3.8,isServiceDoor:!1,barrable:!1,isEntranceGate:!0,accessRule:"public"},{id:"door_spring_priest",label:"Sacred Spring Ceremonial North Door (P1 · Priests Only)",x:-23.1,y:Ue,z:-24.6,rotY:0,width:1.75,isServiceDoor:!0,barrable:!1,accessRule:"priests_only"},{id:"door_caldarium",label:"Men's West Heated Suite Steam Door (D7)",x:-28.1,y:z,z:4.85,rotY:Math.PI/2,width:1.85,isServiceDoor:!1,barrable:!0,accessRule:"public"},{id:"door_womens_caldarium",label:"Women's East Caldarium Steam Door (D18: Room E -> F)",x:34.4,y:Re,z:-.4,rotY:0,width:2.2,isServiceDoor:!1,barrable:!0,accessRule:"public"},{id:"door_staff_ne_furnace",label:"NE East Furnace Stoking Yard Door (S1 · Staff Only)",x:34.2,y:Xt,z:-13.2,rotY:0,width:2.2,isServiceDoor:!0,barrable:!1,accessRule:"staff_only"},{id:"door_staff_sw_furnace",label:"SW West Furnace Stoking Yard Door (S2 · Staff Only)",x:-50.5,y:dt,z:11.2,rotY:Math.PI/2,width:2.2,isServiceDoor:!0,barrable:!1,accessRule:"staff_only"}],Dt={minX:-3.2,maxX:3.2,minZ:-13.1,maxZ:-10.5,topY:.24},Ru=[{roomId:"atrium",minX:-16.4,maxX:16.4,minZ:-10.1,maxZ:10.1,baseY:z},{roomId:"atrium",minX:-3.4,maxX:3.4,minZ:-13.2,maxZ:-9.8,baseY:z},{roomId:"atrium",minX:-3.4,maxX:3.4,minZ:9.8,maxZ:13.2,baseY:z},{roomId:"atrium",minX:-13.3,maxX:-8.3,minZ:-13,maxZ:-9.8,baseY:z},{roomId:"atrium",minX:8.3,maxX:13.3,minZ:-13,maxZ:-9.8,baseY:z},{roomId:"atrium",minX:-13.3,maxX:-8.3,minZ:9.8,maxZ:13,baseY:z},{roomId:"atrium",minX:8.3,maxX:13.3,minZ:9.8,maxZ:13,baseY:z},{roomId:"sacred_spring",minX:-17.5,maxX:-16.1,minZ:-9.6,maxZ:-6.8,baseY:z},{roomId:"south_gym",minX:-17.5,maxX:-16.1,minZ:6.8,maxZ:9.6,baseY:z},{roomId:"tepidarium",minX:16.1,maxX:17.5,minZ:-9.6,maxZ:-6.8,baseY:z},{roomId:"tepidarium",minX:16.1,maxX:17.5,minZ:6.8,maxZ:9.6,baseY:z},{roomId:"sacred_spring",minX:-27.7,maxX:-16.5,minZ:-10.1,maxZ:-6.7,baseY:z},{roomId:"sacred_spring",minX:-24,maxX:-22.2,minZ:-25.1,maxZ:-24.1,baseY:Ue,access:"priest_threshold"},{roomId:"sacred_spring",minX:-24.6,maxX:-21.6,minZ:-24.3,maxZ:-23.3,baseY:Ue,access:"priest_threshold"},{roomId:"temple_precinct",minX:-28.6,maxX:-12.6,minZ:-51.4,maxZ:-25,baseY:Ue},{roomId:"temple_precinct",minX:-55.2,maxX:-12.6,minZ:-55.2,maxZ:-44.2,baseY:Ue},{roomId:"temple_precinct",minX:-55.2,maxX:-28,minZ:-31.8,maxZ:-25,baseY:Ue},{roomId:"temple_precinct",minX:-55.2,maxX:-45.2,minZ:-55.2,maxZ:-25,baseY:Ue},{roomId:"temple_precinct",minX:-32.1,maxX:-28.4,minZ:-42.4,maxZ:-33.6,baseY:Ue,ramp:{axis:"x",fromCoord:-28.5,toCoord:-32,fromY:Ue,toY:Wt}},{roomId:"temple_precinct",minX:-35,maxX:-31.9,minZ:-42.8,maxZ:-33.2,baseY:Wt},{roomId:"temple_precinct",minX:-36.5,maxX:-34.6,minZ:-39.2,maxZ:-36.8,baseY:Wt,access:"priest_threshold"},{roomId:"temple_precinct",minX:-13,maxX:-11.6,minZ:-40,maxZ:-36,baseY:Ue},{roomId:"north_plaza",minX:-12,maxX:15.8,minZ:-54.5,maxZ:-18.4,baseY:Ue},{roomId:"north_plaza",minX:15.5,maxX:17.8,minZ:-54.5,maxZ:-18.4,baseY:Ue,ramp:{axis:"x",fromCoord:15.6,toCoord:17.7,fromY:Ue,toY:ii}},{roomId:"north_plaza",minX:17.6,maxX:44.5,minZ:-54.5,maxZ:-18.4,baseY:ii},{roomId:"north_plaza",minX:41,maxX:44.6,minZ:-18.6,maxZ:-12,baseY:ii,ramp:{axis:"z",fromCoord:-18.5,toCoord:-12.2,fromY:ii,toY:z}},{roomId:"south_gym",minX:41,maxX:44.6,minZ:-12.4,maxZ:28.5,baseY:z},{roomId:"south_gym",minX:-53.8,maxX:44.6,minZ:23.6,maxZ:28.5,baseY:z},{roomId:"south_gym",minX:-53.8,maxX:-50.8,minZ:8.5,maxZ:24,baseY:z},{roomId:"frigidarium",minX:-27.7,maxX:-17.2,minZ:-5.9,maxZ:5.9,baseY:z},{roomId:"frigidarium",minX:-27.2,maxX:-24.2,minZ:5.7,maxZ:6.9,baseY:z},{roomId:"frigidarium",minX:-20.5,maxX:-17.6,minZ:5.7,maxZ:6.9,baseY:z},{roomId:"south_gym",minX:-27.7,maxX:-17.2,minZ:6.7,maxZ:10.1,baseY:z},{roomId:"south_gym",minX:-24.6,maxX:-22,minZ:9.9,maxZ:11.1,baseY:z},{roomId:"south_gym",minX:-27.7,maxX:-19.9,minZ:10.9,maxZ:23,baseY:z},{roomId:"south_gym",minX:-25.4,maxX:-22.2,minZ:22.8,maxZ:24,baseY:z},{roomId:"south_gym",minX:-18.8,maxX:-16.6,minZ:9.9,maxZ:11.1,baseY:z},{roomId:"south_gym",minX:-19.1,maxX:-14.1,minZ:10.9,maxZ:16.8,baseY:z},{roomId:"south_gym",minX:-18.2,maxX:-15.6,minZ:16.5,maxZ:18.2,baseY:z,ramp:{axis:"z",fromCoord:16.6,toCoord:18.1,fromY:z,toY:cs}},{roomId:"south_gym",minX:-19.1,maxX:-14.1,minZ:18,maxZ:23,baseY:cs},{roomId:"south_gym",minX:-14.3,maxX:-13.1,minZ:13.8,maxZ:16.4,baseY:z},{roomId:"south_gym",minX:-13.5,maxX:31.6,minZ:13.8,maxZ:22.1,baseY:z},{roomId:"south_gym",minX:31.4,maxX:32.6,minZ:15,maxZ:17.8,baseY:z},{roomId:"caldarium",minX:-29.2,maxX:-27.4,minZ:3.9,maxZ:5.8,baseY:z,ramp:{axis:"x",fromCoord:-27.5,toCoord:-29.1,fromY:z,toY:Re}},{roomId:"caldarium",minX:-37.6,maxX:-28.5,minZ:.5,maxZ:5.9,baseY:Re},{roomId:"caldarium",minX:-33.2,maxX:-31,minZ:-.5,maxZ:.7,baseY:Re},{roomId:"caldarium",minX:-37.6,maxX:-28.5,minZ:-5.9,maxZ:-.3,baseY:Re},{roomId:"caldarium",minX:-29.2,maxX:-27.4,minZ:7.2,maxZ:9.2,baseY:z,ramp:{axis:"x",fromCoord:-27.5,toCoord:-29.1,fromY:z,toY:Re}},{roomId:"caldarium",minX:-34.2,maxX:-32.2,minZ:5.7,maxZ:6.9,baseY:Re},{roomId:"caldarium",minX:-37.6,maxX:-28.5,minZ:6.7,maxZ:10.5,baseY:Re},{roomId:"caldarium",minX:-37.8,maxX:-32.6,minZ:10.3,maxZ:16.2,baseY:Re},{roomId:"caldarium",minX:-39,maxX:-37.3,minZ:.4,maxZ:2.4,baseY:Re,ramp:{axis:"x",fromCoord:-37.4,toCoord:-38.9,fromY:Re,toY:z}},{roomId:"caldarium",minX:-44.5,maxX:-38.4,minZ:0,maxZ:5.9,baseY:z},{roomId:"caldarium",minX:-45.6,maxX:-44.3,minZ:3.4,maxZ:5.6,baseY:z},{roomId:"caldarium",minX:-51.6,maxX:-45.3,minZ:-3.9,maxZ:6.4,baseY:z},{roomId:"caldarium",minX:-43,maxX:-40.8,minZ:5.7,maxZ:7.3,baseY:z,ramp:{axis:"z",fromCoord:5.8,toCoord:7.2,fromY:z,toY:Re}},{roomId:"caldarium",minX:-44.5,maxX:-38.4,minZ:6.7,maxZ:15,baseY:Re},{roomId:"caldarium",minX:-38.7,maxX:-37.3,minZ:7.6,maxZ:9.8,baseY:Re},{roomId:"tepidarium",minX:17.2,maxX:27.5,minZ:-10.1,maxZ:10.1,baseY:z},{roomId:"tepidarium",minX:19.5,maxX:25.2,minZ:-13.3,maxZ:-9.8,baseY:z},{roomId:"tepidarium",minX:19.5,maxX:25.2,minZ:9.8,maxZ:13.3,baseY:z},{roomId:"east_womens",minX:27.3,maxX:28.6,minZ:7.2,maxZ:9.6,baseY:z},{roomId:"east_womens",minX:28.3,maxX:40.3,minZ:6.9,maxZ:11.1,baseY:z},{roomId:"east_womens",minX:34.2,maxX:36.8,minZ:10.9,maxZ:12.1,baseY:z},{roomId:"east_womens",minX:32.4,maxX:40.3,minZ:11.9,maxZ:22.1,baseY:z},{roomId:"east_womens",minX:34.8,maxX:38,minZ:21.9,maxZ:23.8,baseY:z},{roomId:"east_womens",minX:31.2,maxX:33.6,minZ:5.5,maxZ:7.1,baseY:z,ramp:{axis:"z",fromCoord:7,toCoord:5.6,fromY:z,toY:Re}},{roomId:"east_womens",minX:28.3,maxX:40.3,minZ:0,maxZ:6.1,baseY:Re},{roomId:"east_womens",minX:33.2,maxX:35.6,minZ:-1,maxZ:.2,baseY:Re},{roomId:"east_womens",minX:28.3,maxX:40.3,minZ:-7.4,maxZ:-.8,baseY:Re},{roomId:"east_womens",minX:28.4,maxX:32,minZ:-11.6,maxZ:-7.2,baseY:Re},{roomId:"east_womens",minX:36.6,maxX:40.2,minZ:-11.6,maxZ:-7.2,baseY:Re},{roomId:"praefurnium",minX:-53.2,maxX:-50.2,minZ:10,maxZ:12.4,baseY:z,access:"staff_only",ramp:{axis:"x",fromCoord:-53.1,toCoord:-50.3,fromY:z,toY:dt}},{roomId:"praefurnium",minX:-50.3,maxX:-45.3,minZ:7.9,maxZ:15,baseY:dt,access:"staff_only"},{roomId:"praefurnium",minX:38.2,maxX:41.8,minZ:-15.6,maxZ:-13.4,baseY:ii,access:"staff_only",ramp:{axis:"x",fromCoord:41.7,toCoord:38.3,fromY:ii,toY:Xt}},{roomId:"praefurnium",minX:28.5,maxX:38.5,minZ:-15.8,maxZ:-13,baseY:Xt,access:"staff_only"},{roomId:"praefurnium",minX:32.8,maxX:35.8,minZ:-13.4,maxZ:-8.3,baseY:Xt,access:"staff_only"},{roomId:"tunnel",minX:33,maxX:35.4,minZ:-17.5,maxZ:-15.4,baseY:Xt,access:"staff_only",ramp:{axis:"z",fromCoord:-15.5,toCoord:-17,fromY:Xt,toY:hs}},{roomId:"tunnel",minX:-12.2,maxX:35.6,minZ:-17.65,maxZ:-16.35,baseY:hs,access:"staff_only"}],v_=[[-12.2,-5.85],[-7.32,-5.85],[-2.44,-5.85],[2.44,-5.85],[7.32,-5.85],[12.2,-5.85],[-12.2,5.85],[-7.32,5.85],[-2.44,5.85],[2.44,5.85],[7.32,5.85],[12.2,5.85],[-22,-38],[9.5,-32]],Ps=[{id:"alcove_oil_1",x:38.8,z:1.5,y:Re,rotY:-Math.PI/2,benchX:37.6,benchZ:1.5},{id:"alcove_oil_2",x:38.8,z:4.8,y:Re,rotY:-Math.PI/2,benchX:37.6,benchZ:4.8},{id:"alcove_oil_3",x:-36,z:3.8,y:Re,rotY:Math.PI/2,benchX:-34.8,benchZ:3.8}],x_=[{index:0,x:-2,z:-12.5,rotY:0},{index:1,x:29.4,z:9.2,rotY:Math.PI/2},{index:2,x:39.2,z:9.2,rotY:-Math.PI/2}];function wl(r,e,t){return r.circle?Math.hypot(e-r.circle.cx,t-r.circle.cz)<=r.circle.radius:e>=r.minX&&e<=r.maxX&&t>=r.minZ&&t<=r.maxZ}function Iu(r,e,t){let i=r.baseY;if(r.ramp){const n=r.ramp,s=n.axis==="z"?t:e,a=Math.min(1,Math.max(0,(s-n.fromCoord)/(n.toCoord-n.fromCoord)));i=n.fromY+(n.toY-n.fromY)*a}if(r.roomId==="atrium"&&i>-.4&&i<.4&&e>=Dt.minX&&e<=Dt.maxX&&t>=Dt.minZ&&t<=Dt.maxZ)return Dt.topY;if(r.roomId!=="praefurnium"&&r.roomId!=="tunnel"&&r.roomId!=="temple_precinct"&&r.roomId!=="north_plaza")for(const n of nn){if(!wl(n,e,t))continue;const s=n.roomId==="caldarium"&&n.id==="caldarium_west"||n.roomId==="east_womens"?Re:z,a=s-n.floorY;if(n.circle){const c=Math.hypot(e-n.circle.cx,t-n.circle.cz),h=n.circle.radius-c,u=Math.min(1,Math.max(.22,h/1.05));return s-a*u}if(n.stepSide==="all"){const c=Math.min(e-n.minX,n.maxX-e,t-n.minZ,n.maxZ-t),d=Math.min(1,Math.max(.18,c/1.35));return s-a*d}const o=.95;let l=1;return n.stepSide==="south"&&t>n.maxZ-o?l=Math.max(.25,(n.maxZ-t)/o):n.stepSide==="north"&&t<n.minZ+o?l=Math.max(.25,(t-n.minZ)/o):n.stepSide==="east"&&e>n.maxX-o?l=Math.max(.25,(n.maxX-e)/o):n.stepSide==="west"&&e<n.minX+o&&(l=Math.max(.25,(e-n.minX)/o)),s-a*l}return i}function qo(r,e,t){let i=t,n="atrium",s=1/0,a=!1;for(const o of Ru)if(r>=o.minX&&r<=o.maxX&&e>=o.minZ&&e<=o.maxZ){const l=Iu(o,r,e),c=Math.abs(l-t);c<1.35&&c<s&&(s=c,i=l,n=o.roomId,a=!0)}return{valid:a,y:i,roomId:n}}function _i(r,e,t){return e<-1.65&&t>=-18&&t<=-16&&r>=-13&&r<=36.5?"tunnel":e<-.9&&(r>=27.5&&r<=42&&t>=-16.5&&t<=-7.7||r>=-53.5&&r<=-44.9&&t>=7.5&&t<=15.5)?"praefurnium":t<=-24.6&&r<=-12.3?"temple_precinct":t<=-16.8&&r>-12.3?"north_plaza":t>=-24.6&&t<=-6.3&&r>=-33.7&&r<=-12.3?"sacred_spring":r>=-16.8&&r<=16.8&&t>=-13.6&&t<=13.6?"atrium":r>=-28.1&&r<-16.8&&t>=-6.3&&t<=6.3?"frigidarium":r<-28.1&&t>-7&&t<=17.5?"caldarium":r>16.8&&r<=27.9&&t>=-13.6&&t<=13.6?"tepidarium":r>27.9&&r<=40.7&&t>=-13.2&&t<=22.5?"east_womens":t>=6.3||r>40.7?"south_gym":"atrium"}function __(r,e,t){if(e<-1.6)return null;for(const i of nn)if(wl(i,r,t))return i;return null}function y_(r){const e=new Uo(r);e.compileEquirectangularShader();const t=new iu,i=[],n=[],s=new sa(32,48,32);i.push(s);const a=new gt({side:Ft,uniforms:{uSunDir:{value:new y(.42,.8,.36).normalize()}},vertexShader:`
      varying vec3 vDir;
      void main() {
        vDir = normalize(position);
        gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
      }
    `,fragmentShader:`
      uniform vec3 uSunDir;
      varying vec3 vDir;

      float iblHash(vec2 p) {
        return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453123);
      }

      float iblNoise(vec2 p) {
        vec2 i = floor(p);
        vec2 f = fract(p);
        vec2 u = f * f * (3.0 - 2.0 * f);
        return mix(
          mix(iblHash(i + vec2(0.0, 0.0)), iblHash(i + vec2(1.0, 0.0)), u.x),
          mix(iblHash(i + vec2(0.0, 1.0)), iblHash(i + vec2(1.0, 1.0)), u.x),
          u.y
        );
      }

      void main() {
        vec3 d = normalize(vDir);
        float y = d.y;
        float az = atan(d.z, d.x);

        // 1. Upper hemisphere: Somerset cerulean zenith -> luminous warm golden-mist horizon
        vec3 zenith = vec3(0.20, 0.48, 0.88);
        vec3 midSky = vec3(0.50, 0.74, 0.96);
        vec3 horizon = vec3(1.26, 1.08, 0.82);
        float hy = max(y, 0.0);
        vec3 skyCol = mix(horizon, midSky, smoothstep(0.0, 0.28, hy));
        skyCol = mix(skyCol, zenith, pow(hy, 0.62));

        // Soft luminous cumulus cloud bands in upper IBL (gives realistic soft reflections on wet marble & gold!)
        if (y > 0.06) {
          vec2 cUv = d.xz / (y + 0.35) * 1.4;
          float c = iblNoise(cUv) * 0.65 + iblNoise(cUv * 2.3 + 4.1) * 0.35;
          float cMask = smoothstep(0.46, 0.78, c) * smoothstep(0.06, 0.34, y);
          skyCol = mix(skyCol, vec3(1.45, 1.38, 1.24), cMask * 0.48);
        }

        // 2. Architectural mid-horizon contrast band: sunlit Bath honey-limestone piers vs shadowed colonnade arches
        float archWave = sin(az * 6.0) * 0.5 + 0.5;
        float pierMask = smoothstep(0.28, 0.72, archWave);
        vec3 sunlitLimestone = vec3(1.18, 0.92, 0.60);
        vec3 terracottaEave  = vec3(0.96, 0.52, 0.30);
        vec3 shadowColonnade = vec3(0.24, 0.28, 0.34);
        vec3 archBand = mix(shadowColonnade, sunlitLimestone, pierMask);
        archBand = mix(archBand, terracottaEave, smoothstep(0.04, 0.14, y) * (1.0 - smoothstep(0.14, 0.24, y)) * 0.55);

        // 3. Lower hemisphere: warm sunlit Bath flagstone & Somerset oolitic stone bounce
        // (Localized emerald thermal pool caustics are projected per-pool in lightingShader.ts so dry outdoor cornices stay warmly golden!)
        vec3 flagstoneBounce = vec3(0.58, 0.48, 0.36);
        vec3 warmStoneBounce = vec3(0.32, 0.27, 0.20);
        vec3 groundCol = mix(flagstoneBounce, warmStoneBounce, pow(max(-y, 0.0), 0.68));

        vec3 col = y >= 0.0 ? skyCol : mix(horizon * 0.82, groundCol, smoothstep(0.0, -0.36, y));
        // Blend architectural colonnade reflection band gently around the horizon (-0.18 .. +0.20)
        float bandEnv = smoothstep(-0.24, -0.02, y) * (1.0 - smoothstep(0.05, 0.24, y));
        col = mix(col, archBand, bandEnv * 0.52);

        // 4. High-dynamic-range golden sun disc & Mie aureole (drives sharp metallic highlights!)
        float sunDot = max(dot(d, uSunDir), 0.0);
        col += vec3(1.0, 0.86, 0.60) * pow(sunDot, 14.0) * 1.65;
        col += vec3(1.0, 0.96, 0.84) * pow(sunDot, 260.0) * 16.0;

        // 5. Warm interior Roman brazier & hanging oil-lamp specular accents around lower horizon
        float lampAz = pow(max(0.0, sin(az * 4.0 + 0.35)), 10.0) * exp(-abs(y + 0.07) * 11.0);
        col += vec3(2.2, 1.02, 0.34) * lampAz;

        gl_FragColor = vec4(col, 1.0);
      }
    `});n.push(a),t.add(new Fe(s,a));const o=new Nt(16,5.5),l=new Ut({color:new ge(2.75,2.35,1.75)});i.push(o),n.push(l);const c=new Fe(o,l);c.position.set(0,14.5,6.5),c.lookAt(0,0,0),t.add(c);const h=new vi(5.2,24),d=new Ut({color:new ge(1.45,1.85,2.35)});i.push(h),n.push(d);const u=new Fe(h,d);u.position.set(-4,17,-6),u.lookAt(0,0,0),t.add(u);const f=new Nt(11,6.5),g=new Ut({color:new ge(1.18,.86,.56)});i.push(f),n.push(g);for(let M=0;M<4;M++){const x=M*Math.PI/2+.42,R=new Fe(f,g);R.position.set(Math.cos(x)*16,2.2,Math.sin(x)*16),R.lookAt(0,2.2,0),t.add(R)}const v=new Nt(18,10),m=new Ut({color:new ge(.46,.39,.3)});i.push(v),n.push(m);const p=new Fe(v,m);p.position.set(0,-14,0),p.rotation.x=-Math.PI/2,t.add(p);const w=e.fromScene(t,.032);e.dispose();for(const M of i)M.dispose();for(const M of n)M.dispose();return w.texture}class M_{mesh;material;constructor(){const e=new sa(380,48,32);this.material=new gt({side:Ft,depthWrite:!1,depthFunc:vn,uniforms:{uTime:{value:0},uSunDir:{value:new y(.42,.8,.36).normalize()},uZenithColor:{value:new ge(2252464)},uHorizonColor:{value:new ge(15129022)},uSunColor:{value:new ge(16773580)},uHazeColor:{value:new ge(14343378)},uCloudLitColor:{value:new ge(16775920)},uCloudShadeColor:{value:new ge(8165304)},uSunArc:{value:.45}},vertexShader:`
        varying vec3 vDir;
        void main() {
          vDir = normalize(position);
          // Infinite-sky camera-centered dome at 380m radius with safe NDC far-depth clamp:
          // never clipped by camera.far (720m) and never clips 250m-half-extent Somerset valley hills!
          vec4 wp = vec4(position + cameraPosition, 1.0);
          vec4 clip = projectionMatrix * viewMatrix * wp;
          clip.z = clip.w * 0.999995;
          gl_Position = clip;
        }
      `,fragmentShader:`
        uniform float uTime;
        uniform vec3 uSunDir;
        uniform vec3 uZenithColor;
        uniform vec3 uHorizonColor;
        uniform vec3 uSunColor;
        uniform vec3 uHazeColor;
        uniform vec3 uCloudLitColor;
        uniform vec3 uCloudShadeColor;
        uniform float uSunArc;
        varying vec3 vDir;

        float skyHash(vec2 p) {
          return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453123);
        }

        float skyNoise(vec2 p) {
          vec2 i = floor(p);
          vec2 f = fract(p);
          vec2 u = f * f * (3.0 - 2.0 * f);
          return mix(
            mix(skyHash(i + vec2(0.0, 0.0)), skyHash(i + vec2(1.0, 0.0)), u.x),
            mix(skyHash(i + vec2(0.0, 1.0)), skyHash(i + vec2(1.0, 1.0)), u.x),
            u.y
          );
        }

        // Rotated 5-octave FBM prevents grid alignment artifacts in drifting Somerset cumulus
        const mat2 FBM_ROT = mat2(0.80, 0.60, -0.60, 0.80);

        float skyFbm(vec2 p) {
          float v = 0.0;
          float a = 0.5;
          for (int i = 0; i < 5; i++) {
            v += a * skyNoise(p);
            p = FBM_ROT * p * 2.03 + vec2(11.3, 6.7);
            a *= 0.5;
          }
          return v;
        }

        // Henyey-Greenstein Mie forward-scattering phase function
        float hgPhase(float cosTheta, float g) {
          float g2 = g * g;
          float denom = max(1.0 + g2 - 2.0 * g * cosTheta, 0.0005);
          return (1.0 - g2) / (4.0 * 3.14159265 * pow(denom, 1.5));
        }

        void main() {
          vec3 d = normalize(vDir);
          vec3 sunDir = normalize(uSunDir);
          float h = clamp(d.y, 0.0, 1.0);
          float sunDot = dot(d, sunDir);
          float sunDotPos = max(sunDot, 0.0);

          // 1. Physically-inspired Rayleigh atmospheric gradient (optical airmass falloff)
          float rayleighCurve = pow(h, 0.46);
          vec3 midAtmosphere = mix(uHorizonColor, uZenithColor, 0.58) * vec3(0.95, 1.01, 1.06);
          vec3 sky = mix(uHorizonColor, midAtmosphere, smoothstep(0.0, 0.32, h));
          sky = mix(sky, uZenithColor, smoothstep(0.18, 0.96, rayleighCurve));

          // Solar-azimuth atmospheric asymmetry (warmer golden scatter toward sun, cooler blue opposite!)
          vec2 dXZ = normalize(d.xz + vec2(1e-5));
          vec2 sXZ = normalize(sunDir.xz + vec2(1e-5));
          float sunAz = dot(dXZ, sXZ) * 0.5 + 0.5;
          float lowBand = pow(1.0 - h, 2.8);
          sky += uSunColor * vec3(0.24, 0.16, 0.06) * sunAz * lowBand * 0.65;
          sky = mix(sky, sky * vec3(0.90, 0.95, 1.06), (1.0 - sunAz) * lowBand * 0.35);

          // 2. Mie sun-halo scattering, luminous corona & crisp HDR solar disc
          float mieWide = hgPhase(sunDot, 0.68) * 0.38;
          float mieHalo = hgPhase(sunDot, 0.90) * 0.22;
          float sunCorona = pow(sunDotPos, 64.0) * 0.85 + pow(sunDotPos, 280.0) * 2.4;
          float sunDisc = smoothstep(0.9988, 0.99965, sunDot) * 6.5;
          float aboveHorizon = smoothstep(-0.04, 0.04, d.y);
          sky += uSunColor * (mieWide + mieHalo + sunCorona + sunDisc) * aboveHorizon;

          // 3. Layered Somerset procedural clouds (high wispy cirrus + billowing sunlit cumulus!)
          if (d.y > 0.02) {
            float horizonFade = smoothstep(0.02, 0.24, d.y);

            // Layer A: Delicate high-altitude wind-sheared cirrus wisps
            vec2 cirrusUv = d.xz / (d.y + 0.18) * vec2(0.85, 1.75) + vec2(uTime * 0.0045, uTime * 0.0022);
            float cirWarp = skyNoise(cirrusUv * 1.4);
            float cir = skyFbm(cirrusUv + vec2(cirWarp * 0.45, -cirWarp * 0.25));
            float cirMask = smoothstep(0.56, 0.82, cir) * horizonFade * 0.36;
            vec3 cirCol = mix(uCloudLitColor * 0.94, uSunColor * 1.15, pow(sunDotPos, 2.2) * 0.55);
            sky = mix(sky, cirCol, cirMask);

            // Layer B: Billowing multi-octave Somerset cumulus with sunlit tops & soft cool-blue undersides!
            vec2 cloudProj = d.xz / (d.y + 0.24);
            vec2 cloudUv = cloudProj * 1.18 + vec2(uTime * 0.0095, uTime * 0.0048);
            // Gentle domain warp for natural puffy cumulus edges
            vec2 warp = vec2(skyNoise(cloudUv * 0.9 + 2.3), skyNoise(cloudUv * 0.9 + 7.1)) - 0.5;
            vec2 warpedUv = cloudUv + warp * 0.42;
            float cDensity = skyFbm(warpedUv);

            // Directional shadow sample offset toward sun to shade bright tops vs soft cool undersides!
            vec2 sunStep = normalize(sunDir.xz + vec2(1e-4)) * 0.18;
            float cSunSample = skyFbm(warpedUv + sunStep);
            float lightTrans = clamp((cDensity - cSunSample) * 2.5 + 0.54, 0.0, 1.0);
            // Upper crown lift + directional sun transmission
            float cloudMask = smoothstep(0.45, 0.77, cDensity) * horizonFade;
            float cloudThickness = smoothstep(0.45, 0.86, cDensity);

            // Soft cool-blue Somerset cloud underside -> warm luminous sunlit cumulus tops!
            vec3 baseCloud = mix(uCloudShadeColor, uCloudLitColor, clamp(lightTrans * 0.78 + (1.0 - cloudThickness) * 0.32, 0.0, 1.0));
            // Mie silver-lining rim around sunlit cloud edges near the solar disc
            float silverLining = pow(sunDotPos, 5.0) * (1.0 - cloudThickness * 0.55) * 0.72;
            baseCloud += uSunColor * silverLining;
            // Atmospheric aerial perspective tint on distant low clouds
            baseCloud = mix(uHazeColor * 1.04, baseCloud, smoothstep(0.02, 0.30, d.y));

            sky = mix(sky, baseCloud, cloudMask * 0.82);
          }

          // 4. Warm Somerset golden-mist horizon haze band (seamlessly blends distant Cotswold hills & FogExp2!)
          float mistBand = exp(-abs(d.y - 0.015) * 11.5);
          vec3 goldenMist = mix(uHazeColor, uHorizonColor * 1.04, 0.35 + 0.45 * sunAz);
          sky = mix(sky, goldenMist, mistBand * 0.76);

          // Soft sub-horizon valley ground blend (avoids any hard horizon seam below d.y = 0)
          if (d.y < 0.0) {
            vec3 valleyGround = mix(uHazeColor * 0.82, vec3(0.24, 0.30, 0.22), smoothstep(0.0, -0.35, d.y));
            sky = mix(goldenMist, valleyGround, smoothstep(0.0, -0.18, d.y));
          }

          gl_FragColor = vec4(sky, 1.0);
          #include <tonemapping_fragment>
          #include <colorspace_fragment>
        }
      `}),this.mesh=new Fe(e,this.material),this.mesh.frustumCulled=!1}update(e,t,i){const n=this.material.uniforms;n.uTime.value=e,n.uSunDir.value.copy(t).normalize(),n.uSunArc.value=i;const s=(m,p,w)=>{const M=Math.max(0,Math.min(1,(w-m)/(p-m)));return M*M*(3-2*M)},a=s(.14,.34,i),o=s(.68,.96,i),l=(m,p,w)=>[m[0]+(p[0]-m[0])*w,m[1]+(p[1]-m[1])*w,m[2]+(p[2]-m[2])*w],c=(m,p,w)=>l(l(m,p,a),w,o),h=c([.2,.42,.76],[.13,.38,.78],[.06,.11,.28]),d=c([.98,.74,.5],[.84,.85,.77],[.68,.3,.18]),u=c([1,.84,.58],[1,.95,.82],[1,.44,.22]),f=c([.84,.74,.62],[.74,.78,.73],[.46,.28,.22]),g=c([1.06,.88,.72],[1.05,1.02,.95],[.92,.5,.34]),v=c([.38,.44,.6],[.4,.52,.68],[.16,.17,.28]);n.uZenithColor.value.setRGB(h[0],h[1],h[2]),n.uHorizonColor.value.setRGB(d[0],d[1],d[2]),n.uSunColor.value.setRGB(u[0],u[1],u[2]),n.uHazeColor.value.setRGB(f[0],f[1],f[2]),n.uCloudLitColor.value.setRGB(g[0],g[1],g[2]),n.uCloudShadeColor.value.setRGB(v[0],v[1],v[2])}}function Lu(){const r=document.createElement("canvas");r.width=64,r.height=64;const e=r.getContext("2d"),t=e.createRadialGradient(32,32,0,32,32,32);t.addColorStop(0,"rgba(255,255,255,1.0)"),t.addColorStop(.32,"rgba(255,248,225,0.72)"),t.addColorStop(.7,"rgba(255,235,190,0.18)"),t.addColorStop(1,"rgba(255,220,160,0.0)"),e.fillStyle=t,e.fillRect(0,0,64,64);const i=new iv(r);return i.colorSpace=yt,i}class w_{points;phases;basePos;positions;constructor(e=160,t){this.positions=new Float32Array(e*3),this.basePos=new Float32Array(e*3),this.phases=new Float32Array(e);for(let s=0;s<e;s++){const a=s%7;let o=0,l=1+Math.random()*8,c=0;a===0||a===1?(o=-11+Math.random()*22,c=-5.5+Math.random()*11):a===2?(o=-22.5+Math.random()*6.5,l=.8+Math.random()*5.2,c=-4.5+Math.random()*6):a===3?(o=16+Math.random()*6.5,l=.8+Math.random()*5.2,c=-5+Math.random()*10):a===4?(o=-38+Math.random()*12,l=.8+Math.random()*5.5,c=-5+Math.random()*16):a===5?(o=26+Math.random()*9,l=.8+Math.random()*5.2,c=-5+Math.random()*11.5):(o=-12+Math.random()*34,l=.7+Math.random()*4.5,c=12.5+Math.random()*6),this.basePos[s*3]=o,this.basePos[s*3+1]=l,this.basePos[s*3+2]=c,this.phases[s]=Math.random()*Math.PI*2}const i=new vt;i.setAttribute("position",new Mt(this.positions,3));const n=new ta({color:16770733,map:t??Lu(),size:.095,transparent:!0,opacity:.62,alphaTest:.01,blending:Qn,depthWrite:!1});this.points=new dl(i,n)}update(e,t){if(this.points.visible=t,!t)return;const i=this.points.geometry.getAttribute("position");for(let n=0;n<this.phases.length;n++){const s=this.phases[n];this.positions[n*3]=this.basePos[n*3]+Math.sin(e*.25+s)*.45,this.positions[n*3+1]=this.basePos[n*3+1]+Math.cos(e*.19+s*1.3)*.32,this.positions[n*3+2]=this.basePos[n*3+2]+Math.sin(e*.21+s*.8)*.45}i.needsUpdate=!0}}function Nr(r,e="great_bath_emerald",t=!1){const i={great_bath_emerald:[.042,.175,.118,.008,.052,.04,.14],sacred_spring_teal:[.03,.145,.12,.006,.038,.036,.18],circular_aqua:[.075,.27,.265,.018,.105,.118,-.04],lucas_warm:[.048,.19,.148,.01,.062,.052,.06],caldarium_steam:[.055,.175,.135,.012,.055,.046,.1]},[n,s,a,o,l,c,h]=i[e];return new gt({transparent:!0,depthWrite:!1,side:zt,fog:!0,uniforms:{...yi.clone(fe.fog),uTime:{value:0},uClarity:{value:.95},uBlood:{value:0},uTempNorm:{value:.3},uSunDir:{value:new y(.42,.8,.36).normalize()},uSunColor:{value:new ge(16773584)},uSkyColor:{value:new ge(6268134)},uCaustics:{value:r},uShallowCol:{value:new ge(n,s,a)},uDeepCol:{value:new ge(o,l,c)},uOpacityBoost:{value:h},uIsCircle:{value:t?1:0}},vertexShader:`
      #include <fog_pars_vertex>
      uniform float uTime;
      uniform float uTempNorm;
      uniform float uIsCircle;
      varying vec2 vUv;
      varying vec3 vWorldPos;
      varying vec3 vNormal;

      void main() {
        vUv = uv;
        vec3 pos = position;

        // Softly damp vertical displacement near basin walls so water meets stone steps cleanly
        float rectEdge = min(min(uv.x, 1.0 - uv.x), min(uv.y, 1.0 - uv.y));
        float circEdge = max(0.0, 0.5 - length(uv - vec2(0.5)));
        float rimDamp = smoothstep(0.0, 0.08, mix(rectEdge, circEdge, uIsCircle));
        float thermSpeed = 0.88 + uTempNorm * 0.32;

        float w1 = sin(pos.x * 2.25 + uTime * 1.65 * thermSpeed) * cos(pos.y * 1.95 + uTime * 1.32 * thermSpeed) * 0.015;
        float w2 = sin(pos.x * 4.9 - uTime * 2.35 * thermSpeed + pos.y * 3.8) * 0.0065;
        float w3 = cos(pos.x * 7.8 + pos.y * 7.1 + uTime * 3.15 * thermSpeed) * 0.0028;
        float w4 = sin((pos.x - pos.y) * 3.3 - uTime * 1.9) * 0.0042;
        pos.z += (w1 + w2 + w3 + w4) * (0.28 + 0.72 * rimDamp);

        float dx = cos(pos.x * 2.25 + uTime * 1.65 * thermSpeed) * 2.25 * cos(pos.y * 1.95 + uTime * 1.32 * thermSpeed) * 0.015
                 + cos(pos.x * 4.9 - uTime * 2.35 * thermSpeed + pos.y * 3.8) * 4.9 * 0.0065
                 - sin(pos.x * 7.8 + pos.y * 7.1 + uTime * 3.15 * thermSpeed) * 7.8 * 0.0028
                 + cos((pos.x - pos.y) * 3.3 - uTime * 1.9) * 3.3 * 0.0042;
        float dy = -sin(pos.x * 2.25 + uTime * 1.65 * thermSpeed) * sin(pos.y * 1.95 + uTime * 1.32 * thermSpeed) * 1.95 * 0.015
                 + cos(pos.x * 4.9 - uTime * 2.35 * thermSpeed + pos.y * 3.8) * 3.8 * 0.0065
                 - sin(pos.x * 7.8 + pos.y * 7.1 + uTime * 3.15 * thermSpeed) * 7.1 * 0.0028
                 - cos((pos.x - pos.y) * 3.3 - uTime * 1.9) * 3.3 * 0.0042;
        vec3 localN = normalize(vec3(-dx * 3.6, -dy * 3.6, 1.0));
        vNormal = normalize(mat3(modelMatrix) * localN);

        vec4 wp = modelMatrix * vec4(pos, 1.0);
        vWorldPos = wp.xyz;
        vec4 mvPosition = viewMatrix * wp;
        #include <fog_vertex>
        gl_Position = projectionMatrix * mvPosition;
      }
    `,fragmentShader:`
      #include <fog_pars_fragment>
      uniform float uTime;
      uniform float uClarity;
      uniform float uBlood;
      uniform float uTempNorm;
      uniform vec3 uSunDir;
      uniform vec3 uSunColor;
      uniform vec3 uSkyColor;
      uniform sampler2D uCaustics;
      uniform vec3 uShallowCol;
      uniform vec3 uDeepCol;
      uniform float uOpacityBoost;
      uniform float uIsCircle;

      varying vec2 vUv;
      varying vec3 vWorldPos;
      varying vec3 vNormal;

      // Dual-layer counter-drifting ripple heightfield for physically crisp water gradients
      float sampleBathHeight(vec2 xz, float t) {
        vec2 uvA = xz * 0.22 + vec2(t * 0.026, t * 0.017);
        vec2 uvB = xz * 0.35 - vec2(t * 0.021, -t * 0.015);
        float hA = texture2D(uCaustics, uvA).r;
        float hB = texture2D(uCaustics, uvB).r;
        // Subtle geothermal micro-capillary ripple octave
        float cap = sin(xz.x * 6.4 + t * 2.1 + cos(xz.y * 5.8 - t * 1.7)) * 0.08;
        return hA * 0.56 + hB * 0.44 + cap;
      }

      void main() {
        vec3 viewVec = cameraPosition - vWorldPos;
        float camDist = length(viewVec);
        vec3 viewDir = viewVec / max(camDist, 0.0001);
        vec3 sunDir = normalize(uSunDir);

        float thermRate = 0.85 + uTempNorm * 0.35;
        float t = uTime * thermRate;

        // Finite-difference micro-ripple normal perturbation (far crisper than scalar offset!)
        float eps = 0.055;
        float hC = sampleBathHeight(vWorldPos.xz, t);
        float hX = sampleBathHeight(vWorldPos.xz + vec2(eps, 0.0), t);
        float hZ = sampleBathHeight(vWorldPos.xz + vec2(0.0, eps), t);
        float distFade = smoothstep(75.0, 8.0, camDist);
        float rippleStr = (0.24 + uTempNorm * 0.06) * (0.45 + 0.55 * distFade);
        vec3 n = normalize(vNormal + vec3((hC - hX) * rippleStr / eps * 0.055, 0.0, (hC - hZ) * rippleStr / eps * 0.055));

        // Physically accurate water Schlick Fresnel (IOR 1.333 -> F0 = 0.02)
        float ndv = max(dot(viewDir, n), 0.0);
        float fresnel = 0.02 + 0.98 * pow(1.0 - ndv, 4.6);

        // Edge distance for Beer-Lambert depth absorption & stone meniscus foam (rect or circle!)
        float rectEdge = min(min(vUv.x, 1.0 - vUv.x), min(vUv.y, 1.0 - vUv.y));
        float circEdge = max(0.0, 0.5 - length(vUv - vec2(0.5)));
        float edgeDist = mix(rectEdge, circEdge, uIsCircle);
        float deepMask = smoothstep(0.0, 0.28, edgeDist);
        float midDepth = smoothstep(0.0, 0.14, edgeDist);

        // Dual-layer Voronoi caustics with subtle refractive chromatic dispersion
        vec2 refractOff = n.xz * 0.085;
        vec2 cUv1 = vWorldPos.xz * 0.24 + refractOff + vec2(t * 0.030, t * 0.019);
        vec2 cUv2 = vWorldPos.xz * 0.33 - refractOff * 0.75 - vec2(t * 0.024, -t * 0.017);
        float c1R = texture2D(uCaustics, cUv1 + vec2(0.0035, 0.0)).r;
        float c1G = texture2D(uCaustics, cUv1).r;
        float c1B = texture2D(uCaustics, cUv1 - vec2(0.0035, 0.002)).r;
        float c2 = texture2D(uCaustics, cUv2).r;
        vec3 causticRGB = vec3(
          pow(clamp((c1R + c2) * 0.62, 0.0, 1.0), 2.15),
          pow(clamp((c1G + c2) * 0.63, 0.0, 1.0), 2.05),
          pow(clamp((c1B + c2) * 0.62, 0.0, 1.0), 2.15)
        );
        // Caustics glow brightest over shallow submerged steps & softly shimmer across the deep lead basin
        float causticDepthAtten = mix(1.15, 0.62, deepMask);

        // Beer-Lambert shallow-to-deep Aquae Sulis geothermal mineral color ramp
        vec3 clearCol = mix(uShallowCol, uDeepCol, pow(deepMask, 0.78));

        // Subsurface emerald/aquamarine mineral scatter when sunlit from ahead or overhead!
        float sssForward = pow(clamp(dot(viewDir, normalize(-sunDir + n * 0.52)), 0.0, 1.0), 3.2);
        float sssUp = clamp(0.45 + 0.55 * n.y, 0.0, 1.0) * (1.0 - deepMask * 0.45);
        vec3 mineralScatterCol = mix(uShallowCol * vec3(1.10, 1.35, 1.22), uDeepCol * vec3(1.3, 1.8, 1.55), deepMask);
        clearCol += mineralScatterCol * (sssForward * 0.38 + sssUp * 0.12) * clamp(uClarity, 0.0, 1.0);

        // Dirty murky olive-silt grime transition
        vec3 murkyCol = vec3(0.06, 0.075, 0.025);
        vec3 baseCol = mix(murkyCol, clearCol, clamp(uClarity, 0.0, 1.0));

        // Organic swirling arterial crimson blood propagation
        vec3 bloodCol = vec3(0.18, 0.006, 0.010);
        float vortex = sin(vWorldPos.x * 1.9 + cos(vWorldPos.z * 2.3 - uTime * 0.55) + uTime * 0.72)
                     * 0.5 + 0.5 * cos(vWorldPos.z * 3.1 - vWorldPos.x * 1.6 + uTime * 0.48);
        float bloodSwirl = clamp(uBlood * (0.78 + 0.36 * vortex), 0.0, 1.0);
        baseCol = mix(baseCol, bloodCol, bloodSwirl);

        // Physically calibrated linear-HDR reflection: sky zenith + drifting clouds + warm Bath honey-stone colonnades!
        vec3 reflDir = reflect(-viewDir, n);
        vec3 warmLimestoneRefl = vec3(0.38, 0.28, 0.16);
        vec3 skyZenithRefl = uSkyColor * 0.62;
        vec3 skyHorizonRefl = mix(warmLimestoneRefl, uSunColor * 0.52, 0.42);
        float skyElev = smoothstep(0.06, 0.62, max(reflDir.y, 0.0));
        vec3 reflCol = mix(skyHorizonRefl, skyZenithRefl, skyElev);
        // Soft reflected cloud luminance shimmer overhead
        float cloudRefl = smoothstep(0.42, 0.78, sin(reflDir.x * 4.5 + uTime * 0.04) * cos(reflDir.z * 3.8 - uTime * 0.03) * 0.5 + 0.5);
        reflCol = mix(reflCol, uSunColor * 0.68, cloudRefl * skyElev * 0.22);
        // Subtle warm colonnade bounce near pool edges
        reflCol = mix(warmLimestoneRefl * 0.80, reflCol, smoothstep(0.0, 0.18, edgeDist) * 0.65 + 0.35);

        // Crisp HDR sun specular sparkle (values > 1.12 feed selective UnrealBloomPass!)
        vec3 halfV = normalize(sunDir + viewDir);
        float ndh = max(dot(n, halfV), 0.0);
        float specSharp = pow(ndh, 240.0) * 1.85;
        float specMed = pow(ndh, 42.0) * 0.16;
        float specMask = (0.45 + 0.55 * uClarity) * (1.0 - bloodSwirl * 0.55);

        float causticVis = clamp(uClarity * (1.0 - uBlood * 0.85), 0.03, 1.0);
        vec3 col = baseCol + causticRGB * uSunColor * 0.22 * causticVis * causticDepthAtten;
        col = mix(col, reflCol, clamp(fresnel * 0.62, 0.04, 0.72));
        col += uSunColor * (specSharp * specMask + specMed * 0.65);

        // Delicate sparkling shoreline meniscus foam hugging the Bath-stone coping & steps
        float lapWave = 0.018 + 0.006 * sin(vWorldPos.x * 4.6 + vWorldPos.z * 4.2 + t * 2.4)
                              + 0.003 * cos(vWorldPos.x * 9.2 - vWorldPos.z * 7.8 - t * 3.1);
        float rimBand = 1.0 - smoothstep(0.0, lapWave, edgeDist);
        float lacyFoam = smoothstep(0.32, 0.78, hC * 0.65 + c2 * 0.55) * rimBand;
        float meniscusLine = (1.0 - smoothstep(0.0, 0.006, edgeDist)) * 0.62;
        float totalFoam = clamp(lacyFoam * 0.58 + meniscusLine, 0.0, 1.0);
        vec3 foamTint = mix(vec3(0.50, 0.56, 0.54), uSunColor * 0.65, 0.38);
        col = mix(col, foamTint, totalFoam * (0.52 - bloodSwirl * 0.28));

        float alpha = mix(0.95, mix(0.56, 0.84, midDepth) + uOpacityBoost, uClarity);
        alpha = max(alpha, 0.70 + bloodSwirl * 0.25);
        alpha = max(alpha, fresnel * 0.82);
        alpha = max(alpha, totalFoam * 0.82);

        gl_FragColor = vec4(col, clamp(alpha, 0.48, 0.97));
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
        #include <fog_fragment>
      }
    `})}function S_(r){return new gt({transparent:!0,depthWrite:!1,side:zt,fog:!0,uniforms:{...yi.clone(fe.fog),uTime:{value:0},uCaustics:{value:r},uSunDir:{value:new y(.42,.8,.36).normalize()},uSunColor:{value:new ge(16773324)},uSkyColor:{value:new ge(4948676)},uHorizonColor:{value:new ge(14473416)},uFlowSpeed:{value:1},uEdge:{value:1}},vertexShader:`
      #include <fog_pars_vertex>
      uniform float uTime;
      uniform float uFlowSpeed;
      varying vec2 vUv;
      varying vec3 vWorldPos;
      varying vec3 vNormal;

      void main() {
        vUv = uv;
        vec4 wpBase = modelMatrix * vec4(position, 1.0);

        // Feather vertical wave swell to zero at both banks (uv.x near 0 & 1) to eliminate terrain gaps
        float bankMask = smoothstep(0.0, 0.16, min(uv.x, 1.0 - uv.x));
        float flowT = uTime * uFlowSpeed;
        float swell1 = sin(wpBase.x * 0.42 + wpBase.z * 0.34 - flowT * 1.45) * 0.028;
        float swell2 = cos(wpBase.x * 0.95 - wpBase.z * 0.78 - flowT * 2.15) * 0.014;
        float swell3 = sin((wpBase.x + wpBase.z) * 1.85 - flowT * 2.9) * 0.006;

        // Displace along local normal so both XZ ribbon meshes (+Y) and rotated PlaneGeometry (+Z) lift vertically!
        vec3 pos = position + normal * ((swell1 + swell2 + swell3) * bankMask);

        vec4 wp = modelMatrix * vec4(pos, 1.0);
        vWorldPos = wp.xyz;
        vNormal = normalize(mat3(modelMatrix) * normal);

        vec4 mvPosition = viewMatrix * wp;
        #include <fog_vertex>
        gl_Position = projectionMatrix * mvPosition;
      }
    `,fragmentShader:`
      #include <fog_pars_fragment>
      uniform float uTime;
      uniform sampler2D uCaustics;
      uniform vec3 uSunDir;
      uniform vec3 uSunColor;
      uniform vec3 uSkyColor;
      uniform vec3 uHorizonColor;
      uniform float uFlowSpeed;
      uniform float uEdge;

      varying vec2 vUv;
      varying vec3 vWorldPos;
      varying vec3 vNormal;

      float avonHash(vec2 p) {
        return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453);
      }

      float avonNoise(vec2 p) {
        vec2 i = floor(p);
        vec2 f = fract(p);
        vec2 u = f * f * (3.0 - 2.0 * f);
        return mix(
          mix(avonHash(i + vec2(0.0, 0.0)), avonHash(i + vec2(1.0, 0.0)), u.x),
          mix(avonHash(i + vec2(0.0, 1.0)), avonHash(i + vec2(1.0, 1.0)), u.x),
          u.y
        );
      }

      // Dual-phase flow-advected river ripple height (two octaves: broad current swells + fine ripples)
      float sampleRiverRipple(vec2 xz, vec2 flowDir, float phase0, float phase1, float blendW, float flowDist) {
        vec2 p0 = xz - flowDir * (phase0 * flowDist);
        vec2 p1 = xz - flowDir * (phase1 * flowDist);

        // Octave 1: sweeping mid-scale Somerset river swells
        float a0 = texture2D(uCaustics, p0 * 0.115).r;
        float a1 = texture2D(uCaustics, p1 * 0.115 + vec2(0.37, 0.61)).r;
        float oct1 = mix(a0, a1, blendW);

        // Octave 2: crisp faster capillary surface ripples skewed slightly across the current
        vec2 crossDir = vec2(-flowDir.y, flowDir.x);
        vec2 q0 = (xz - (flowDir * 1.15 + crossDir * 0.22) * (phase0 * flowDist * 0.85)) * 0.29;
        vec2 q1 = (xz - (flowDir * 1.15 + crossDir * 0.22) * (phase1 * flowDist * 0.85)) * 0.29 + vec2(0.53, 0.29);
        float b0 = texture2D(uCaustics, q0).r;
        float b1 = texture2D(uCaustics, q1).r;
        float oct2 = mix(b0, b1, blendW);

        return oct1 * 0.62 + oct2 * 0.38;
      }

      void main() {
        vec3 viewVec = cameraPosition - vWorldPos;
        float camDist = length(viewVec);
        vec3 viewDir = viewVec / max(camDist, 0.0001);
        vec3 sunDir = normalize(uSunDir);

        // Bank distance: 0.0 right at left/right riverbanks (vUv.x near 0 & 1), 1.0 at river center
        float bankDist = clamp(min(vUv.x, 1.0 - vUv.x) * 2.0 * uEdge, 0.0, 1.0);
        float shallowToMid = smoothstep(0.0, 0.26, bankDist);
        float midToDeep = smoothstep(0.14, 0.72, bankDist);

        // Derive exact world-space downstream flow direction along increasing UV v axis (works for ANY river curve or UV scale!)
        vec2 dPdx = dFdx(vWorldPos.xz);
        vec2 dPdy = dFdy(vWorldPos.xz);
        vec2 dUdx = dFdx(vUv);
        vec2 dUdy = dFdy(vUv);
        float uvDet = dUdx.x * dUdy.y - dUdx.y * dUdy.x;
        float detSign = uvDet >= 0.0 ? 1.0 : -1.0;
        vec2 rawFlow = (dUdx.x * dPdy - dUdy.x * dPdx) * detSign;
        float rawLen = length(rawFlow);
        vec2 flowDir = rawLen > 1e-5 ? rawFlow / rawLen : vec2(0.0, 1.0);
        vec2 acrossDir = vec2(-flowDir.y, flowDir.x);

        // Parabolic channel flow velocity: brisk in river center, gentle curling eddies near mossy banks
        float channelVel = mix(0.42, 1.05, smoothstep(0.0, 0.55, bankDist)) * uFlowSpeed;
        float jitter = avonNoise(vWorldPos.xz * 0.08) * 0.45;
        float cycleTime = uTime * 0.22 * channelVel + jitter;
        float phase0 = fract(cycleTime);
        float phase1 = fract(cycleTime + 0.5);
        float blendW = abs(2.0 * phase0 - 1.0);
        float flowDist = 4.2;

        // Finite-difference dual-octave flowing water normals with distance anti-aliasing!
        float eps = 0.095;
        float hC = sampleRiverRipple(vWorldPos.xz, flowDir, phase0, phase1, blendW, flowDist);
        float hX = sampleRiverRipple(vWorldPos.xz + vec2(eps, 0.0), flowDir, phase0, phase1, blendW, flowDist);
        float hZ = sampleRiverRipple(vWorldPos.xz + vec2(0.0, eps), flowDir, phase0, phase1, blendW, flowDist);
        float normalLod = smoothstep(175.0, 18.0, camDist);
        float normalAmp = (0.36 + 0.14 * (1.0 - bankDist)) * (0.28 + 0.72 * normalLod);
        vec3 n = normalize(vNormal + vec3((hC - hX) * normalAmp / eps * 0.09, 0.0, (hC - hZ) * normalAmp / eps * 0.09));

        // Authentic Somerset River Avon shallow-to-deep linear-HDR color ramp:
        // Warm mossy pebble amber at very bank lip -> mossy teal shallows -> deep reflective slate-emerald center!
        float pebbleTex = avonNoise(vWorldPos.xz * 2.2) * 0.6 + avonNoise(vWorldPos.xz * 5.8) * 0.4;
        vec3 pebbleAmber = mix(vec3(0.11, 0.09, 0.04), vec3(0.18, 0.14, 0.065), pebbleTex);
        vec3 mossyTeal   = vec3(0.048, 0.140, 0.105);
        vec3 deepEmerald = vec3(0.015, 0.068, 0.074);
        vec3 riverBase = mix(pebbleAmber, mossyTeal, shallowToMid);
        riverBase = mix(riverBase, deepEmerald, midToDeep);

        // Sunlit riverbed caustics shimmering gently through shallow bank water
        float shallowCaustic = pow(clamp(hC * 1.15, 0.0, 1.0), 2.1) * (1.0 - midToDeep) * smoothstep(0.01, 0.09, bankDist);
        riverBase += uSunColor * vec3(0.75, 0.92, 0.65) * shallowCaustic * 0.18;

        // Subtle emerald-teal subsurface wave scatter when backlit by low Somerset sun
        float waveSss = pow(clamp(dot(viewDir, normalize(-sunDir + n * 0.48)), 0.0, 1.0), 3.5);
        riverBase += vec3(0.04, 0.17, 0.13) * waveSss * (0.35 + 0.65 * midToDeep);

        // Physically accurate Schlick Fresnel reflection (sky + drifting sunlit clouds + golden Cotswold hills!)
        float ndv = max(dot(viewDir, n), 0.0);
        float fresnel = 0.02 + 0.98 * pow(1.0 - ndv, 4.8);
        vec3 reflDir = reflect(-viewDir, n);
        float reflElev = clamp(reflDir.y, 0.0, 1.0);
        vec3 bankShadeRefl = vec3(0.09, 0.13, 0.08); // lush Somerset oak/willow riverbank reflection near grazing horizon
        vec3 skyRefl = mix(uHorizonColor * 0.68, uSkyColor * 0.84, pow(reflElev, 0.55));
        // Soft sunlit cumulus wisps reflected in the calm Avon channel
        float reflCloud = smoothstep(0.44, 0.80, avonNoise(reflDir.xz / (reflElev + 0.35) * 1.6 + vec2(uTime * 0.008, 0.0)));
        skyRefl = mix(skyRefl, uSunColor * 0.82, reflCloud * smoothstep(0.08, 0.42, reflElev) * 0.28);
        // Subtle reflected tree-line darkening hugging the near edges of the river
        vec3 envRefl = mix(mix(bankShadeRefl, skyRefl, 0.55), skyRefl, smoothstep(0.0, 0.38, bankDist));

        // Sparkling HDR sun specular glints racing along the flowing current!
        vec3 halfV = normalize(sunDir + viewDir);
        float ndh = max(dot(n, halfV), 0.0);
        float glintSpark = pow(ndh, 300.0) * 3.4 * (0.35 + 0.65 * normalLod);
        float sunTrail   = pow(ndh, 46.0) * 0.38;
        float sunCorona  = pow(max(dot(reflDir, sunDir), 0.0), 14.0) * 0.22;

        vec3 col = mix(riverBase, envRefl, clamp(fresnel * 0.88, 0.05, 0.90));
        col += uSunColor * (glintSpark + sunTrail + sunCorona);

        // Delicate animated shoreline foam & elongated downstream eddy streaks hugging both banks!
        float alongCoord = dot(vWorldPos.xz, flowDir);
        float crossCoord = dot(vWorldPos.xz, acrossDir);
        float edgeWobble = (avonNoise(vec2(alongCoord * 0.28 - uTime * 0.35 * uFlowSpeed, crossCoord * 0.6)) - 0.5) * 0.065;
        float foamEdgeDist = max(0.0, bankDist + edgeWobble);

        // 1. Frothy lapping riverbank shoreline foam lip
        float bankLip = 1.0 - smoothstep(0.0, 0.13, foamEdgeDist);
        float foamLace = smoothstep(0.32, 0.74, hC * 0.68 + avonNoise(vec2(alongCoord * 0.85 - uTime * 0.55 * uFlowSpeed, crossCoord * 1.4)) * 0.52);
        float shoreFoam = bankLip * foamLace;

        // 2. Trailing downstream eddy streaks slightly off the banks (vUv.x near 0.04..0.20 & 0.80..0.96)
        float eddyBand = smoothstep(0.03, 0.12, bankDist) * (1.0 - smoothstep(0.14, 0.34, bankDist));
        float streakNoise = avonNoise(vec2(alongCoord * 0.14 - uTime * 0.32 * uFlowSpeed, crossCoord * 2.4 + sin(alongCoord * 0.12) * 0.8));
        float eddyStreaks = eddyBand * smoothstep(0.62, 0.86, streakNoise) * (0.45 + 0.55 * hC) * 0.42;

        float totalFoam = clamp(shoreFoam * 0.82 + eddyStreaks, 0.0, 1.0) * smoothstep(155.0, 22.0, camDist);
        vec3 foamColor = mix(uHorizonColor * 0.95, uSunColor * 1.02, 0.48) * vec3(0.96, 0.98, 0.95);
        col = mix(col, foamColor, totalFoam * 0.72);

        // Gentle atmospheric Somerset valley horizon haze kiss on far river bends (complements scene FogExp2!)
        float horizonMist = smoothstep(70.0, 195.0, camDist) * 0.48;
        col = mix(col, uHorizonColor * 0.92, horizonMist);

        // Soft translucent bank edge feathering -> rich opaque deep center
        float edgeFeather = smoothstep(0.0, 0.045, bankDist);
        float alpha = mix(0.62, 0.94, shallowToMid) * (0.35 + 0.65 * edgeFeather);
        alpha = max(alpha, fresnel * 0.90 * edgeFeather);
        alpha = max(alpha, totalFoam * 0.78 * edgeFeather);

        gl_FragColor = vec4(col, clamp(alpha, 0.0, 0.97));
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
        #include <fog_fragment>
      }
    `})}function b_(){return new gt({transparent:!0,depthWrite:!1,blending:Qn,side:zt,uniforms:{uTime:{value:0}},vertexShader:`
      varying vec2 vUv;
      void main() {
        vUv = uv;
        gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
      }
    `,fragmentShader:`
      uniform float uTime;
      varying vec2 vUv;
      void main() {
        vec2 p = vUv * 2.0 - 1.0;
        p.x += sin(p.y * 5.0 - uTime * 9.5) * 0.14 * (vUv.y);
        float teardrop = length(vec2(p.x * (1.25 + vUv.y * 0.9), (p.y + 0.15) * 0.95));
        float core = smoothstep(0.68, 0.08, teardrop);
        float inner = smoothstep(0.36, 0.02, teardrop);
        vec3 col = mix(vec3(1.8, 0.45, 0.05), vec3(2.8, 1.9, 0.75), inner);
        float alpha = core * smoothstep(0.0, 0.18, vUv.y);
        gl_FragColor = vec4(col, alpha * 0.92);
      }
    `})}const T_={uniforms:{tDiffuse:{value:null},uTime:{value:0},uWarmth:{value:.06},uVignette:{value:.28},uSubterranean:{value:0},uClarity:{value:.12}},vertexShader:`
    varying vec2 vUv;
    void main() {
      vUv = uv;
      gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
    }
  `,fragmentShader:`
    uniform sampler2D tDiffuse;
    uniform float uTime;
    uniform float uWarmth;
    uniform float uVignette;
    uniform float uSubterranean;
    uniform float uClarity;
    varying vec2 vUv;

    float rand(vec2 co) {
      return fract(sin(dot(co, vec2(12.9898, 78.233))) * 43758.5453);
    }

    float calcLuma(vec3 c) {
      return dot(c, vec3(0.2126, 0.7152, 0.0722));
    }

    void main() {
      vec4 tex = texture2D(tDiffuse, vUv);
      vec3 col = tex.rgb;
      float luma = calcLuma(col);

      // 1. Subtle resolution-independent unsharp / micro-clarity contrast (crisp carved Bath stone & foliage!)
      if (uClarity > 0.001) {
        vec2 texel = clamp(abs(vec2(dFdx(vUv.x), dFdy(vUv.y))), vec2(0.00025), vec2(0.0035)) * 1.35;
        float lNW = calcLuma(texture2D(tDiffuse, vUv + vec2(-texel.x,  texel.y)).rgb);
        float lNE = calcLuma(texture2D(tDiffuse, vUv + vec2( texel.x,  texel.y)).rgb);
        float lSW = calcLuma(texture2D(tDiffuse, vUv + vec2(-texel.x, -texel.y)).rgb);
        float lSE = calcLuma(texture2D(tDiffuse, vUv + vec2( texel.x, -texel.y)).rgb);
        float localAvg = (lNW + lNE + lSW + lSE) * 0.25;
        float detail = clamp(luma - localAvg, -0.14, 0.14);
        // Protect deep shadows & bright sky silhouettes from unsharp halos
        float midMask = smoothstep(0.04, 0.22, luma) * smoothstep(0.96, 0.70, luma);
        float clarityLift = detail * uClarity * 2.15 * midMask;
        col = max(vec3(0.0), col + col * (clarityLift / max(luma, 0.10)));
        luma = calcLuma(col);
      }

      // 2. ACES-complementary contrast & highlight roll-off (rich sculpted stone, zero washed-out whites!)
      vec3 sCurve = col * col * (3.0 - 2.0 * col);
      col = mix(col, sCurve, 0.11);
      // Gentle shoulder compression protects sunlit Bath limestone & cumulus peaks from clipping to flat white
      vec3 over = max(col - vec3(0.86), vec3(0.0));
      col = col - over * (over / (over + vec3(0.28))) * 0.42;

      // 3. Refined Somerset / Aquae Sulis split-tone cinematic grade:
      //    deep cool Somerset sky-slate shadows -> rich golden limestone highlights
      luma = calcLuma(col);
      vec3 coolShadow = vec3(0.935, 0.968, 1.042);
      vec3 midNeutral = vec3(1.0 + uWarmth * 0.35, 1.0 + uWarmth * 0.12, 1.0 - uWarmth * 0.22);
      vec3 warmHigh   = vec3(1.0 + uWarmth * 0.92, 1.0 + uWarmth * 0.30, 1.0 - uWarmth * 0.58);
      vec3 dayGrade   = mix(coolShadow, midNeutral, smoothstep(0.06, 0.44, luma));
      dayGrade        = mix(dayGrade, warmHigh, smoothstep(0.48, 0.88, luma));

      vec3 subShadow  = vec3(0.96, 0.90, 0.88);
      vec3 subHigh    = vec3(1.10, 0.95, 0.84);
      vec3 subGrade   = mix(subShadow, subHigh, smoothstep(0.15, 0.82, luma));
      col *= mix(dayGrade, subGrade, uSubterranean);

      // 4. Intelligent vibrance lift (enriches subtle stone/foliage/emerald pools without oversaturating reds/golds)
      float newLuma = calcLuma(col);
      float cMax = max(col.r, max(col.g, col.b));
      float cMin = min(col.r, min(col.g, col.b));
      float sat = cMax - cMin;
      float vibAmt = 1.0 + 0.11 * (1.0 - clamp(sat * 1.25, 0.0, 1.0));
      col = mix(vec3(newLuma), col, vibAmt);

      // 5. Soft cinematic lens vignette
      vec2 dist = (vUv - 0.5) * 1.414;
      float vig = 1.0 - dot(dist, dist) * uVignette;
      col *= clamp(vig, 0.62, 1.0);

      // 6. Subtle triangular-distribution film dither grain (eliminates 8-bit sky/fog gradient banding)
      float n1 = rand(vUv + fract(uTime * 0.17));
      float n2 = rand(vUv * 1.37 - fract(uTime * 0.23));
      float grain = (n1 - n2) * 0.011;
      col += grain;

      gl_FragColor = vec4(clamp(col, 0.0, 1.0), tex.a);
    }
  `};class Ur{group=new bt;particles=[];constructor(e,t,i,n=3.2,s=[2.2,4]){for(let a=0;a<i;a++){const o=new su({map:e,color:16051940,transparent:!0,opacity:.18,depthWrite:!1}),l=new K0(o),c=t.minX+Math.random()*(t.maxX-t.minX),h=t.minZ+Math.random()*(t.maxZ-t.minZ),d=s[0]+Math.random()*(s[1]-s[0]);l.position.set(c,t.baseY,h),l.scale.set(d,d*.85,1),this.group.add(l),this.particles.push({sprite:l,baseX:c,baseZ:h,baseY:t.baseY,speed:.22+Math.random()*.25,phase:Math.random(),scaleBase:d,maxRise:n})}}update(e,t,i,n=1){const s=Math.max(4,Math.floor(this.particles.length*n));for(let a=0;a<this.particles.length;a++){const o=this.particles[a];if(a>=s||t<=.02){o.sprite.visible=!1;continue}o.sprite.visible=!0,o.phase=(o.phase+e*o.speed*(.45+t*.75))%1;const l=o.baseY+o.phase*o.maxRise,c=Math.sin(i*.45+a*1.7)*.45*o.phase,h=Math.cos(i*.38+a*2.1)*.45*o.phase;o.sprite.position.set(o.baseX+c,l,o.baseZ+h);const d=.78+o.phase*.85;o.sprite.scale.set(o.scaleBase*d,o.scaleBase*.82*d,1);const u=Math.sin(o.phase*Math.PI),f=o.sprite.material;f.opacity=Math.min(.56,u*t*.52),t>.78?f.color.setRGB(.99,.88,.8):f.color.setRGB(.95,.93,.9)}}}class uh{buckets=new Map;tmpMat=new Oe;tmpPos=new y;tmpQuat=new Qt;tmpEuler=new oi;tmpScale=new y(1,1,1);add(e,t,i,n,s,a=0,o=0,l=0,c=!1,h=!0){const d=`${t.uuid}_${c?1:0}_${h?1:0}`;let u=this.buckets.get(d);u||(u={mat:t,castShadow:c,receiveShadow:h,geos:[]},this.buckets.set(d,u));const f=e.index?e.toNonIndexed():e.clone();e.dispose();for(const g of Object.keys(f.attributes))g!=="position"&&g!=="normal"&&g!=="uv"&&f.deleteAttribute(g);this.tmpPos.set(i,n,s),this.tmpEuler.set(a,o,l),this.tmpQuat.setFromEuler(this.tmpEuler),this.tmpMat.compose(this.tmpPos,this.tmpQuat,this.tmpScale),f.applyMatrix4(this.tmpMat),u.geos.push(f)}flush(e){for(const t of this.buckets.values()){if(t.geos.length===0)continue;const i=Mx(t.geos,!1);for(const s of t.geos)s.dispose();if(!i)continue;const n=new Fe(i,t.mat);n.castShadow=t.castShadow,n.receiveShadow=t.receiveShadow,e.add(n)}this.buckets.clear()}}class A_{group=new bt;upperGroup=new bt;subGroup=new bt;doors=new Map;pools=new Map;climates={atrium:{temperature:29,steamDensity:.14},sacred_spring:{temperature:45,steamDensity:.48},temple_precinct:{temperature:18,steamDensity:0},north_plaza:{temperature:18,steamDensity:0},south_gym:{temperature:20,steamDensity:0},frigidarium:{temperature:15,steamDensity:0},tepidarium:{temperature:34,steamDensity:.14},east_womens:{temperature:40,steamDensity:.34},caldarium:{temperature:44,steamDensity:.56},praefurnium:{temperature:48,steamDensity:.08},tunnel:{temperature:28,steamDensity:.04}};cubbies=[];oilAlcoves=[];interactables=[];bloodStains=[];damperClosed=!1;damperBroken=!1;damperLever;fireboxDoor;bellowsTop;bellowsPumpAnim=0;fireboxOpenAnim=0;contractScrollMesh;skimmerWorldMesh;atriumLinenStacks=[];tepidariumLinenStacks=[];cleanLinenStock=3;sunLight;hemiLight;furnaceLight;eastFurnaceLight;sunDir=new y(.42,.86,.28).normalize();godRayShafts=[];flameMat;skyDome;dustMotes;contactShadowMat;sacredSpringWaterMat;latrineWaterMat;greatDrainWaterMat;springOverflowJet;greatBathSteam;sacredSpringSteam;caldariumSteam;tepidariumSteam;furnaceSparks;sparkPositions;sparkPhases;colliders=[];assets;wingGroups=new Map;landscapeGroup=new bt;riverAvonMat;shadowModeAerial=!1;upperBatch=new uh;subBatch=new uh;tmpVecA=new y;tmpVecB=new y;tmpUp=new y(0,1,0);constructor(e){this.assets=e,this.group.add(this.upperGroup),this.group.add(this.subGroup),this.upperGroup.add(this.landscapeGroup),this.flameMat=b_(),this.contactShadowMat=new Ut({map:this.assets.contactShadowTex,transparent:!0,depthWrite:!1,polygonOffset:!0,polygonOffsetFactor:-1}),this.buildLighting(),this.buildAquaeSulisArchitecture(),this.buildSomersetLandscapeAndForest(),this.buildSubterraneanProps(),this.buildPools(),this.buildDoors(),this.buildPropsAndFixtures(),this.buildAtmosphericEffects(),this.upperBatch.flush(this.upperGroup),this.subBatch.flush(this.subGroup),this.registerStaticInteractables(),this.setActiveLevel("atrium")}buildLighting(){this.hemiLight=new Xv(9156324,4535586,.34),this.group.add(this.hemiLight),this.sunLight=new wu(16769704,3.6),this.sunLight.position.set(16,30,12),this.sunLight.castShadow=!0,this.sunLight.shadow.mapSize.set(2048,2048),this.sunLight.shadow.camera.near=1,this.sunLight.shadow.camera.far=76,this.sunLight.shadow.camera.left=-19,this.sunLight.shadow.camera.right=19,this.sunLight.shadow.camera.top=19,this.sunLight.shadow.camera.bottom=-19,this.sunLight.shadow.bias=-4e-4,this.sunLight.shadow.normalBias=.032,this.sunLight.shadow.radius=2.4,this.group.add(this.sunLight),this.group.add(this.sunLight.target),this.furnaceLight=new Vo(16735764,26,20,1.4),this.furnaceLight.position.set(-47.35,dt+1.15,11.2),this.furnaceLight.castShadow=!0,this.furnaceLight.shadow.mapSize.set(512,512),this.furnaceLight.shadow.camera.near=.3,this.furnaceLight.shadow.camera.far=18,this.furnaceLight.shadow.bias=-.002,this.furnaceLight.shadow.normalBias=.035,this.furnaceLight.visible=!0,this.subGroup.add(this.furnaceLight),this.eastFurnaceLight=new Vo(16735764,24,18,1.4),this.eastFurnaceLight.position.set(34.3,Xt+.95,-10),this.eastFurnaceLight.castShadow=!1,this.eastFurnaceLight.visible=!0,this.subGroup.add(this.eastFurnaceLight)}setActiveLevel(e,t=0,i=0,n=0){this.upperGroup.visible=!0,this.subGroup.visible=!0,this.sunLight.visible=!0,this.furnaceLight.visible=!0,this.eastFurnaceLight.visible=!0,this.landscapeGroup.visible=!0;for(const s of this.wingGroups.values())s.visible=!0}updateSunShadowFocus(e,t=!1){const i=this.sunLight.shadow.camera;if(t!==this.shadowModeAerial&&(this.shadowModeAerial=t,t?(i.left=-125,i.right=125,i.top=125,i.bottom=-125,i.near=1,i.far=290,this.sunLight.shadow.bias=-7e-4,this.sunLight.shadow.normalBias=.085):(i.left=-19,i.right=19,i.top=19,i.bottom=-19,i.near=1,i.far=76,this.sunLight.shadow.bias=-4e-4,this.sunLight.shadow.normalBias=.032),i.updateProjectionMatrix()),t){this.sunLight.target.position.set(-5,0,-14),this.sunLight.position.set(-5+this.sunDir.x*125,this.sunDir.y*125,-14+this.sunDir.z*125),this.sunLight.target.updateMatrixWorld();return}const a=38/(this.sunLight.shadow.mapSize.x||2048),o=Math.round(e.x/a)*a,l=Math.round(e.z/a)*a;this.sunLight.target.position.set(o,2,l),this.sunLight.position.set(o+this.sunDir.x*32,2+this.sunDir.y*32,l+this.sunDir.z*32),this.sunLight.target.updateMatrixWorld()}addContactShadow(e,t,i,n,s=n){const a=new Nt(n*2,s*2);this.upperBatch.add(a,this.contactShadowMat,e,t+.014,i,-Math.PI/2,0,0,!1,!1)}addFlameBillboard(e,t,i,n=.26,s=!1){const a=s?this.subBatch:this.upperBatch;a.add(new Nt(n,n*1.45),this.flameMat,e,t,i,0,0,0,!1,!1),a.add(new Nt(n,n*1.45),this.flameMat,e,t,i,0,Math.PI/2,0,!1,!1)}buildAquaeSulisArchitecture(){const e=["as_great_bath","as_sacred_spring","as_temple_precinct","as_north_plaza_tholos","as_west_baths_mens","as_east_baths_womens","as_south_gym_palaestra"];for(const i of e){const n=this.assets.cloneModel(i);this.wingGroups.set(i,n),this.upperGroup.add(n)}const t=this.assets.cloneModel("as_subterranean_hypocausts");this.wingGroups.set("as_subterranean_hypocausts",t),this.subGroup.add(t)}buildSomersetLandscapeAndForest(){const e=this.assets.cloneModel("as_somerset_town_valley");this.landscapeGroup.add(e),this.upperGroup.updateMatrixWorld(!0),e.updateMatrixWorld(!0);const t=[];e.traverse(B=>{B instanceof Fe&&(B.geometry.computeBoundingBox(),B.geometry.computeBoundingSphere(),t.push(B))});const i=[[110,-268],[118,-220],[128,-170],[132,-120],[133.5,-78],[132,-36],[130.5,6],[126,55],[96,102],[48,132],[-4,145],[-55,148],[-125,144],[-195,138],[-268,132]],n=-2.4,s=13.5,a=new Wr(i.map(([B,G])=>new y(B,n,G)),!1,"centripetal",.5);this.buildRiverAvonMesh(a,n,s);const o=a.getSpacedPoints(320),l=[];for(let B=0;B<o.length;B++){const G=o[Math.max(0,B-1)],re=o[Math.min(o.length-1,B+1)];let ne=re.x-G.x,ce=re.z-G.z;const I=Math.hypot(ne,ce)||1;ne/=I,ce/=I,l.push({x:o[B].x,z:o[B].z,tx:ne,tz:ce,nxWest:-ce,nzWest:ne})}const c=(B,G)=>{let re=1/0,ne=0;for(let ce=0;ce<l.length;ce++){const I=l[ce],se=B-I.x,$=G-I.z,we=se*se+$*$;we<re&&(re=we,ne=se*I.nxWest+$*I.nzWest)}return{dist:Math.sqrt(re),side:ne}},h=B=>new Wr(B.map(([G,re])=>new y(G,0,re)),!1,"centripetal",.5),d=h([[148,-36],[164,-37.2],[182,-41.5],[202,-48.5],[224,-57],[246,-65]]),u=h([[6,-108],[6.5,-132],[9.5,-162],[15.5,-196],[24,-238]]),f=h([[-104,-18],[-128,-18.5],[-158,-21.5],[-196,-26.5],[-238,-32]]),g=h([[-8,82],[-8,94],[-7.5,108],[-6.5,121]]),v=[d,u,f,g].map(B=>{const G=B.getSpacedPoints(72);let re=1/0,ne=-1/0,ce=1/0,I=-1/0;for(const se of G)se.x<re&&(re=se.x),se.x>ne&&(ne=se.x),se.z<ce&&(ce=se.z),se.z>I&&(I=se.z);return{pts:G,minX:re-16,maxX:ne+16,minZ:ce-16,maxZ:I+16}}),m=(B,G)=>{let re=1/0;for(const ne of v){if(B<ne.minX||B>ne.maxX||G<ne.minZ||G>ne.maxZ)continue;const ce=ne.pts;for(let I=0;I<ce.length;I++){const se=B-ce[I].x,$=G-ce[I].z,we=se*se+$*$;we<re&&(re=we)}}return Math.sqrt(re)},p=[[-86,-108],[52,-108],[102,-76],[102,22],[58,82],[-62,82],[-104,34],[-104,-74]],w=(B,G)=>{const re=p.length;let ne=!0,ce=-1e9,I=1e18;for(let se=0;se<re;se++){const[$,we]=p[se],[ue,ke]=p[(se+1)%re],pe=ue-$,A=ke-we,S=pe*pe+A*A,O=Math.sqrt(S),q=A/O,te=-pe/O,K=(B-$)*q+(G-we)*te;K>0&&(ne=!1),K>ce&&(ce=K);const Te=Math.max(0,Math.min(1,((B-$)*pe+(G-we)*A)/S)),de=$+pe*Te,Se=we+A*Te,Ke=(B-de)*(B-de)+(G-Se)*(G-Se);Ke<I&&(I=Ke)}return ne?ce:Math.sqrt(I)},M=[[-56.5,45.2,-56.5,29.5],[-61,46.5,-63,31],[-91.5,-56.5,-95.5,-60.5],[-49,-23,-100,-69],[-15,-.5,-99,-65],[11.5,24,-99,-65],[27,59,-97,-65],[61,79,-85,-65],[45,89,-62,-41.5],[45,68,-31,-15],[70,93,-31,-15],[47,89,-11,25],[1,37,34,69],[41,67,32,57],[-55,-15,34,71],[-93,-63,-11,8],[-93,-63,10,29],[-95,-63,-55,-24],[112,152,-43,-29],[106,129,-11.5,19.5],[104.5,113.5,-36,4],[27.5,117,-41.2,-30.8],[1,11,-112,-51.5],[-12.5,-3.5,28,125],[-108,-59.5,-22.5,-13.5]],x=(B,G,re,ne,ce,I,se=0)=>B>=re-se&&B<=ne+se&&G>=ce-se&&G<=I+se,R=(B,G,re)=>{if(x(B,G,-56.5,45.2,-56.5,29.5,re))return!0;for(let ne=0;ne<M.length;ne++){const[ce,I,se,$]=M[ne];if(B>=ce-re&&B<=I+re&&G>=se-re&&G<=$+re)return!0}return!1},E=(B,G)=>x(B,G,112,154,-48,-24,0)||x(B,G,104,128,-16,24,0);let C=2695778322;const L=()=>{C=C+1831565813|0;let B=Math.imul(C^C>>>15,1|C);return B=B+Math.imul(B^B>>>7,61|B)^B,((B^B>>>14)>>>0)/4294967296},_=(B,G)=>B+L()*(G-B),b=new hx,P=new y,D=new y(0,-1,0),k=new We,Y=new y,j=(B,G)=>{if(B<-246||B>246||G<-246||G>246)return null;P.set(B,85,G),b.set(P,D);const re=b.intersectObjects(t,!1);if(re.length===0)return null;const ne=re[0],ce=ne.object,I=String(ce.userData.sourceMaterial||(Array.isArray(ce.material)?"":ce.material?.name)||"");let se=1;return ne.face&&(k.getNormalMatrix(ce.matrixWorld),Y.copy(ne.face.normal).applyMatrix3(k).normalize(),se=Y.y),{y:ne.point.y,ny:se,matName:I}},X=[],ie=[],V=[],he=[],xe=[],be=(B,G,re,ne)=>{const ce=ne*ne;for(let I=0;I<B.length;I++){const se=G-B[I].x,$=re-B[I].z;if(se*se+$*$<ce)return!1}return!0},He=(B,G,re=.8,ne=1.38,ce=8.4)=>{if(B<-244||B>244||G<-244||G>244||w(B,G)<=7.5||R(B,G,3.8)||E(B,G)||c(B,G).dist<20||m(B,G)<7.2||!be(X,B,G,ce))return!1;const se=j(B,G);if(!se||se.matName!=="SomersetGrass"||se.y<-.55||se.ny<.72)return!1;const $=_(re,ne);return X.push({x:B,y:se.y-.1,z:G,rotY:L()*Math.PI*2,sx:$*_(.92,1.08),sy:$*_(.92,1.08),sz:$*_(.92,1.08),tiltX:_(-.045,.045),tiltZ:_(-.045,.045)}),!0},Je=(B,G,re=.78,ne=1.24,ce=3.2,I="avenue")=>{if(B<-244||B>244||G<-244||G>244)return!1;const se=w(B,G);if(I==="town_garden"){if(se>-6||R(B,G,1.4))return!1}else if(se<6||R(B,G,1.5)||E(B,G)||c(B,G).dist<18.2)return!1;if(!be(ie,B,G,ce)||!be(X,B,G,4.4))return!1;const $=j(B,G);if(!$||$.matName!=="SomersetGrass"||$.y<-.55||$.ny<.72)return!1;const we=_(re,ne);return ie.push({x:B,y:$.y-.06,z:G,rotY:L()*Math.PI*2,sx:we*_(.92,1.08),sy:we*_(.94,1.08),sz:we*_(.92,1.08),tiltX:_(-.02,.02),tiltZ:_(-.02,.02)}),!0},J=(B,G,re,ne,ce)=>{for(let I=0;I<G;I++){const se=G<=1?re:re+(ne-re)*I/(G-1),$=B.getPointAt(Math.min(.97,Math.max(.03,se))),we=B.getTangentAt(Math.min(.97,Math.max(.03,se))),ue=-we.z,ke=we.x;Je($.x+ue*ce,$.z+ke*ce,.84,1.18,3.2,"avenue"),Je($.x-ue*ce,$.z-ke*ce,.84,1.18,3.2,"avenue")}};J(d,7,.1,.9,5.8),J(u,6,.1,.88,5.8),J(f,6,.1,.88,5.8),J(g,4,.22,.86,5.4);const ae=[[72,32],[80,32],[72,42],[78,48],[46,62],[54,62],[62,62],[48,71],[56,71],[8,73],[18,73],[28,73],[-48,74],[-36,74],[-24,74],[-64,38],[-74,38],[-64,48],[-72,52],[-62,60],[-53,-74],[-53,-86],[-19.5,-74],[-19.5,-86],[66,-91],[74,-91],[84,-70],[88,-66],[34,-64.5],[22,-64.5],[-34,-66]];for(const[B,G]of ae){if(ie.length>=75)break;Je(B,G,.74,1.06,3.6,"town_garden")}for(let B=0;B<240&&ie.length<75;B++){const G=_(-96,94),re=_(-100,75);Je(G,re,.74,1.04,4.2,"town_garden")}const Ce=[[-64,-124],[-34,-128],[-12,-124],[24,-126],[52,-124],[82,-118],[-98,-116],[-122,-88],[-126,-54],[-126,4],[-124,42],[-96,86],[162,-115],[168,-74],[166,-12],[164,24],[160,68],[142,114],[188,-148],[195,-92],[198,-22],[192,42],[176,98],[92,152],[44,174],[-8,182],[-56,184],[-112,182],[-168,176],[-48,102],[28,102],[58,98],[-78,96]];for(const[B,G]of Ce)He(B,G,.9,1.38,8.2);const me=[[-175,-185,36],[-95,-195,38],[-25,-205,34],[58,-195,34],[185,-185,36],[205,-115,34],[210,-25,34],[208,60,36],[175,145,38],[110,195,36],[35,205,36],[-45,208,36],[-125,202,36],[-195,192,34],[-205,85,34],[-205,12,34],[-200,-78,36],[-180,-135,34],[-135,-142,28],[172,-142,28]];for(const[B,G,re]of me){let ne=0;for(let ce=0;ce<30&&ne<8&&X.length<220;ce++){const I=L()*Math.PI*2,se=Math.sqrt(L())*re;He(B+Math.cos(I)*se,G+Math.sin(I)*se,.78,1.38,8.6)&&ne++}}for(let B=0;B<950&&X.length<220;B++){const G=_(-242,242),re=_(-242,242);He(G,re,.78,1.38,9.2)}for(let B=0;B<168&&V.length<42;B++){const G=.03+B/167*.94,re=Math.min(l.length-1,Math.floor(G*(l.length-1))),ne=l[re],ce=B%2===0?1:-1,I=_(15,18),se=ne.x+ne.nxWest*ce*I+_(-.9,.9),$=ne.z+ne.nzWest*ce*I+_(-.9,.9);if(se<-244||se>244||$<-244||$>244||E(se,$)||w(se,$)<=6.5||R(se,$,1.5)||m(se,$)<6.5)continue;const we=c(se,$);if(we.dist<14.8||we.dist>18.2||!be(V,se,$,9.2))continue;const ue=j(se,$);if(!ue||ue.matName!=="SomersetRiverbank"&&ue.matName!=="SomersetGrass"||ue.y<-2.05||ue.y>-.15)continue;const ke=_(.86,1.28);V.push({x:se,y:ue.y-.1,z:$,rotY:L()*Math.PI*2,sx:ke*_(.92,1.08),sy:ke*_(.92,1.08),sz:ke*_(.92,1.08),tiltX:_(-.04,.04),tiltZ:_(-.04,.04)})}for(let B=0;B<260&&V.length<42;B++){const G=.03+L()*.94,re=Math.min(l.length-1,Math.floor(G*(l.length-1))),ne=l[re],ce=L()<.5?1:-1,I=_(14.9,18.1),se=ne.x+ne.nxWest*ce*I+_(-.8,.8),$=ne.z+ne.nzWest*ce*I+_(-.8,.8);if(se<-244||se>244||$<-244||$>244||E(se,$)||w(se,$)<=6.5||R(se,$,1.5)||m(se,$)<6.5)continue;const we=c(se,$);if(we.dist<14.8||we.dist>18.2||!be(V,se,$,7.6))continue;const ue=j(se,$);if(!ue||ue.matName!=="SomersetRiverbank"&&ue.matName!=="SomersetGrass"||ue.y<-2.05||ue.y>-.15)continue;const ke=_(.84,1.24);V.push({x:se,y:ue.y-.1,z:$,rotY:L()*Math.PI*2,sx:ke*_(.92,1.08),sy:ke*_(.92,1.08),sz:ke*_(.92,1.08),tiltX:_(-.04,.04),tiltZ:_(-.04,.04)})}const Ne=(B,G,re=.76,ne=1.45,ce=2.4,I=!1)=>{if(B<-244||B>244||G<-244||G>244)return!1;const se=w(B,G);if(I){if(se>-6||R(B,G,1.4))return!1}else if(se<=7||R(B,G,1.8)||E(B,G)||c(B,G).dist<17.2||m(B,G)<5.2)return!1;if(!be(he,B,G,ce))return!1;const $=j(B,G);if(!$||$.matName!=="SomersetGrass"||$.y<-.55||$.ny<.7)return!1;const we=_(re,ne);return he.push({x:B,y:$.y-.05,z:G,rotY:L()*Math.PI*2,sx:we*_(.9,1.15),sy:we*_(.85,1.1),sz:we*_(.9,1.15),tiltX:_(-.04,.04),tiltZ:_(-.04,.04)}),!0};for(const B of[d,u,f,g])for(let G=0;G<6&&he.length<32;G++){const re=.14+.76*G/5,ne=B.getPointAt(re),ce=B.getTangentAt(re),I=-ce.z,se=ce.x,$=_(6,8.2);Ne(ne.x+I*$,ne.z+se*$,.8,1.32,2.8,!1),Ne(ne.x-I*$,ne.z-se*$,.8,1.32,2.8,!1)}for(let B=0;B<260&&he.length<56;B++){const G=_(-95,93),re=_(-98,76);Ne(G,re,.68,1.08,3,!0)}for(let B=0;B<380&&he.length<120&&X.length>0;B++){const G=X[Math.floor(L()*X.length)],re=L()*Math.PI*2,ne=_(3.2,9.2);Ne(G.x+Math.cos(re)*ne,G.z+Math.sin(re)*ne,.78,1.48,2.6,!1)}for(let B=0;B<1100&&xe.length<150;B++){const G=.02+L()*.96,re=Math.min(l.length-1,Math.floor(G*(l.length-1))),ne=l[re],ce=L()<.5?1:-1,I=_(12.5,14.3),se=ne.x+ne.nxWest*ce*I+_(-.6,.6),$=ne.z+ne.nzWest*ce*I+_(-.6,.6);if(se<-245||se>245||$<-245||$>245||E(se,$))continue;const we=c(se,$);if(we.dist<12.4||we.dist>14.4||!be(xe,se,$,1.35))continue;const ue=j(se,$);if(!ue||ue.matName!=="SomersetRiverbank"||ue.y<-2.55||ue.y>-1.85)continue;const ke=_(.82,1.38);xe.push({x:se,y:ue.y-.03,z:$,rotY:L()*Math.PI*2,sx:ke*_(.88,1.14),sy:ke*_(.86,1.18),sz:ke*_(.88,1.14),tiltX:_(-.06,.06),tiltZ:_(-.06,.06)})}this.mountInstancedSpecies("tree_oak",X),this.mountInstancedSpecies("tree_cypress",ie),this.mountInstancedSpecies("tree_willow",V),this.mountInstancedSpecies("bush_hedgerow",he),this.mountInstancedSpecies("river_reeds",xe)}buildRiverAvonMesh(e,t,i){const n=e.getSpacedPoints(520),s=[];for(const M of n)M.x>=-249.5&&M.x<=249.5&&M.z>=-249.5&&M.z<=249.5&&s.push(M);if(s.length<4)return;const a=260,o=12,c=new Wr(s,!1,"centripetal",.5).getSpacedPoints(a),h=o+1,d=(a+1)*h,u=new Float32Array(d*3),f=new Float32Array(d*3),g=new Float32Array(d*2),v=[];let m=0;for(let M=0;M<=a;M++){const x=c[M];M>0&&(m+=Math.hypot(x.x-c[M-1].x,x.z-c[M-1].z));const R=c[Math.max(0,M-1)],E=c[Math.min(a,M+1)];let C=E.x-R.x,L=E.z-R.z;const _=Math.hypot(C,L)||1;C/=_,L/=_;const b=-L,P=C,D=m/18;for(let k=0;k<=o;k++){const Y=k/o,j=(Y-.5)*2*i,X=M*h+k;u[X*3]=Math.max(-249.8,Math.min(249.8,x.x+b*j)),u[X*3+1]=t,u[X*3+2]=Math.max(-249.8,Math.min(249.8,x.z+P*j)),f[X*3]=0,f[X*3+1]=1,f[X*3+2]=0,g[X*2]=Y,g[X*2+1]=D}}for(let M=0;M<a;M++)for(let x=0;x<o;x++){const R=M*h+x,E=(M+1)*h+x,C=(M+1)*h+(x+1),L=M*h+(x+1);v.push(R,L,E),v.push(L,C,E)}const p=new vt;p.setAttribute("position",new Mt(u,3)),p.setAttribute("normal",new Mt(f,3)),p.setAttribute("uv",new Mt(g,2)),p.setIndex(v),p.computeBoundingBox(),p.computeBoundingSphere(),this.riverAvonMat=S_(this.assets.causticsTex);const w=new Fe(p,this.riverAvonMat);w.name="RiverAvonWater",w.receiveShadow=!1,w.castShadow=!1,this.landscapeGroup.add(w)}mountInstancedSpecies(e,t){if(t.length===0)return;const i=this.assets.cloneModel(e);i.updateMatrixWorld(!0);const n=[];if(i.traverse(h=>{h instanceof Fe&&n.push(h)}),n.length===0)return;const s=new Oe,a=new y,o=new Qt,l=new oi(0,0,0,"YXZ"),c=new y;for(const h of n){const d=h.geometry.clone();h.matrixWorld.equals(new Oe)||d.applyMatrix4(h.matrixWorld);const u=new lu(d,h.material,t.length);u.name=`${e}_${h.name||"part"}`,u.castShadow=h.castShadow,u.receiveShadow=h.receiveShadow;for(let f=0;f<t.length;f++){const g=t[f];a.set(g.x,g.y,g.z),l.set(g.tiltX,g.rotY,g.tiltZ),o.setFromEuler(l),c.set(g.sx,g.sy,g.sz),s.compose(a,o,c),u.setMatrixAt(f,s)}u.instanceMatrix.needsUpdate=!0,u.computeBoundingSphere(),this.landscapeGroup.add(u)}}buildSubterraneanProps(){const e=this.assets.cloneModel("hypocaust_furnace");e.position.set(-46.15,dt,11.2),e.rotation.y=-Math.PI/2,this.subGroup.add(e),this.fireboxDoor=e.getObjectByName("FireboxDoor")??void 0,this.bellowsTop=e.getObjectByName("BellowsTop")??void 0,this.colliders.push({x:-46.15,z:11.2,r:1.15,yMin:dt-.5,yMax:dt+2.4}),this.colliders.push({x:34.3,z:-8.8,r:.95,yMin:Xt-.5,yMax:Xt+2.4});for(let s=0;s<6;s++){const a=this.assets.cloneModel("firewood_bundle"),o=Math.floor(s/3),l=s%3;a.position.set(-48.82+l*.42-o*.08,dt+.16+o*.25,8.8),a.rotation.y=s%2*.18-.08,this.subGroup.add(a)}const t=this.assets.cloneModel("linen_stand");t.position.set(-48.4,dt,14),t.rotation.y=Math.PI;for(let s=0;s<3;s++){const a=t.getObjectByName(`TowelStack_${s}`);a&&(a.visible=!1)}this.subGroup.add(t),this.colliders.push({x:-48.4,z:14,r:.62,yMin:dt-.5,yMax:dt+1.8});const i=this.assets.cloneModel("contract_scroll");i.position.set(-48.2,dt+.98,13.98),i.rotation.y=.4,this.subGroup.add(i),this.contractScrollMesh=i;const n=this.assets.cloneModel("tool_hemlock");n.position.set(-48.68,dt+.99,14.02),this.subGroup.add(n)}buildPools(){const e=new pt({color:9298127,transparent:!0,opacity:.72,roughness:.12});for(const f of nn){const g=f.maxX-f.minX,v=f.maxZ-f.minZ,m=(f.minX+f.maxX)*.5,p=(f.minZ+f.maxZ)*.5,w=!!f.circle,M=Nr(this.assets.causticsTex,f.waterStyle,w);M.uniforms.uTempNorm.value=Math.min(1,Math.max(0,(f.targetTemp-14)/34));let x;if(f.id==="east_womens_north")x=new vi(2.92,28,0,Math.PI);else if(f.id==="east_womens_south")x=new vi(1.92,28);else if(f.circle)x=new vi(f.circle.radius-.03,36);else if(f.id==="caldarium_west"){const _=v*.5-.03,b=Math.max(.1,(g-.06)*.5-_),P=new zo;P.absarc(b,0,_,-Math.PI/2,Math.PI/2,!1),P.absarc(-b,0,_,Math.PI/2,Math.PI*1.5,!1),P.closePath(),x=new Kr(P,20);const D=x.getAttribute("position"),k=x.getAttribute("uv");for(let Y=0;Y<D.count;Y++)k.setXY(Y,D.getX(Y)/(g-.06)+.5,D.getY(Y)/(v-.06)+.5);k.needsUpdate=!0}else x=new Nt(g-.06,v-.06,f.id==="impluvium"?32:18,f.id==="impluvium"?20:18);const R=new Fe(x,M);R.rotation.x=-Math.PI/2,R.position.set(f.circle?f.circle.cx:m,f.waterY,f.circle?f.circle.cz:p),this.upperGroup.add(R);let E;if(f.id==="east_womens_north"){const _=new vi(2.92,28,Math.PI,Math.PI);E=new Fe(_,M),E.rotation.x=-Math.PI/2,E.position.set(22.35,f.waterY,10.5),this.upperGroup.add(E)}else if(f.id==="east_womens_south"){const _=new vi(1.92,28);E=new Fe(_,M),E.rotation.x=-Math.PI/2,E.position.set(38.4,f.waterY,-9.8),this.upperGroup.add(E)}else if(f.id==="caldarium_west")for(const _ of[8.4,13]){const b=new Fe(new vi(1.4,22,Math.PI*.5,Math.PI),M);b.rotation.x=-Math.PI/2,b.position.set(-44.9,f.waterY,_);const P=new Fe(new Nt(.28,2.78,4,8),M);P.rotation.x=-Math.PI/2,P.position.set(-44.76,f.waterY,_),this.upperGroup.add(b,P),E||(E=b)}const C={id:f.id,roomId:f.roomId,name:f.name,clarity:f.id==="impluvium"?54:92,bloodLevel:0,temperature:f.targetTemp,valveOpen:f.id!=="impluvium",valveBroken:!1},L={rect:f,state:C,waterMesh:R,extraWaterMesh:E,waterMat:M};if(f.id==="impluvium"){const _=this.assets.cloneModel("lion_spout");_.position.set(-10.8,.78,-4.6),_.rotation.y=Math.PI*.25;const b=new Fe(new Yn(.055,.095,1.35,10),e);b.position.set(-10.44,.24,-4.24),b.rotation.order="YXZ",b.rotation.y=Math.PI*.25,b.rotation.x=.42,this.upperGroup.add(_,b),L.waterJet=b}else if(f.id==="frigidarium"){const _=this.assets.cloneModel("lion_spout");_.position.set(-26.85,.62,0),_.rotation.y=Math.PI/2;const b=new Fe(new Yn(.04,.068,.95,10),e);b.position.set(-26.48,.22,0),b.rotation.z=-.38,this.upperGroup.add(_,b),L.waterJet=b}else if(f.id==="tepidarium"){const _=this.assets.cloneModel("lion_spout");_.position.set(25.25,.62,0),_.rotation.y=-Math.PI/2;const b=new Fe(new Yn(.042,.072,.95,10),e);b.position.set(24.88,.22,0),b.rotation.z=.38,this.upperGroup.add(_,b),L.waterJet=b}if(f.id==="impluvium"||f.id==="frigidarium"||f.id==="tepidarium"||f.id==="east_womens_south"){const _=this.assets.cloneModel("aqueduct_valve");f.id==="impluvium"?(_.position.set(-12.6,z,-6.2),_.rotation.y=Math.PI*.25):f.id==="frigidarium"?(_.position.set(-17.8,z,-4.8),_.rotation.y=0):f.id==="tepidarium"?(_.position.set(18.1,z,5.2),_.rotation.y=Math.PI/2):(_.position.set(32.3,Re,-7),_.rotation.y=0),this.upperGroup.add(_),L.valveWheel=_.getObjectByName("ValveWheel")??_,this.interactables.push({id:`valve_${f.id}`,kind:"valve",label:`${f.name} Thermal Sluice Valve`,position:_.position.clone().add(new y(0,.65,0)),radius:2.35,refId:f.id})}this.pools.set(f.id,L)}this.sacredSpringWaterMat=Nr(this.assets.causticsTex,"sacred_spring_teal",!1),this.sacredSpringWaterMat.uniforms.uTempNorm.value=1,this.sacredSpringWaterMat.uniforms.uClarity.value=.88;const t=[[-30.5,-22.8],[-21,-23.4],[-14.8,-20.5],[-14.2,-14.2],[-17.8,-11.5],[-26.5,-11.4],[-31.4,-15.2],[-31.5,-20.2]],i=new zo;for(let f=t.length-1;f>=0;f--){const[g,v]=t[f];f===t.length-1?i.moveTo(g,-v):i.lineTo(g,-v)}i.closePath();const n=new Kr(i,4),s=n.getAttribute("position"),a=n.getAttribute("uv");for(let f=0;f<s.count;f++)a.setXY(f,(s.getX(f)- -31.5)/17.3,(s.getY(f)-11.4)/12);a.needsUpdate=!0;const o=new Fe(n,this.sacredSpringWaterMat);o.rotation.x=-Math.PI/2,o.position.set(0,hh,0),this.upperGroup.add(o);const l=new Fe(new Yn(.11,.16,1.05,10),e);l.position.set(-13.2,.15,-16.9),l.rotation.z=Math.PI*.42,this.upperGroup.add(l),this.springOverflowJet=l,this.latrineWaterMat=Nr(this.assets.causticsTex,"circular_aqua",!1),this.latrineWaterMat.uniforms.uTempNorm.value=.08,this.latrineWaterMat.uniforms.uClarity.value=.78;const c=cs-.24,h=cs+.025,d=[[-18.92,c,20.55,.42,4.65],[-16.6,c,22.84,4.7,.42],[-14.28,c,20.55,.42,4.65],[-18.18,h,20.48,.18,3.55],[-16.6,h,22.14,3.36,.18],[-15.02,h,20.48,.18,3.55]];for(const[f,g,v,m,p]of d){const w=new Fe(new Nt(m,p,8,2),this.latrineWaterMat);w.rotation.x=-Math.PI/2,w.position.set(f,g,v),this.upperGroup.add(w)}this.greatDrainWaterMat=Nr(this.assets.causticsTex,"lucas_warm",!1),this.greatDrainWaterMat.uniforms.uTempNorm.value=.52,this.greatDrainWaterMat.uniforms.uClarity.value=.72;const u=new Fe(new Nt(47.9,.92,40,2),this.greatDrainWaterMat);u.rotation.x=-Math.PI/2,u.position.set(11.65,hs+.08,-17),this.subGroup.add(u)}buildDoors(){const e=this.assets.materials.antiqueBronze,t=this.assets.materials.forgedIron;for(const i of g_){const n=i.rotY,s=new bt;s.position.set(i.x,i.y,i.z),s.rotation.y=n;let a,o,l;if(i.isEntranceGate){const h=i.width*.485,d=2.85,u=i.width*.5,f=g=>{const v=new bt;v.position.set(g*-u,0,0);const m=(p,w,M,x,R,E)=>{const C=new Fe(new Mn(p,w,M),E);C.position.set(g*x,R,0),C.castShadow=!0,C.receiveShadow=!0,v.add(C)};m(.1,d,.1,.05,d*.5,e),m(.1,d,.1,h-.05,d*.5,e),m(h,.12,.12,h*.5,.1,e),m(h,.12,.12,h*.5,1.45,e),m(h,.12,.12,h*.5,d-.06,e);for(let p=1;p<=5;p++)m(.045,d-.16,.045,h/6*p,d*.5,t);return v};a=f(1),o=f(-1),s.add(a,o)}else{const h=i.width/1.62,d=this.assets.cloneModel("roman_door_frame");d.scale.set(h,1,1),s.add(d),a=new bt,a.position.set(-.8*h,0,0);const u=this.assets.cloneModel("roman_door_leaf");u.scale.set(h,1,1),a.add(u),s.add(a),i.barrable&&(l=this.assets.cloneModel("door_bar"),l.scale.set(h,1,1),l.position.set(1.22*h,.92,.34),l.rotation.z=Math.PI/2-.14,s.add(l))}this.upperGroup.add(s);const c={spec:i,pivot:a,pivotRight:o,barMesh:l,open:!1,barred:!1,angle:0,targetAngle:0};if(this.doors.set(i.id,c),this.interactables.push({id:i.id,kind:"door",label:i.label,position:new y(i.x,i.y+1.3,i.z),radius:i.isEntranceGate?3.2:2.4,refId:i.id}),i.barrable){const h=i.width/1.62,d=Math.cos(n),u=Math.sin(n),f=.85*h,g=.42,v=i.x+f*d+g*u,m=i.z-f*u+g*d;this.interactables.push({id:`${i.id}_bar`,kind:"door_bar",label:`${i.label} Timber Bar`,position:new y(v,i.y+1.25,m),radius:2.35,refId:i.id})}}}buildPropsAndFixtures(){for(const[v,m]of v_)v===-22&&m===-38?this.colliders.push({x:v,z:m,r:1.55,yMin:Ue-.5,yMax:Ue+2.5}):v===9.5&&m===-32?this.colliders.push({x:v,z:m,r:3.1,yMin:Ue-.5,yMax:Ue+6.5}):(this.colliders.push({x:v,z:m,r:.62,yMin:-.5,yMax:4.5}),this.addContactShadow(v,z,m,.86,.86));this.colliders.push({x:0,z:-5.85,r:.68,yMin:-.5,yMax:2.5});for(const v of[-42.2,-39.4,-36.6,-33.8])this.colliders.push({x:-32.6,z:v,r:.44,yMin:Wt-.4,yMax:Wt+4.5});this.colliders.push({x:-34.5,z:-42.2,r:.44,yMin:Wt-.4,yMax:Wt+4.5}),this.colliders.push({x:-34.5,z:-33.8,r:.44,yMin:Wt-.4,yMax:Wt+4.5});for(let v=-11.5;v<=29.6;v+=3.4)this.colliders.push({x:Number(v.toFixed(2)),z:18.3,r:.3,yMin:-.5,yMax:3.5});const e=[{x:-26.8,y:z,z:-5.2,rotY:Math.PI*.25,scale:.85},{x:18,y:z,z:-5.2,rotY:Math.PI*.25,scale:.82},{x:-15.7,y:z,z:0,rotY:Math.PI/2,bust:!0,scale:.92},{x:15.7,y:z,z:0,rotY:-Math.PI/2,bust:!0,scale:.92}];for(const v of e){const m=this.assets.cloneModel(v.bust?"bust_imperial":"statue_classical");m.position.set(v.x,v.y,v.z),m.rotation.y=v.rotY,m.scale.setScalar(v.scale??.82),this.upperGroup.add(m),this.addContactShadow(v.x,v.y,v.z,.55,.55),this.colliders.push({x:v.x,z:v.z,r:.45,yMin:v.y-.4,yMax:v.y+2.5})}const t=this.assets.cloneModel("bust_imperial");t.position.set(2.55,Dt.topY,-12.45),t.rotation.y=-Math.PI*.22,this.upperGroup.add(t);const i=this.assets.cloneModel("linen_stand");i.position.set(1.45,Dt.topY,-11.95),i.rotation.y=0;for(let v=0;v<3;v++){const m=i.getObjectByName(`TowelStack_${v}`);m&&(m.visible=!1)}this.upperGroup.add(i);const n=this.assets.cloneModel("contract_scroll");n.position.set(1.45,Dt.topY+.98,-11.95),this.upperGroup.add(n),this.colliders.push({x:1.45,z:-11.95,r:.55,yMin:0,yMax:2});let s=0;for(const v of x_){const p=v.x>=Dt.minX&&v.x<=Dt.maxX&&v.z>=Dt.minZ&&v.z<=Dt.maxZ?Dt.topY:z,w=Math.cos(v.rotY),M=Math.sin(v.rotY),x=this.assets.cloneModel("cubby_rack");x.position.set(v.x,p,v.z),x.rotation.y=v.rotY,this.upperGroup.add(x),this.addContactShadow(v.x+M*.14,p,v.z+w*.14,Math.abs(w)>.5?.78:.48,Math.abs(w)>.5?.48:.78),this.colliders.push({x:v.x,z:v.z,r:.52,yMin:p-.5,yMax:p+2.5});for(let R=0;R<2;R++){const E=x.getObjectByName(`LootPurse_${R}`)??void 0;E&&(E.visible=!1);const C=`cubby_${v.index}_${R}`,L=R===0?-.36:.36,_=.45,b=new y(v.x+L*w+_*M,p+1.05,v.z-L*M+_*w),P={id:C,rackIndex:v.index,slotIndex:s++,ownerNpcId:null,hasLoot:!1,lootValue:0,looted:!1};this.cubbies.push({state:P,purseNode:E,worldPos:b}),this.interactables.push({id:C,kind:"cubby",label:`Apodyterium Changing Cubby #${s}`,position:b,radius:2.1,refId:C})}for(let R=2;R<6;R++){const E=x.getObjectByName(`LootPurse_${R}`);E&&(E.visible=!1)}}for(const v of Ps){const m=v.y,p=this.assets.cloneModel("bench_marble");p.position.set(v.benchX,m,v.benchZ),p.rotation.y=v.rotY,this.upperGroup.add(p),this.addContactShadow(v.benchX,m,v.benchZ,.55,1.15);const w=Math.sin(v.rotY),M=Math.cos(v.rotY),x=v.id==="alcove_oil_1"?1:-1,R=v.benchX+w*.68,E=v.benchZ+M*.68+x*.68,C=this.assets.cloneModel("amphora_oil");C.position.set(R,m,E),this.upperGroup.add(C),this.addContactShadow(R,m,E,.42,.42),this.colliders.push({x:R,z:E,r:.4,yMin:m-.5,yMax:m+1.3});const L=new Fe(new gl(.18,.28,16),new Ut({color:3725434,transparent:!0,opacity:.75,side:zt}));L.rotation.x=-Math.PI/2,L.position.set(R,m+.86,E),L.visible=!1,this.upperGroup.add(L);const _={id:v.id,x:R,z:E,poisoned:!1,poisonedByPlayer:!1};this.oilAlcoves.push({state:_,mesh:C,poisonGlow:L}),this.interactables.push({id:v.id,kind:"oil_amphora",label:"Campanian Bath Oil Amphora",position:new y(R,m+.75,E),radius:2.2,refId:v.id})}const a=this.assets.cloneModel("linen_stand");a.position.set(15.4,z,3.6),a.rotation.y=-Math.PI/2,this.upperGroup.add(a);for(let v=0;v<3;v++){const m=a.getObjectByName(`TowelStack_${v}`);m&&this.atriumLinenStacks.push(m)}this.addContactShadow(15.4,z,3.6,.92,.62),this.colliders.push({x:15.4,z:3.6,r:.62,yMin:-.5,yMax:1.5});const o=this.assets.cloneModel("linen_stand");o.position.set(32.8,z,10.4),o.rotation.y=Math.PI,this.upperGroup.add(o);for(let v=0;v<3;v++){const m=o.getObjectByName(`TowelStack_${v}`);m&&this.tepidariumLinenStacks.push(m)}this.addContactShadow(32.8,z,10.4,.92,.62),this.colliders.push({x:32.8,z:10.4,r:.62,yMin:-.5,yMax:1.5});const l=[new Q(.01,0),new Q(.32,0),new Q(.32,.08),new Q(.24,.13),new Q(.14,.24),new Q(.17,.44),new Q(.13,.62),new Q(.38,.72),new Q(.49,.84),new Q(.51,.9),new Q(.45,.91),new Q(.42,.84),new Q(.24,.76),new Q(.01,.74)],c=new Fe(new ia(l,24),this.assets.materials.polishedMarble);c.position.set(13.8,z,1.8),c.castShadow=!0,c.receiveShadow=!0;const h=new Fe(new vl(.47,.025,10,24),this.assets.materials.antiqueBronze);h.rotation.x=Math.PI/2,h.position.set(13.8,.9,1.8);const d=new Fe(new vi(.42,20),new pt({color:2523757,roughness:.14,metalness:.12}));d.rotation.x=-Math.PI/2,d.position.set(13.8,.85,1.8),this.upperGroup.add(c,h,d),this.addContactShadow(13.8,z,1.8,.62,.62),this.colliders.push({x:13.8,z:1.8,r:.52,yMin:-.5,yMax:1.3});const u=this.assets.cloneModel("tool_skimmer");u.position.set(-14.6,.72,4.8),u.rotation.x=Math.PI*.44,u.rotation.z=.18,this.upperGroup.add(u),this.skimmerWorldMesh=u;const f=this.assets.cloneModel("steam_damper");f.position.set(-44.1,Re+1.5,9.5),f.rotation.y=Math.PI/2,this.upperGroup.add(f),this.damperLever=f.getObjectByName("DamperLever")??void 0;const g=[[-13.4,z,-6.8],[13.4,z,-6.8],[-13.4,z,6.8],[13.4,z,6.8],[2.4,Dt.topY,-10.9],[-26.4,z,-8.4],[-34.2,Wt,-39.8],[-34.2,Wt,-36.2],[-30.5,Re,3.2],[-35.2,Re,13.7],[-41.5,Re,10.8],[38.6,Re,-4.2],[30.2,Re,2.8]];for(const[v,m,p]of g){const w=this.assets.cloneModel("brazier_iron");w.position.set(v,m,p),this.upperGroup.add(w),this.addContactShadow(v,m,p,.52,.52),this.addFlameBillboard(v,m+1.18,p,.36,!1),this.colliders.push({x:v,z:p,r:.34,yMin:m-.5,yMax:m+1.5})}this.addFlameBillboard(-22,Ue+2.15,-38,.58,!1),this.addFlameBillboard(-21.95,Ue+2.08,-37.95,.42,!1),this.syncLinenVisuals()}buildAtmosphericEffects(){this.skyDome=new M_,this.upperGroup.add(this.skyDome.mesh);const e=Lu();this.dustMotes=new w_(180,e),this.upperGroup.add(this.dustMotes.points),this.addFlameBillboard(-46.85,dt+.92,11.2,.72,!0),this.addFlameBillboard(34.3,Xt+.95,-10,.72,!0),this.greatBathSteam=new Ur(this.assets.steamPuffTex,{minX:-11,maxX:11,minZ:-4.8,maxZ:4.8,baseY:.02},20,2.6,[2.4,4.2]),this.upperGroup.add(this.greatBathSteam.group),this.sacredSpringSteam=new Ur(this.assets.steamPuffTex,{minX:-30,maxX:-15.2,minZ:-22.2,maxZ:-12.4,baseY:hh+.1},26,4.4,[2.8,4.6]),this.upperGroup.add(this.sacredSpringSteam.group),this.caldariumSteam=new Ur(this.assets.steamPuffTex,{minX:-44.2,maxX:-28.8,minZ:-5.4,maxZ:14.8,baseY:Re+.15},38,3.8,[2.6,4.6]),this.upperGroup.add(this.caldariumSteam.group),this.tepidariumSteam=new Ur(this.assets.steamPuffTex,{minX:20,maxX:39.8,minZ:-11,maxZ:5.8,baseY:Re+.08},24,2.8,[2,3.4]),this.upperGroup.add(this.tepidariumSteam.group);const t=42;this.sparkPositions=new Float32Array(t*3),this.sparkPhases=new Float32Array(t);for(let s=0;s<t;s++)this.sparkPhases[s]=Math.random();const i=new vt;i.setAttribute("position",new Mt(this.sparkPositions,3));const n=new ta({color:16749102,map:e,size:.15,transparent:!0,opacity:.92,alphaTest:.01,blending:Qn,depthWrite:!1});this.furnaceSparks=new dl(i,n),this.subGroup.add(this.furnaceSparks)}registerStaticInteractables(){this.interactables.push({id:"damper_caldarium",kind:"damper",label:"West Caldarium Steam Damper Vent",position:new y(-44.1,Re+1.5,9.5),radius:2.5,refId:"caldarium"},{id:"furnace_firebox",kind:"furnace",label:"SW West Furnace Firebox (S2)",position:new y(-47.05,dt+.95,11.2),radius:2.9,refId:"furnace"},{id:"furnace_bellows",kind:"bellows",label:"Hypocaust Draft Bellows",position:new y(-46.35,dt+.9,12.38),radius:2.5,refId:"bellows"},{id:"praefurnium_woodpile",kind:"woodpile",label:"Oak Firewood Stack",position:new y(-48.4,dt+.5,8.8),radius:2.4,refId:"woodpile"},{id:"linen_stand_atrium",kind:"linen_stand",label:"Great Bath Linen Service Stand",position:new y(15.4,.9,3.6),radius:2.35,refId:"atrium"},{id:"linen_stand_tepidarium",kind:"linen_stand",label:"Women's Apodyterium Linen Stand (Room D)",position:new y(32.8,.9,10.4),radius:2.35,refId:"tepidarium"},{id:"atrium_wash_basin",kind:"wash_basin",label:"Marble Labrum Rinse Basin",position:new y(13.8,.85,1.8),radius:2.25,refId:"wash_basin"},{id:"atrium_skimmer_rack",kind:"skimmer_rack",label:"Bronze Pool Skimmer",position:new y(-14.6,.9,4.8),radius:2.25,refId:"skimmer"},{id:"praefurnium_contracts",kind:"contract_table",label:"Wax-Sealed Roman Contract",position:new y(-48.2,dt+1,13.98),radius:2.35,refId:"contract"},{id:"praefurnium_hemlock",kind:"hemlock_stash",label:"Hidden Hemlock Apothecary Phial",position:new y(-48.68,dt+1,14.02),radius:2.2,refId:"hemlock"});for(const e of nn)this.interactables.push({id:`pool_${e.id}`,kind:"pool",label:e.name,position:new y((e.minX+e.maxX)*.5,e.waterY+.2,(e.minZ+e.maxZ)*.5),radius:Math.max(e.maxX-e.minX,e.maxZ-e.minZ)*.62+1.4,refId:e.id})}syncLinenVisuals(){this.atriumLinenStacks.forEach((e,t)=>{e.visible=t<Math.min(3,this.cleanLinenStock)}),this.tepidariumLinenStacks.forEach((e,t)=>{e.visible=t+3<this.cleanLinenStock})}spawnBloodStain(e,t,i,n,s=1.15){const a=`blood_${Date.now()}_${Math.floor(Math.random()*9999)}`,o=new Ut({map:this.assets.bloodDecalTex,transparent:!0,opacity:.92,depthWrite:!1,polygonOffset:!0,polygonOffsetFactor:-2}),l=new Fe(new Nt(s,s),o);l.rotation.x=-Math.PI/2,l.rotation.z=Math.random()*Math.PI*2,l.position.set(e,t+.015,i),(t<-1.5?this.subGroup:this.upperGroup).add(l);const c={id:a,x:e,y:t,z:i,roomId:n,size:s,cleanProgress:0};return this.bloodStains.push({data:c,mesh:l}),this.interactables.push({id:a,kind:"blood",label:"Bloodstain on Flagstone",position:new y(e,t+.1,i),radius:2,refId:a}),c}scrubBloodStain(e,t){const i=this.bloodStains.findIndex(a=>a.data.id===e);if(i<0)return!1;const n=this.bloodStains[i];n.data.cleanProgress=Math.min(1,n.data.cleanProgress+t);const s=1-n.data.cleanProgress;if(n.mesh.scale.setScalar(.35+s*.65),n.mesh.material.opacity=s*.92,n.data.cleanProgress>=1){n.mesh.parent?.remove(n.mesh),n.mesh.geometry.dispose(),n.mesh.material.dispose(),this.bloodStains.splice(i,1);const a=this.interactables.findIndex(o=>o.id===e);return a>=0&&this.interactables.splice(a,1),!0}return!1}clearAllBloodStains(){for(const e of this.bloodStains)e.mesh.parent?.remove(e.mesh),e.mesh.geometry.dispose(),e.mesh.material.dispose();this.bloodStains=[],this.interactables=this.interactables.filter(e=>e.kind!=="blood")}setDoorOpen(e,t){const i=this.doors.get(e);return!i||i.barred&&t?!1:(i.open=t,i.targetAngle=t?Math.PI*.56:0,!0)}setDoorBarred(e,t){const i=this.doors.get(e);if(!i||!i.spec.barrable)return!1;if(t&&(i.open=!1,i.targetAngle=0),i.barred=t,i.barMesh){const n=i.spec.width/1.62;t?(i.barMesh.position.set(0,1.28,.31),i.barMesh.rotation.set(0,0,0)):(i.barMesh.position.set(1.22*n,.92,.34),i.barMesh.rotation.set(0,0,Math.PI/2-.14))}return!0}isDoorBlocking(e,t,i,n,s){for(const a of this.doors.values()){if(a.open&&a.angle>.65||a.spec.isEntranceGate||Math.abs(s-a.spec.y)>1.65)continue;const o=a.spec.x,l=a.spec.z,c=a.spec.width*.55;if(Math.abs(a.spec.rotY)<.2){if(((t-l)*(n-l)<=0||Math.abs(n-l)<.34)&&Math.abs(i-o)<c)return!0}else if(((e-o)*(i-o)<=0||Math.abs(i-o)<.34)&&Math.abs(n-l)<c)return!0}return!1}update(e,t,i,n,s,a,o,l="atrium"){const c=o?o.y:0,h=o?o.x:0,d=o?o.z:0,u=c>6;this.setActiveLevel(l,c,h,d);for(const D of this.doors.values())D.angle+=(D.targetAngle-D.angle)*Math.min(1,e*7.5),D.pivot.rotation.y=D.angle,D.pivotRight&&(D.pivotRight.rotation.y=-D.angle);if(this.damperLever){const D=this.damperClosed?-1.05:.15;this.damperLever.rotation.z+=(D-this.damperLever.rotation.z)*Math.min(1,e*8)}if(this.fireboxDoor){this.fireboxOpenAnim=Math.max(0,this.fireboxOpenAnim-e*1.4);const D=this.fireboxOpenAnim>0?-1.45:0;this.fireboxDoor.rotation.y+=(D-this.fireboxDoor.rotation.y)*Math.min(1,e*8)}this.bellowsTop&&(this.bellowsPumpAnim=Math.max(0,this.bellowsPumpAnim-e*2.4),this.bellowsTop.rotation.x=Math.sin(this.bellowsPumpAnim*Math.PI)*.32);const f=s==="dawn"?.16:s==="dusk"?.9:.22+n*.66,g=Math.cos(f*Math.PI)*.34+.32,v=.78+Math.sin(f*Math.PI)*.14;this.sunDir.set(g,v,.36).normalize(),this.tmpVecA.set(h,0,d),this.updateSunShadowFocus(this.tmpVecA,u);let p=1,w=0;if(f<.25)this.sunLight.color.setRGB(1,.84,.56),this.sunLight.intensity=3.55,this.hemiLight.color.setRGB(.52,.7,.94),this.hemiLight.intensity=.32,p=.96;else if(f<.72)this.sunLight.color.setRGB(1,.92,.76),this.sunLight.intensity=3.9,this.hemiLight.color.setRGB(.58,.76,.96),this.hemiLight.intensity=.36,p=1.08;else{const D=Math.min(1,(f-.72)/.28);w=D,this.sunLight.color.setRGB(1,.56-D*.22,.3-D*.14),this.sunLight.intensity=2.6-D*1.9,this.hemiLight.color.setRGB(.32,.42,.68),this.hemiLight.intensity=.24-D*.09,p=.75-D*.55}const M=this.assets.lightingUniforms;M.uTime.value=t,M.uFurnaceHeat.value=i,M.uSunStrength.value=p,M.uDuskFactor.value=w,this.flameMat.uniforms.uTime.value=t,this.skyDome.update(t,this.sunDir,f),this.dustMotes.update(t,a!=="low");const x=this.sunLight.color,R=this.skyDome.material.uniforms.uZenithColor.value,E=this.skyDome.material.uniforms.uHorizonColor.value;this.riverAvonMat&&this.landscapeGroup.visible&&(this.riverAvonMat.uniforms.uTime.value=t,this.riverAvonMat.uniforms.uSunDir.value.copy(this.sunDir),this.riverAvonMat.uniforms.uSunColor.value.copy(x),this.riverAvonMat.uniforms.uSkyColor.value.copy(R),this.riverAvonMat.uniforms.uHorizonColor.value.copy(E));for(const D of this.pools.values())D.waterMat.uniforms.uTime.value=t,D.waterMat.uniforms.uClarity.value=D.state.clarity/100,D.waterMat.uniforms.uBlood.value=D.state.bloodLevel/100,D.waterMat.uniforms.uSunDir.value.copy(this.sunDir),D.waterMat.uniforms.uSunColor.value.copy(x),D.waterMat.uniforms.uSkyColor.value.copy(R),D.valveWheel&&D.state.valveOpen&&!D.state.valveBroken&&(D.valveWheel.rotation.z+=e*.45),D.waterJet&&(D.waterJet.visible=D.state.valveOpen&&!D.state.valveBroken,D.waterJet.visible&&(D.waterJet.scale.x=.92+Math.sin(t*18)*.08,D.waterJet.scale.z=.92+Math.cos(t*16)*.08));this.sacredSpringWaterMat.uniforms.uTime.value=t,this.sacredSpringWaterMat.uniforms.uSunDir.value.copy(this.sunDir),this.sacredSpringWaterMat.uniforms.uSunColor.value.copy(x),this.sacredSpringWaterMat.uniforms.uSkyColor.value.copy(R),this.springOverflowJet&&(this.springOverflowJet.scale.x=.9+Math.sin(t*20)*.1,this.springOverflowJet.scale.z=.9+Math.cos(t*18)*.1),this.latrineWaterMat&&(this.latrineWaterMat.uniforms.uTime.value=t*1.45,this.latrineWaterMat.uniforms.uSunDir.value.copy(this.sunDir),this.latrineWaterMat.uniforms.uSunColor.value.copy(x),this.latrineWaterMat.uniforms.uSkyColor.value.copy(R)),this.greatDrainWaterMat&&(this.greatDrainWaterMat.uniforms.uTime.value=t*1.35,this.greatDrainWaterMat.uniforms.uSunDir.value.copy(this.sunDir),this.greatDrainWaterMat.uniforms.uSunColor.value.copy(x),this.greatDrainWaterMat.uniforms.uSkyColor.value.copy(R));const C=a==="high"?1:a==="medium"?.65:.35;this.greatBathSteam.group.visible=!0,this.sacredSpringSteam.group.visible=!0,this.caldariumSteam.group.visible=!0,this.tepidariumSteam.group.visible=!0,this.greatBathSteam.update(e,this.climates.atrium.steamDensity,t,C),this.sacredSpringSteam.update(e,this.climates.sacred_spring.steamDensity,t,C),this.caldariumSteam.update(e,this.climates.caldarium.steamDensity,t,C);const L=Math.max(this.climates.tepidarium.steamDensity,this.climates.east_womens.steamDensity);this.tepidariumSteam.update(e,L,t,C);for(const D of this.oilAlcoves)D.poisonGlow.visible=D.state.poisoned,D.state.poisoned&&D.poisonGlow.scale.setScalar(.92+Math.sin(t*4.2)*.12);const _=.84+Math.sin(t*14.3)*.09+Math.cos(t*24.7)*.07,b=.84+Math.sin(t*13.1+1.8)*.09+Math.cos(t*22.3+.9)*.07;this.assets.materials.emberGlow.emissiveIntensity=.8+i*4.6*_,this.furnaceLight.intensity=(6+i*28)*_,this.furnaceLight.position.set(-47.35+Math.sin(t*7.8)*.06,dt+1.15+Math.cos(t*11.4)*.05,11.2+Math.sin(t*9.2)*.08),this.eastFurnaceLight.intensity=(5+i*24)*b,this.eastFurnaceLight.position.set(34.3+Math.sin(t*8.4+1.2)*.08,Xt+.95+Math.cos(t*10.6+.7)*.05,-10+Math.sin(t*7.2)*.06);const P=this.furnaceSparks.geometry.getAttribute("position");for(let D=0;D<this.sparkPhases.length;D++){this.sparkPhases[D]=(this.sparkPhases[D]+e*(.35+i*.85))%1;const k=this.sparkPhases[D];this.sparkPositions[D*3]=-46.9+Math.cos(t*1.9+D*2.3)*.32-k*.52,this.sparkPositions[D*3+1]=dt+.55+k*1.65,this.sparkPositions[D*3+2]=11.2+Math.sin(t*2.1+D*3.7)*.42}P.needsUpdate=!0,this.furnaceSparks.visible=i>.1}}const dh=["Marcus Fabius","Lucius Valerius","Titus Claudius","Publius Cornelius","Quintus Horatius","Sextus Aurelius","Gnaeus Domitius","Decimus Junius"],fh=["Aurelia Severa","Claudia Antonia","Flavia Domitilla","Julia Crispina","Valeria Prisca","Cornelia Sabina","Livia Drusilla","Octavia Minor"],ph=["Aulus Vettius (Silk Merchant)","Cassius Longinus (Wine Trader)","Numerius Popidius (Olive Magnate)","Flavius Sabinus (Spice Importer)"],mh=[{main:10166836,accent:14068055},{main:14195244,accent:8068652},{main:1994616,accent:13936730},{main:7088990,accent:14134884}],_t={gate:new y(-12.3,Ue,-38),precinct_e:new y(-16.5,Ue,-38),precinct_altar:new y(-19.5,Ue,-38),precinct_pronaos:new y(-33.4,Wt,-38),temple_cella_p0:new y(-35.4,Wt,-38),precinct_s:new y(-23.1,Ue,-26.2),spring_priest_p1:new y(-23.1,Ue,-23.7),plaza_gate:new y(-9.5,Ue,-38),plaza_tholos_w:new y(3.5,Ue,-32),plaza_tholos_s:new y(9.5,Ue,-24.5),plaza_market:new y(-5,Ue,-24.5),plaza_e_mid:new y(30,ii,-24.5),east_street_n:new y(42.6,ii,-14.5),east_street_se:new y(42.6,z,25.8),south_street_e2:new y(36.4,z,25.8),south_street_e0:new y(-23.8,z,25.8),spring_pass_e:new y(-18.8,z,-8.2),spring_pass_w:new y(-23.2,z,-8.8),great_nw:new y(-14.4,z,-8.2),great_n:new y(0,z,-8.2),great_ne:new y(14.4,z,-8.2),great_w:new y(-14.4,z,0),great_e:new y(14.4,z,0),great_sw:new y(-14.4,z,8.2),great_s:new y(0,z,8.2),great_se:new y(14.4,z,8.2),forecourt_n:new y(-23.3,z,12.2),vest_c:new y(-23.3,z,8.4),vest_w:new y(-26,z,8.2),vest_e:new y(-18.6,z,8.2),latrine_pass:new y(-17.4,z,14.8),latrine_floor:new y(-16.6,cs,19.8),gym_trigon:new y(-5,z,15.8),gym_c:new y(7.2,z,15.8),gym_wrestle:new y(18,z,15.8),gym_portico:new y(7.2,z,20.4),frig_sw:new y(-26,z,4.85),frig_se:new y(-18.6,z,4.85),frig_e:new y(-17.8,z,0),cald_door_e:new y(-26.8,z,4.85),cald_door_w:new y(-29.4,Re,4.85),west_l:new y(-32.8,Re,3.2),west_oblong:new y(-32.1,Re,-.8),west_lac_ante:new y(-33.2,Re,8.4),west_lac:new y(-35.2,Re,11.8),west_ante:new y(-41.8,z,3.2),west_bath:new y(-45.7,z,4.5),west_cald:new y(-41.5,Re,8.8),tep_nw:new y(18.2,z,-8.2),tep_w:new y(18.2,z,0),tep_sw:new y(18.2,z,8.2),tep_n:new y(22.35,z,-8.2),tep_s:new y(22.35,z,8.2),womens_d:new y(32.4,z,8.4),womens_se:new y(36.4,z,16.4),womens_e:new y(32.4,Re,3.2),womens_door_s:new y(34.4,Re,.8),womens_door_n:new y(34.4,Re,-1.6),womens_f:new y(34.4,Re,-5.4),praef_w:new y(-48.4,dt,11.2),praef_e_yard:new y(34.3,Xt,-14.5),praef_e:new y(34.3,Xt,-11.2),drain_e:new y(34.3,hs,-17),drain_w:new y(-10.5,hs,-17)},E_={precinct_altar_s:new y(-20,Ue,-34.8),precinct_altar_sw:new y(-25.6,Ue,-34.8),precinct_steps_bot:new y(-27.8,Ue,-38),plaza_nw:new y(-4,Ue,-38),plaza_tholos_n:new y(9.5,Ue,-40),plaza_steps_nw:new y(15,Ue,-39),plaza_steps_w:new y(15,Ue,-24.5),plaza_steps_e:new y(18.5,ii,-24.5),plaza_se:new y(42.6,ii,-20),east_street_mid:new y(42.6,z,4),south_street_mid:new y(8,z,25.8),south_street_sw:new y(-52.2,z,25.8),west_lane_s2:new y(-52.2,z,11.2),forecourt_s:new y(-23.8,z,21.8),gym_w:new y(-11.5,z,15.6),gym_e:new y(29.5,z,16.2),west_att_e:new y(-29.6,Re,8.2),west_oblong_door:new y(-32.1,Re,.1),west_ante_door:new y(-38,.32,1.4),west_bath_door:new y(-45.2,z,4.5),west_cald_door:new y(-41.9,.32,6.3),tep_se:new y(26.4,z,8.4),womens_d_w:new y(29.8,z,8.4),womens_d_e:new y(35.5,z,9.2),womens_f_plunge_w:new y(30.2,Re,-7.2),womens_f_plunge_e:new y(38.4,Re,-7.2)},Qi={..._t,...E_},C_=[["gate","precinct_e"],["precinct_e","precinct_altar"],["precinct_altar","precinct_altar_s"],["precinct_altar_s","precinct_altar_sw"],["precinct_altar_sw","precinct_steps_bot"],["precinct_steps_bot","precinct_pronaos"],["precinct_pronaos","temple_cella_p0",1,"priests_only"],["precinct_altar_s","precinct_s"],["precinct_s","spring_priest_p1",1,"priests_only"],["gate","plaza_gate"],["plaza_gate","plaza_nw"],["plaza_nw","plaza_market"],["plaza_market","plaza_tholos_s"],["plaza_nw","plaza_tholos_w"],["plaza_tholos_w","plaza_tholos_s"],["plaza_nw","plaza_tholos_n"],["plaza_tholos_n","plaza_steps_nw"],["plaza_steps_nw","plaza_steps_w"],["plaza_tholos_s","plaza_steps_w"],["plaza_steps_w","plaza_steps_e"],["plaza_steps_e","plaza_e_mid"],["plaza_e_mid","plaza_se"],["plaza_se","east_street_n"],["east_street_n","east_street_mid"],["east_street_mid","east_street_se"],["east_street_se","south_street_e2"],["south_street_e2","south_street_mid"],["south_street_mid","south_street_e0"],["south_street_e0","south_street_sw"],["south_street_sw","west_lane_s2"],["south_street_e0","forecourt_s"],["forecourt_s","forecourt_n"],["forecourt_n","vest_c"],["vest_c","vest_w"],["vest_c","vest_e"],["vest_e","latrine_pass"],["latrine_pass","latrine_floor"],["latrine_pass","gym_w"],["gym_w","gym_trigon"],["gym_trigon","gym_c"],["gym_c","gym_wrestle"],["gym_wrestle","gym_e"],["gym_c","gym_portico"],["gym_e","womens_se"],["south_street_e2","womens_se"],["great_nw","great_n"],["great_n","great_ne"],["great_nw","great_w"],["great_w","great_sw"],["great_ne","great_e"],["great_e","great_se"],["great_sw","great_s"],["great_s","great_se"],["great_nw","spring_pass_e"],["spring_pass_e","spring_pass_w"],["great_sw","vest_e"],["great_ne","tep_nw"],["great_se","tep_sw"],["vest_w","frig_sw"],["vest_e","frig_se"],["frig_se","frig_e"],["frig_sw","cald_door_e"],["cald_door_e","cald_door_w"],["cald_door_w","west_l"],["vest_w","west_att_e"],["west_att_e","west_lac_ante"],["west_l","west_oblong_door"],["west_oblong_door","west_oblong"],["west_l","west_lac_ante"],["west_lac_ante","west_lac"],["west_l","west_ante_door"],["west_ante_door","west_ante"],["west_ante","west_bath_door"],["west_bath_door","west_bath"],["west_ante","west_cald_door"],["west_cald_door","west_cald"],["west_cald","west_lac_ante"],["tep_nw","tep_w"],["tep_w","tep_sw"],["tep_nw","tep_n"],["tep_sw","tep_s"],["tep_s","tep_se"],["tep_se","womens_d_w"],["womens_d_w","womens_d"],["womens_d","womens_d_e"],["womens_d_e","womens_se"],["womens_d","womens_e"],["womens_e","womens_door_s"],["womens_door_s","womens_door_n"],["womens_door_n","womens_f"],["womens_f","womens_f_plunge_w"],["womens_f","womens_f_plunge_e"],["west_lane_s2","praef_w",1,"staff_only"],["east_street_n","praef_e_yard",1,"staff_only"],["praef_e_yard","praef_e",1,"staff_only"],["praef_e_yard","drain_e",1,"staff_only"],["drain_e","drain_w",1,"staff_only"]],jr=new Map;for(const r of Object.keys(Qi))jr.set(r,[]);for(const[r,e,t,i]of C_){const n=Qi[r],s=Qi[e];if(!n||!s)continue;const a=n.distanceTo(s)*(t??1),o=i??"public";jr.get(r).push({to:e,cost:a,access:o}),jr.get(e).push({to:r,cost:a,access:o})}function R_(r,e){return r==="public"?!0:r==="priests_only"?e==="priest":r==="staff_only"?e==="staff":!1}function gh(r){const{x:e,y:t,z:i}=r,n=_i(e,t,i);if(n==="tunnel"||t<-1.65)return{zone:"north_drain",candidates:["drain_e","drain_w"]};if(n==="praefurnium")return e<0?{zone:"praef_sw",candidates:["praef_w"]}:{zone:"praef_ne",candidates:["praef_e_yard","praef_e"]};switch(n){case"temple_precinct":return e<-34.7?{zone:"temple_cella",candidates:["temple_cella_p0"]}:e<-31.5&&t>2?{zone:"temple_pronaos",candidates:["precinct_pronaos"]}:i>-29?{zone:"temple_south",candidates:["precinct_s","precinct_altar_s"]}:{zone:"temple_court",candidates:["gate","precinct_e","precinct_altar","precinct_altar_s","precinct_altar_sw","precinct_steps_bot"]};case"north_plaza":return e>40.7&&i>-18.5?{zone:"east_street_n",candidates:["east_street_n","plaza_se"]}:e>16.8?{zone:"plaza_east",candidates:["plaza_steps_e","plaza_e_mid","plaza_se"]}:e<-1?{zone:"plaza_west",candidates:["plaza_gate","plaza_nw","plaza_market"]}:{zone:"plaza_tholos",candidates:["plaza_tholos_w","plaza_tholos_s","plaza_tholos_n","plaza_steps_nw","plaza_steps_w"]};case"sacred_spring":return i<-15?{zone:"spring_priest_ledge",candidates:["spring_priest_p1"]}:{zone:"spring_passage",candidates:["spring_pass_e","spring_pass_w"]};case"atrium":return{zone:"atrium_main",candidates:["great_nw","great_n","great_ne","great_w","great_e","great_sw","great_s","great_se"]};case"frigidarium":return{zone:"frig_main",candidates:["frig_sw","frig_se","frig_e","cald_door_e"]};case"caldarium":return e<-44.9?{zone:"west_bath",candidates:["west_bath","west_bath_door"]}:e<=-38&&i>=6.3?{zone:"west_cald",candidates:["west_cald","west_cald_door"]}:e<=-38?{zone:"west_ante",candidates:["west_ante","west_ante_door","west_bath_door","west_cald_door"]}:i<.1?{zone:"west_oblong",candidates:["west_oblong","west_oblong_door"]}:i>=10.5?{zone:"west_lac",candidates:["west_lac","west_lac_ante"]}:i>=6.3?{zone:"west_lac_ante",candidates:["west_lac_ante","west_att_e"]}:{zone:"west_l",candidates:["cald_door_w","west_l","west_oblong_door","west_ante_door"]};case"south_gym":return e>40.7?{zone:"east_street",candidates:["east_street_n","east_street_mid","east_street_se"]}:e<-50.6?{zone:"west_lane",candidates:["west_lane_s2","south_street_sw"]}:i>23.4?{zone:"south_street",candidates:["south_street_e2","south_street_mid","south_street_e0","south_street_sw"]}:e<-16.8&&i<10.5?{zone:"vestibule",candidates:["vest_c","vest_w","vest_e"]}:e<-19.5?{zone:"forecourt",candidates:["forecourt_n","forecourt_s"]}:e<-13.7&&i>17.5?{zone:"latrine_floor",candidates:["latrine_floor","latrine_pass"]}:e<-13.7?{zone:"latrine_pass",candidates:["latrine_pass"]}:i>18.3?{zone:"gym_portico",candidates:["gym_portico"]}:{zone:"gym_yard",candidates:["gym_w","gym_trigon","gym_c","gym_wrestle","gym_e"]};case"tepidarium":return{zone:"tepidarium",candidates:["tep_nw","tep_w","tep_sw","tep_n","tep_s","tep_se"]};case"east_womens":return i<-.4?{zone:"womens_f",candidates:["womens_door_n","womens_f","womens_f_plunge_w","womens_f_plunge_e"]}:i<6.5?{zone:"womens_e",candidates:["womens_e","womens_door_s"]}:i<11.5?{zone:"womens_d",candidates:["womens_d_w","womens_d","womens_d_e"]}:{zone:"womens_se",candidates:["womens_se"]};default:return{zone:"atrium_main",candidates:["great_n","great_s","great_w","great_e"]}}}class I_{npcs=[];assets;world;sound;scene;idCounter=1;nameIdx=0;femaleNameIdx=0;onGuestPaid;onWitnessEscaped;onNpcDied;onGuardCaughtRedHanded;onGuardFoundMinor;onToast;constructor(e,t,i,n){this.scene=e,this.assets=t,this.world=i,this.sound=n}clearAllExceptPermanent(){const e=[];for(const t of this.npcs)t.role==="gaius"?e.push(t):this.scene.remove(t.root);this.npcs=e}applyFemaleStyling(e,t){e.scale.set(.94,.93,.94);const i=mh[t%mh.length],n=s=>{if(!(s instanceof pt))return s;const a=(s.name||"").toLowerCase();if(a.includes("skin")||a.includes("hair")||a.includes("leather")||a.includes("bronze")||a.includes("brass")||a.includes("gold")||a.includes("wood")||a.includes("parchment")||a.includes("steel")||a.includes("lorica")||a.includes("crest")||a.includes("carnelian")||a.includes("eye")||!(a.includes("linen")||a.includes("sash")||a.includes("saffron")||a.includes("ochre")||a.includes("burgundy")||a.includes("wool")||a.includes("tunic")||a.includes("purple")||a.includes("mantle")||a.includes("apron")||a.includes("cloth")||a.includes("toga")||a.includes("stola")))return s;const l=s.clone(),c=a.includes("sash")||a.includes("burgundy")||a.includes("purple")||a.includes("mantle")||a.includes("apron");return l.color.setHex(c?i.accent:i.main),l};e.traverse(s=>{s instanceof Fe&&(Array.isArray(s.material)?s.material=s.material.map(n):s.material&&(s.material=n(s.material)))})}spawnNpc(e,t,i,n,s){const a={gaius:"char_gaius",plebeian:"char_plebeian",merchant:"char_merchant",senator:"char_senator",servus:"char_servus",guard:"char_guard"},o=s?.gender??"male",l=o==="female"&&e==="plebeian"?"char_merchant":a[e],c=this.assets.cloneCharacter(l);o==="female"&&this.applyFemaleStyling(c.scene,this.femaleNameIdx);const h=new bt;h.add(c.scene);const d=new Ut({map:this.assets.contactShadowTex,transparent:!0,opacity:.85,depthWrite:!1,polygonOffset:!0,polygonOffsetFactor:-1}),u=new Fe(new Nt(.92,.92),d);u.rotation.x=-Math.PI/2,u.position.y=.016,h.add(u);const f=c.scene.getObjectByName("Head")??void 0;h.position.set(t,i,n),this.scene.add(h);const g=new cx(c.scene),v=new Map;for(const w of c.animations){const M=g.clipAction(w);w.name==="collapse"&&(M.setLoop(Fh,1),M.clampWhenFinished=!0),v.set(w.name,M)}const m=e==="gaius"?"Gaius the Architect":e==="senator"?"Senator Marcus Crassus":e==="servus"?`Servus ${s?.servusIndex===1?"Tiro":"Felix"}`:e==="guard"?`Watch Optio ${this.idCounter}`:o==="female"?fh[this.femaleNameIdx++%fh.length]:e==="merchant"?ph[this.nameIdx++%ph.length]:dh[this.nameIdx++%dh.length],p={id:`npc_${this.idCounter++}`,name:s?.name??m,role:e,gender:o,activityFocus:s?.activityFocus,modelName:l,root:h,visualRoot:c.scene,contactShadow:u,headBone:f,mixer:g,actions:v,currentClip:"",position:new y(t,i,n),yaw:s?.yaw??(e==="gaius"?0:-Math.PI/2),roomId:_i(t,i,n),state:e==="gaius"?"idle":e==="servus"?"working":e==="guard"?"inspecting":"walking",stateTimer:4+Math.random()*5,exercisePhase:Math.random()*Math.PI*2,path:[],moveSpeed:e==="guard"?2.55:e==="servus"?2.7:2.1,satisfaction:e==="senator"?72:e==="merchant"?76:82,heatStress:0,poisonTimer:0,poisoned:!1,entryFeePaid:!!s?.isAmbient,groomed:!1,wantsGrooming:e==="merchant"||e==="senator"||Math.random()<.48,assignedCubbyId:null,targetPoolId:null,targetAlcoveId:null,targetActivity:null,purseValue:e==="senator"?140:e==="merchant"?55:e==="plebeian"?22:12,corpseLooted:!1,deathCause:"none",awareness:0,witnessedCrime:null,discoveredEvidence:new Set,servusOrder:s?.servusOrder,servusIndex:s?.servusIndex,isContractTarget:s?.isContractTarget,isAmbient:s?.isAmbient};return h.rotation.y=p.yaw,this.playClip(p,"idle"),this.npcs.push(p),e==="plebeian"||e==="merchant"||e==="senator"?this.assignGuestInitialPlan(p):e==="guard"?this.assignGuardPatrol(p):e==="servus"&&this.sendServusToOrder(p,p.servusOrder??"atrium"),p}playClip(e,t){if(e.currentClip===t)return;const i=e.actions.get(t)??e.actions.get("idle");if(!i)return;const n=e.actions.get(e.currentClip);i.reset().fadeIn(.22).play(),n&&n!==i&&n.fadeOut(.22),e.currentClip=t}getAccessLevel(e){return e.role==="servus"?"staff":e.activityFocus==="priest"?"priest":"public"}getNearestPublicExit(e){const t=_i(e.x,e.y,e.z);return t==="temple_precinct"||t==="north_plaza"?_t.gate.clone():e.x>16?_t.south_street_e2.clone():_t.south_street_e0.clone()}assignGuestInitialPlan(e){if(e.activityFocus==="gym"){this.sendToGymActivity(e,!0);return}if(e.activityFocus==="priest"){this.sendToPriestDuty(e,!0);return}if(e.activityFocus==="worship"){this.sendToTempleWorship(e,!0);return}if(e.activityFocus==="plaza"){this.sendToPlazaStroll(e,!0);return}if(e.activityFocus==="spring_view"){this.sendToSpringViewing(e,!0);return}if(!e.isAmbient){const n=e.role==="senator"?40:e.role==="merchant"?24:12;e.entryFeePaid=!0,this.onGuestPaid?.(n,0,e.name)}if(e.isAmbient){this.pickNextBathingActivity(e);return}const i=this.world.cubbies.find(n=>!n.state.ownerNpcId&&!n.state.hasLoot&&(e.gender==="female"?n.state.rackIndex>=1:n.state.rackIndex===0))??this.world.cubbies.find(n=>!n.state.ownerNpcId&&!n.state.hasLoot);if(i){i.state.ownerNpcId=e.id,e.assignedCubbyId=i.state.id,e.state="changing";let n;i.state.rackIndex===1?n=new y(30.6,z,i.worldPos.z):i.state.rackIndex===2?n=new y(38,z,i.worldPos.z):n=new y(i.worldPos.x,Dt.topY,-11.25),e.path=this.buildPathTo(e.position,n,this.getAccessLevel(e))}else this.pickNextBathingActivity(e)}sendToGymActivity(e,t=!1){e.targetPoolId=null,e.targetAlcoveId=null,e.targetActivity="gym";const i=["trigon","wrestle","portico"];let n;if(t)e.position.x>8&&e.position.z>13.8?n="wrestle":e.position.x<4&&e.position.z>13.8?n="trigon":n=i[Math.floor(Math.random()*i.length)];else{const a=i.filter(o=>o!==e.exerciseStation);n=a[Math.floor(Math.random()*a.length)]}e.exerciseStation=n;let s;n==="trigon"?s=new y(-5+(Math.random()-.5)*6,z,15.8+(Math.random()-.5)*1.6):n==="wrestle"?s=new y(18+(Math.random()-.5)*9,z,15.8+(Math.random()-.5)*1.6):s=new y(7.2+(Math.random()-.5)*16,z,20.2+(Math.random()-.5)*.8),t&&e.position.distanceTo(s)<4?(e.path=[],e.state="exercising",e.stateTimer=16+Math.random()*10,this.playClip(e,n==="portico"?"idle":"work_chore")):(e.state="walking",e.path=this.buildPathTo(e.position,s,this.getAccessLevel(e)),e.stateTimer=16+Math.random()*10)}sendToTempleWorship(e,t=!1){e.targetPoolId=null,e.targetAlcoveId=null,e.targetActivity="worship";const i=[new y(-19.5,Ue,-37.2),new y(-19.5,Ue,-38.8),new y(-18.4,Ue,-36.2),new y(-18.4,Ue,-39.8)],n=i[Math.floor(Math.random()*i.length)].clone();n.x+=(Math.random()-.5)*.6,n.z+=(Math.random()-.5)*.6,t&&e.position.distanceTo(n)<3.4?(e.path=[],e.state="worshipping",e.yaw=-Math.PI/2,e.stateTimer=18+Math.random()*12,this.playClip(e,"idle")):(e.state="walking",e.path=this.buildPathTo(e.position,n,"public"),e.stateTimer=18+Math.random()*12)}sendToPriestDuty(e,t=!1){e.targetPoolId=null,e.targetAlcoveId=null,e.targetActivity="priest";const i=[new y(-23.1,Ue,-23.7),new y(-19.8,Ue,-38),new y(-34.8,Wt,-38)],n=i[Math.floor(Math.random()*i.length)].clone();t&&e.position.distanceTo(n)<3?(e.path=[],e.state="worshipping",e.yaw=n.z>-25?0:-Math.PI/2,e.stateTimer=18+Math.random()*12,this.playClip(e,"idle")):(e.state="walking",e.path=this.buildPathTo(e.position,n,"priest"),e.stateTimer=18+Math.random()*12)}sendToSpringViewing(e,t=!1){e.targetPoolId=null,e.targetAlcoveId=null,e.targetActivity="spring_view";const i=[new y(-24.4,z,-9.2),new y(-22.1,z,-9.2),new y(-19.8,z,-9.2)],n=i[Math.floor(Math.random()*i.length)].clone();n.x+=(Math.random()-.5)*.4,t&&e.position.distanceTo(n)<2.6?(e.path=[],e.state="worshipping",e.yaw=Math.PI,e.stateTimer=14+Math.random()*8,this.playClip(e,"idle")):(e.state="walking",e.path=this.buildPathTo(e.position,n,"public"),e.stateTimer=14+Math.random()*8)}sendToPlazaStroll(e,t=!1){e.targetPoolId=null,e.targetAlcoveId=null,e.targetActivity="plaza";const i=[new y(3.5,Ue,-32),new y(9.5,Ue,-24.5),new y(9.5,Ue,-40),new y(-5,Ue,-24.5),new y(-6,Ue,-34),new y(24,ii,-26),new y(-9.5,Ue,-37.2)],n=i[Math.floor(Math.random()*i.length)].clone();n.x+=(Math.random()-.5)*1,n.z+=(Math.random()-.5)*1,t&&e.position.distanceTo(n)<3?(e.path=[],e.state="worshipping",e.yaw=Math.atan2(9.5-e.position.x,-32-e.position.z),e.stateTimer=14+Math.random()*10,this.playClip(e,"idle")):(e.state="walking",e.path=this.buildPathTo(e.position,n,this.getAccessLevel(e)),e.stateTimer=14+Math.random()*10)}samplePoolTarget(e){let t,i;if(e.id==="east_womens_north"&&e.circle){const o=-Math.PI+.35+Math.random()*(Math.PI-.7),l=.65+Math.random()*(e.circle.radius-1.35);t=e.circle.cx+Math.cos(o)*l,i=e.circle.cz+Math.sin(o)*l}else if(e.circle){const o=Math.random()*Math.PI*2,l=Math.max(.3,Math.min(e.circle.radius-.85,.45+Math.random()*(e.circle.radius-1.25)));t=e.circle.cx+Math.cos(o)*l,i=e.circle.cz+Math.sin(o)*l}else if(e.id==="impluvium")t=(Math.random()-.5)*16,i=(Math.random()-.5)*6.4;else{const o=Math.max(.6,e.maxX-e.minX-1.4),l=Math.max(.6,e.maxZ-e.minZ-1.4);t=(e.minX+e.maxX)*.5+(Math.random()-.5)*o*.72,i=(e.minZ+e.maxZ)*.5+(Math.random()-.5)*l*.72}const n=e.roomId==="caldarium"&&e.id==="caldarium_west"||e.roomId==="east_womens"?Re:z;let s=e.floorY+(n-e.floorY)*.14;const a=Ru.find(o=>o.roomId===e.roomId&&t>=o.minX&&t<=o.maxX&&i>=o.minZ&&i<=o.maxZ);return a&&(s=Iu(a,t,i)),new y(t,s,i)}sendToPool(e,t){const i=nn.find(n=>n.id===t)??nn[0];e.targetPoolId=i.id,e.targetAlcoveId=null,e.targetActivity="bath",e.state="walking",e.path=this.buildPathTo(e.position,this.samplePoolTarget(i),this.getAccessLevel(e)),e.stateTimer=22+Math.random()*14}pickNextBathingActivity(e){const t=Math.random(),i=this.world.doors.get("door_caldarium"),n=!(i&&i.barred),s=this.world.doors.get("door_womens_caldarium"),a=!(s&&s.barred);if(e.activityFocus==="priest"){this.sendToPriestDuty(e,!1);return}if(e.activityFocus==="gym"){e.roomId==="south_gym"&&t<.3?this.sendToPool(e,Math.random()<.6?"frigidarium":"impluvium"):this.sendToGymActivity(e,!1);return}if(e.activityFocus==="worship"){t<.72?this.sendToTempleWorship(e,!1):this.sendToPlazaStroll(e,!1);return}if(e.activityFocus==="plaza"){t<.76?this.sendToPlazaStroll(e,!1):this.sendToTempleWorship(e,!1);return}if(e.gender==="female"){if(e.wantsGrooming&&!e.groomed&&t<.36){const l=Ps.filter(h=>h.id==="alcove_oil_1"||h.id==="alcove_oil_2"),c=l[Math.floor(Math.random()*l.length)]??Ps[0];e.targetAlcoveId=c.id,e.targetPoolId=null,e.targetActivity="bath",e.state="walking",e.path=this.buildPathTo(e.position,new y(c.benchX,c.y,c.benchZ),"public"),e.stateTimer=28;return}if(a&&t<.56){this.sendToPool(e,"east_womens_south");return}if(t<.68){this.sendToSpringViewing(e,!1);return}const o=Math.random();o<.36?this.sendToPool(e,"tepidarium"):o<.68?this.sendToPool(e,"east_womens_north"):this.sendToPool(e,"impluvium");return}if(n&&e.wantsGrooming&&!e.groomed&&t<.3){const o=Ps.find(l=>l.id==="alcove_oil_3")??Ps[0];e.targetAlcoveId=o.id,e.targetPoolId=null,e.targetActivity="bath",e.state="walking",e.path=this.buildPathTo(e.position,new y(o.benchX,o.y,o.benchZ),"public"),e.stateTimer=28;return}if(n&&(e.role==="senator"||t<.54)){const o=Math.random();if(o<.42)this.sendToPool(e,"caldarium_west");else if(o<.78)this.sendToPool(e,"caldarium_east");else{e.targetPoolId=null,e.targetAlcoveId=null,e.targetActivity="bath",e.state="walking";const l=new y(_t.west_lac.x+(Math.random()-.5)*1.4,Re,_t.west_lac.z+(Math.random()-.5)*1);e.path=this.buildPathTo(e.position,l,"public"),e.stateTimer=20+Math.random()*12}return}if(t<.66){this.sendToSpringViewing(e,!1);return}if(e.role!=="senator"&&t<.8){this.sendToGymActivity(e,!1);return}this.sendToPool(e,Math.random()<.52?"impluvium":"frigidarium")}sendServusToOrder(e,t){e.servusOrder=t,e.state="working";const i={atrium:new y(14,z,8.2),tepidarium:new y(18.2,z,2.2),frigidarium:new y(-18.6,z,4.85),praefurnium:new y(-48.4,dt,11.2),wait:new y(8.5,z,8.2)};e.path=this.buildPathTo(e.position,i[t],"staff")}assignGuardPatrol(e){e.state="inspecting",e.guardInspectPoints=[_t.vest_c.clone(),_t.great_sw.clone(),_t.great_n.clone(),_t.great_se.clone(),_t.tep_s.clone(),_t.womens_d.clone(),_t.womens_e.clone(),_t.womens_se.clone(),_t.gym_c.clone(),_t.frig_sw.clone(),_t.west_l.clone(),_t.south_street_e0.clone()],e.path=this.buildPathTo(e.position,e.guardInspectPoints.shift(),"public")}buildPathTo(e,t,i="public"){const n=gh(e),s=gh(t);if(n.zone===s.zone){const v=Math.hypot(e.x-t.x,e.z-t.z);if(!(n.zone==="atrium_main"||n.zone==="frig_main"||n.zone==="tepidarium"||n.zone==="temple_court"||n.zone==="plaza_tholos")||v<=4||t.y<-.3)return[t.clone()]}const a=(v,m)=>{let p=m[0],w=1/0;for(const M of m){const x=Qi[M];if(!x)continue;const R=v.distanceTo(x);R<w&&(w=R,p=M)}return p},o=a(e,n.candidates),l=a(t,s.candidates);if(o===l){const v=[];return e.distanceTo(Qi[o])>.75&&v.push(Qi[o].clone()),v.push(t.clone()),v}const c=new Map,h=new Map,d=new Set(Object.keys(Qi));for(c.set(o,0);d.size>0;){let v=null,m=1/0;for(const w of d){const M=c.get(w);M!==void 0&&M<m&&(m=M,v=w)}if(v===null||v===l)break;d.delete(v);const p=jr.get(v);if(p)for(const w of p){if(!d.has(w.to)||!R_(w.access,i))continue;const M=m+w.cost,x=c.get(w.to);(x===void 0||M<x)&&(c.set(w.to,M),h.set(w.to,v))}}if(!h.has(l))return[];const u=[];let f=l;for(;f!==void 0;)u.push(f),f=h.get(f);u.reverse();const g=[];for(let v=0;v<u.length;v++){const m=Qi[u[v]];v===0&&e.distanceTo(m)<.7||v===u.length-1&&t.distanceTo(m)<.65||g.push(m.clone())}return g.push(t.clone()),g}killNpc(e,t){if(!(e.state==="dead"||e.state==="dragged"||e.state==="incinerated")){if(e.state="dead",e.deathCause=t,e.path=[],e.visualRoot.position.y=0,this.playClip(e,"dead_prone"),t==="blade"){const i=Array.from(this.world.pools.values()).find(n=>wl(n.rect,e.position.x,e.position.z)&&e.position.y>-1.6);i?i.state.bloodLevel=Math.min(100,i.state.bloodLevel+65):this.world.spawnBloodStain(e.position.x,e.position.y,e.position.z,e.roomId,1.35)}this.onNpcDied?.(e)}}triggerPoisonOnNpc(e){e.poisoned||e.state==="dead"||e.state==="incinerated"||(e.poisoned=!0,e.poisonTimer=14+Math.random()*5)}incinerateNpc(e){e.state="incinerated",e.root.visible=!1,this.sound.playFurnaceWhoosh()}canNpcSeePoint(e,t,i=!1,n=1){if(e.state==="dead"||e.state==="dragged"||e.state==="incinerated"||e.state==="gone"||Math.abs(e.position.y-t.y)>2.2)return 0;const s=t.x-e.position.x,a=t.z-e.position.z,o=Math.hypot(s,a);if(o>15)return 0;const l=_i(t.x,t.y,t.z);if(e.roomId!==l){const f=[e.roomId,l],g=f.includes("atrium"),v=g&&f.includes("sacred_spring")&&e.position.z>=-10&&e.position.z<=-6.4&&t.z>=-10&&t.z<=-6.4,m=g&&f.includes("south_gym")&&e.position.z>=6.4&&e.position.z<=10&&t.z>=6.4&&t.z<=10,p=g&&f.includes("tepidarium")&&(e.position.z>=-10&&e.position.z<=-6.4&&t.z>=-10&&t.z<=-6.4||e.position.z>=6.4&&e.position.z<=10&&t.z>=6.4&&t.z<=10),w=f.includes("temple_precinct")&&f.includes("north_plaza")&&Math.abs(e.position.z+38)<=2.4&&Math.abs(t.z+38)<=2.4,M=this.world.doors.get("door_spring_priest"),x=f.includes("sacred_spring")&&f.includes("temple_precinct")&&!!M?.open&&Math.abs(e.position.x+23.1)<=1.2&&Math.abs(t.x+23.1)<=1.2,R=f.includes("frigidarium")&&f.includes("south_gym")&&(e.position.x>=-27.4&&e.position.x<=-24&&t.x>=-27.4&&t.x<=-24||e.position.x>=-20.7&&e.position.x<=-17.4&&t.x>=-20.7&&t.x<=-17.4),E=this.world.doors.get("door_caldarium"),C=f.includes("frigidarium")&&f.includes("caldarium")&&(!E||E.open&&!E.barred)&&Math.abs(e.position.z-4.85)<=1.5&&Math.abs(t.z-4.85)<=1.5,L=f.includes("tepidarium")&&f.includes("east_womens")&&e.position.z>=6.8&&e.position.z<=10.2&&t.z>=6.8&&t.z<=10.2,_=f.includes("south_gym")&&f.includes("east_womens")&&e.position.z>=14.6&&e.position.z<=18.2&&t.z>=14.6&&t.z<=18.2;if(!v&&!m&&!p&&!w&&!x&&!R&&!C&&!L&&!_)return 0}const c=Math.sin(e.yaw),h=Math.cos(e.yaw),d=o>.01?(s*c+a*h)/o:1;if(o>2.1&&d<.32)return 0;let u=e.role==="guard"?13.5:11;if(e.roomId==="caldarium"||l==="caldarium"){const f=this.world.climates.caldarium?.steamDensity??.5;u*=Math.max(.28,1-f*.68)}else if(e.roomId==="east_womens"||l==="east_womens"){const f=this.world.climates.east_womens?.steamDensity??.25;u*=Math.max(.36,1-f*.58)}return(e.roomId==="praefurnium"||e.roomId==="tunnel")&&(u*=.68),i&&(u*=.78),u*=Math.max(.68,1-(n-1)*.032),o>u?0:Math.min(1,(1-o/u)*1.45)}alertNearbyWitnesses(e,t,i,n,s){let a=!1;for(const o of this.npcs){if(o.id===s||o.role==="gaius"||o.state==="dead"||o.state==="dragged"||o.state==="incinerated"||o.state==="gone")continue;const l=o.position.distanceTo(e);if(l>i)continue;if(this.canNpcSeePoint(o,e,!1,n)>.15||l<2.6){if(o.role==="guard")return this.onGuardCaughtRedHanded?.(t),!0;this.makeNpcFlee(o,t),a=!0}}return a}makeNpcFlee(e,t){e.state==="fleeing"||e.state==="dead"||e.state==="dragged"||e.state==="incinerated"||(e.state="fleeing",e.witnessedCrime=t,e.moveSpeed=3.55,e.visualRoot.position.y=0,e.path=this.buildPathTo(e.position,this.getNearestPublicExit(e.position),this.getAccessLevel(e)),this.playClip(e,"panic_run"),this.sound.playWitnessScream(),this.onToast?.(`${e.name} witnessed ${t} and is fleeing to alert the City Watch!`,"danger"))}update(e,t,i,n,s){let a=0,o=null;const l=t.isCarryingContrabandVisibly()||t.activeAction?.kind==="loot_cubby"||t.activeAction?.kind==="poison_oil"||t.activeAction?.kind==="drown_victim"||t.activeAction?.kind==="bar_door",c=t.position,h=this.world.climates.caldarium,d=this.world.climates.east_womens;for(const u of this.npcs){if(u.mixer.update(e),u.state==="incinerated"||u.state==="gone")continue;if(u.state==="dragged"){const v=t.position.x-Math.sin(t.yaw)*1.15,m=t.position.z-Math.cos(t.yaw)*1.15,p=qo(v,m,t.position.y);u.position.set(v,p.valid?p.y:t.position.y,m),u.yaw=t.yaw,u.roomId=_i(u.position.x,u.position.y,u.position.z),u.root.position.copy(u.position),u.root.rotation.y=u.yaw,u.visualRoot.position.y=0,this.playClip(u,"dead_prone");continue}if(u.state==="dead"){u.root.position.copy(u.position),u.root.rotation.y=u.yaw;continue}if(u.poisoned&&(u.poisonTimer-=e,u.poisonTimer<=5.5&&u.poisonTimer>0&&u.state!=="poisoned"&&(u.state="poisoned",u.path=[],u.visualRoot.position.y=0,this.playClip(u,"stagger"),this.onToast?.(`${u.name} clutches their throat, stumbling from tainted bath oil…`,"warn")),u.poisonTimer<=0)){this.killNpc(u,"poison");continue}const f=u.roomId==="caldarium",g=u.roomId==="east_womens"&&u.position.z<-.4;if((f||g)&&u.role!=="guard"){const v=f?h.temperature:d?.temperature??34;if(v>=54){const m=(v-52)*.95;if(u.heatStress=Math.min(100,u.heatStress+m*e),u.heatStress>25&&u.state!=="overheating"&&u.state!=="fleeing")if(u.state="overheating",u.visualRoot.position.y=0,f){const p=this.world.doors.get("door_caldarium");p&&p.barred?(u.path=this.buildPathTo(u.position,_t.cald_door_w.clone(),"public"),this.playClip(u,"sweat_cough")):(u.path=this.buildPathTo(u.position,_t.great_w.clone(),"public"),this.playClip(u,"stagger"))}else{const p=this.world.doors.get("door_womens_caldarium");p&&p.barred?(u.path=this.buildPathTo(u.position,_t.womens_door_n.clone(),"public"),this.playClip(u,"sweat_cough")):(u.path=this.buildPathTo(u.position,_t.womens_d.clone(),"public"),this.playClip(u,"stagger"))}if(u.heatStress>65&&this.playClip(u,"stagger"),u.heatStress>=100){this.killNpc(u,"overheat");const p=f?"Men's West Caldarium":"Women's East Caldarium";this.onToast?.(`${u.name} collapsed from fatal heatstroke in the ${p}!`,"warn");continue}}else u.heatStress=Math.max(0,u.heatStress-e*10)}else u.heatStress=Math.max(0,u.heatStress-e*14);if(u.path.length>0){u.visualRoot.position.y=0;const v=u.path[0],m=v.x-u.position.x,p=v.z-u.position.z,w=Math.hypot(m,p);if(w<.38)u.path.shift(),this.onReachedWaypoint(u);else{const M=Math.min(w,u.moveSpeed*e),x=u.position.x+m/w*M,R=u.position.z+p/w*M,E=this.world.doors.get("door_caldarium"),C=E&&E.barred&&Math.abs(R-4.85)<1.35&&(u.position.x<-28.1&&x>=-28.55||u.position.x>-28.1&&x<=-27.65),L=this.world.doors.get("door_womens_caldarium"),_=L&&L.barred&&Math.abs(x-34.4)<1.35&&(u.position.z<-.4&&R>=-.85||u.position.z>-.4&&R<=.05);if(C||_){const b=C?"door_caldarium":"door_womens_caldarium",P=C?"Men's Caldarium":"Women's Caldarium";u.role==="guard"?(this.world.setDoorBarred(b,!1),this.world.setDoorOpen(b,!0),this.sound.playBarLatch(),this.flagGuardMinorEvidence(u,`a barred ${P} door trapping guests`)):(u.path=[],this.playClip(u,u.heatStress>50?"stagger":"sweat_cough"))}else{for(const P of this.world.doors.values())if(!P.barred&&!P.open&&!P.spec.isEntranceGate){if(P.spec.accessRule==="priests_only"&&u.activityFocus!=="priest"||P.spec.accessRule==="staff_only"&&u.role!=="servus")continue;Math.hypot(x-P.spec.x,R-P.spec.z)<1.35&&Math.abs(u.position.y-P.spec.y)<1.35&&this.world.setDoorOpen(P.spec.id,!0)}const b=qo(x,R,u.position.y);u.position.x=x,u.position.z=R,b.valid?u.position.y+=(b.y-u.position.y)*.4:u.position.y+=(v.y-u.position.y)*.25,u.yaw=Math.atan2(m,p),u.roomId=_i(u.position.x,u.position.y,u.position.z),u.state!=="fleeing"&&u.state!=="overheating"&&this.playClip(u,"walk")}}}else this.tickIdleBehavior(u,e,s);if(u.role!=="gaius"&&u.state!=="fleeing"&&u.state!=="poisoned"&&(this.runNpcPerception(u,e,t,c,l,i,n),u.awareness>a&&(a=u.awareness,o=u.name)),u.root.position.copy(u.position),u.root.rotation.y=u.yaw,u.contactShadow.visible=u.state!=="soaking",u.contactShadow.scale.set(1,1,1),u.headBone&&(u.state==="idle"||u.state==="lounging"||u.state==="needs_grooming"||u.state==="worshipping"||u.role==="gaius")){const v=c.x-u.position.x,m=c.z-u.position.z,p=Math.hypot(v,m);if(p<5.2&&p>.4&&Math.abs(c.y-u.position.y)<1.6){let w=Math.atan2(v,m)-u.yaw;for(;w>Math.PI;)w-=Math.PI*2;for(;w<-Math.PI;)w+=Math.PI*2;Math.abs(w)<1.15&&(u.headBone.rotation.y=zh.clamp(w*.45,-.45,.45))}}}return{maxAwareness:a,beingWatchedBy:o}}onReachedWaypoint(e){if(!(e.path.length>0)){if(e.state==="fleeing"){e.state="gone",e.root.visible=!1,this.onWitnessEscaped?.(e,e.witnessedCrime??"a crime");return}if(e.state==="leaving"){const t=e.satisfaction>=78?e.role==="senator"?85:e.role==="merchant"?30:10:0;if(t>0&&this.onGuestPaid?.(0,t,e.name),e.assignedCubbyId){const i=this.world.cubbies.find(n=>n.state.id===e.assignedCubbyId);i&&(i.state.ownerNpcId=null,i.state.hasLoot=!1,i.purseNode&&(i.purseNode.visible=!1))}e.state="gone",e.root.visible=!1;return}if(e.state==="changing"){const t=this.world.cubbies.find(i=>i.state.id===e.assignedCubbyId);t&&(t.state.hasLoot=!0,t.state.looted=!1,t.state.lootValue=e.purseValue,t.purseNode&&(t.purseNode.visible=!0)),this.pickNextBathingActivity(e);return}if(e.role==="guard"&&e.state==="inspecting"){if(e.guardInspectPoints&&e.guardInspectPoints.length>0){const t=e.guardInspectPoints.shift();e.path=this.buildPathTo(e.position,t,"public")}else e.state="gone",e.root.visible=!1;return}if(e.role==="servus"){this.playClip(e,e.servusOrder==="wait"?"idle":"work_chore");return}if(e.targetActivity==="gym"){e.state="exercising",e.stateTimer=16+Math.random()*12,this.playClip(e,e.exerciseStation==="portico"?"idle":"work_chore");return}if(e.targetActivity==="worship"||e.targetActivity==="priest"){e.state="worshipping",e.yaw=e.roomId==="sacred_spring"?0:-Math.PI/2,e.stateTimer=18+Math.random()*12,this.playClip(e,"idle");return}if(e.targetActivity==="spring_view"){e.state="worshipping",e.yaw=Math.PI,e.stateTimer=14+Math.random()*8,this.playClip(e,"idle");return}if(e.targetActivity==="plaza"){e.state="worshipping",e.position.x<-3?e.yaw=-Math.PI/2:e.yaw=Math.atan2(9.5-e.position.x,-32-e.position.z),e.stateTimer=14+Math.random()*10,this.playClip(e,"idle");return}if(e.targetAlcoveId){const t=this.world.oilAlcoves.find(i=>i.state.id===e.targetAlcoveId);e.state="needs_grooming",e.stateTimer=26,this.playClip(e,"lounge"),t&&t.state.poisoned&&(t.state.poisoned=!1,this.triggerPoisonOnNpc(e));return}if(e.targetPoolId){e.state="soaking",e.stateTimer=22+Math.random()*14,this.playClip(e,"soak");return}e.state="lounging",e.stateTimer=16+Math.random()*10,this.playClip(e,"lounge")}}tickIdleBehavior(e,t,i){if(e.role==="gaius"){this.playClip(e,"idle");return}if(e.role==="servus"){if(this.playClip(e,e.servusOrder==="wait"?"idle":"work_chore"),e.servusOrder==="atrium"){const n=this.world.pools.get("impluvium");n&&n.state.clarity<95&&(n.state.clarity=Math.min(100,n.state.clarity+t*2.5)),this.world.cleanLinenStock<6&&Math.random()<t*.08&&(this.world.cleanLinenStock=Math.min(6,this.world.cleanLinenStock+1),this.world.syncLinenVisuals())}else if(e.servusOrder==="frigidarium"){const n=this.world.pools.get("frigidarium");n&&(n.state.clarity=Math.min(100,n.state.clarity+t*3))}else if(e.servusOrder==="tepidarium"){const n=this.world.pools.get("tepidarium");n&&(n.state.clarity=Math.min(100,n.state.clarity+t*3))}return}if(e.state==="exercising"){if(e.exercisePhase+=t*(e.exerciseStation==="wrestle"?5.6:4.4),e.exerciseStation==="portico")e.visualRoot.position.y=0,this.playClip(e,"idle");else{this.playClip(e,"work_chore"),e.visualRoot.position.y=Math.abs(Math.sin(e.exercisePhase))*.055;let n=null,s=7.5;for(const a of this.npcs){if(a.id===e.id||a.state!=="exercising")continue;const o=e.position.distanceTo(a.position);o<s&&(s=o,n=a)}if(n){let o=Math.atan2(n.position.x-e.position.x,n.position.z-e.position.z)-e.yaw;for(;o>Math.PI;)o-=Math.PI*2;for(;o<-Math.PI;)o+=Math.PI*2;e.yaw+=o*Math.min(1,t*4.5)}else e.yaw+=Math.sin(e.exercisePhase*.35)*t*.65}e.stateTimer-=t,e.stateTimer<=0&&(e.visualRoot.position.y=0,e.targetActivity=null,this.pickNextBathingActivity(e));return}if(e.state==="worshipping"){if(e.visualRoot.position.y=0,this.playClip(e,"idle"),e.roomId==="temple_precinct"){let n=-Math.PI/2-e.yaw;for(;n>Math.PI;)n-=Math.PI*2;for(;n<-Math.PI;)n+=Math.PI*2;e.yaw+=n*Math.min(1,t*3)}else if(e.roomId==="sacred_spring"){let s=(e.position.z<-15?0:Math.PI)-e.yaw;for(;s>Math.PI;)s-=Math.PI*2;for(;s<-Math.PI;)s+=Math.PI*2;e.yaw+=s*Math.min(1,t*3)}e.stateTimer-=t,e.stateTimer<=0&&(e.targetActivity=null,!e.isAmbient&&e.activityFocus!=="worship"&&e.activityFocus!=="priest"&&e.activityFocus!=="plaza"&&Math.random()<.35?(e.state="leaving",e.path=this.buildPathTo(e.position,this.getNearestPublicExit(e.position),this.getAccessLevel(e))):this.pickNextBathingActivity(e));return}if(e.state==="soaking"||e.state==="needs_grooming"||e.state==="lounging"){if(e.state==="soaking"&&e.targetPoolId){const n=this.world.pools.get(e.targetPoolId);if(n){const s=Math.max(.25,.95-i.aqueductFilter*.22);if(n.state.clarity=Math.max(8,n.state.clarity-s*t),n.state.clarity<45?e.satisfaction=Math.max(5,e.satisfaction-t*1.4):n.state.clarity>75&&(e.satisfaction=Math.min(100,e.satisfaction+t*.5)),n.state.bloodLevel>18){this.makeNpcFlee(e,"blood swirling in the bathwater");return}}}e.state==="needs_grooming"&&(e.satisfaction=Math.max(10,e.satisfaction-t*.4)),e.stateTimer-=t,e.stateTimer<=0&&(e.targetPoolId=null,e.targetAlcoveId=null,e.targetActivity=null,!e.isAmbient&&Math.random()<.42&&e.role!=="senator"?(e.state="leaving",e.path=this.buildPathTo(e.position,this.getNearestPublicExit(e.position),this.getAccessLevel(e))):this.pickNextBathingActivity(e))}}runNpcPerception(e,t,i,n,s,a,o){if(s){const l=this.canNpcSeePoint(e,n,i.crouching,a);if(l>.05){const c=(e.role==="guard"?120:72)*l;if(e.awareness=Math.min(100,e.awareness+c*t),e.awareness>=100){const h=i.carryItem?.type==="body"?"you dragging a corpse":i.beltItem==="pugio"?"a drawn Roman dagger":i.activeAction?.kind==="drown_victim"?"a drowning":i.activeAction?.kind==="poison_oil"?"tampering with bath oils":"suspicious illicit conduct";e.role==="guard"?this.onGuardCaughtRedHanded?.(h):this.makeNpcFlee(e,h);return}}else e.awareness=Math.max(0,e.awareness-t*28)}else e.awareness=Math.max(0,e.awareness-t*35);for(const l of this.npcs){if(l.id===e.id||l.state!=="dead")continue;if(this.canNpcSeePoint(e,l.position,!1,1)>.12){if(e.role==="guard"){this.onGuardCaughtRedHanded?.(`the corpse of ${l.name}`);return}this.makeNpcFlee(e,`the body of ${l.name}`);return}}for(const l of this.world.bloodStains){if(e.discoveredEvidence.has(l.data.id))continue;if(this.canNpcSeePoint(e,new y(l.data.x,l.data.y,l.data.z),!1,1)>.25){e.discoveredEvidence.add(l.data.id),e.role==="guard"?this.flagGuardMinorEvidence(e,"fresh bloodstains on the marble floor"):this.makeNpcFlee(e,"bloodstains on the marble floor");return}}if(e.role==="guard"&&!e.guardBribed){for(const l of this.world.pools.values())if(l.state.roomId===e.roomId&&l.state.bloodLevel>22&&!e.discoveredEvidence.has(l.state.id)){e.discoveredEvidence.add(l.state.id),this.flagGuardMinorEvidence(e,`blood-tainted water in the ${l.state.name}`);return}e.roomId==="caldarium"&&this.world.climates.caldarium.temperature>56&&!e.discoveredEvidence.has("overheat")?(e.discoveredEvidence.add("overheat"),this.flagGuardMinorEvidence(e,"lethally overheated Men's Caldarium vents")):e.roomId==="east_womens"&&(this.world.climates.east_womens?.temperature??34)>56&&!e.discoveredEvidence.has("overheat_womens")&&(e.discoveredEvidence.add("overheat_womens"),this.flagGuardMinorEvidence(e,"lethally overheated Women's East Caldarium"))}}flagGuardMinorEvidence(e,t){if(!e.guardBribed){if(e.guardFoundMinor){this.onGuardCaughtRedHanded?.(`multiple counts of criminal evidence (${t})`);return}e.guardFoundMinor=!0,this.onGuardFoundMinor?.(e,t)}}}class L_{position=new y(0,0,8.2);yaw=0;pitch=-.04;crouching=!1;roomId="atrium";inWater=!1;beltItem="hands";carryItem=null;pointerLocked=!1;activeAction=null;mouseMotionSpeed=0;recentMouseDelta=0;keys=new Set;stepTimer=0;bobPhase=0;swingAnim=0;viewRoot=new bt;toolMeshes=new Map;currentViewKey="";camera;sound;constructor(e,t,i){this.camera=e,this.sound=i,this.camera.add(this.viewRoot),this.buildViewmodels(t),this.setupInputs()}buildViewmodels(e){const t=(s,a,o,l,c)=>{const h=e.cloneModel(a);h.position.set(...o),h.rotation.set(...l),h.scale.setScalar(c),h.visible=!1,h.traverse(d=>{d instanceof Fe&&(d.castShadow=!1,d.receiveShadow=!1)}),this.viewRoot.add(h),this.toolMeshes.set(s,h)};t("pugio","tool_pugio",[.28,-.25,-.46],[.22,-.25,.12],1),t("strigil","tool_strigil",[.27,-.24,-.44],[.15,-.35,.18],1.05),t("mallet","tool_mallet",[.3,-.28,-.48],[.35,-.2,.1],1),t("hemlock","tool_hemlock",[.24,-.24,-.42],[.1,0,-.08],1.15),t("skimmer","tool_skimmer",[.32,-.34,-.58],[.2,-.1,0],.85),t("firewood","firewood_bundle",[0,-.36,-.58],[.15,.25,0],.88),t("linen_clean","linen_towel",[.04,-.32,-.52],[.15,.1,0],.95);const i=e.cloneModel("linen_towel");i.position.set(.04,-.32,-.52),i.rotation.set(.15,.1,0),i.scale.setScalar(.95),i.visible=!1,i.traverse(s=>{s instanceof Fe&&(s.material=new pt({color:8264734,roughness:.9}),s.castShadow=!1)}),this.viewRoot.add(i),this.toolMeshes.set("linen_bloody",i);const n=e.cloneModel("linen_towel");n.position.set(.04,-.32,-.52),n.rotation.set(.15,.1,0),n.scale.setScalar(.95),n.visible=!1,n.traverse(s=>{s instanceof Fe&&(s.material=new pt({color:10196357,roughness:.72}),s.castShadow=!1)}),this.viewRoot.add(n),this.toolMeshes.set("linen_damp",n)}setupInputs(){window.addEventListener("keydown",e=>{this.keys.add(e.code),(e.code==="KeyC"||e.code==="ControlLeft")&&(e.code==="KeyC"?this.crouching=!this.crouching:this.crouching=!0)}),window.addEventListener("keyup",e=>{this.keys.delete(e.code),e.code==="ControlLeft"&&(this.crouching=!1)}),window.addEventListener("mousemove",e=>{if(!this.pointerLocked)return;const t=.0021;this.yaw-=e.movementX*t,this.pitch=Math.max(-1.42,Math.min(1.42,this.pitch-e.movementY*t)),this.recentMouseDelta+=Math.hypot(e.movementX,e.movementY)})}clearKeys(){this.keys.clear()}triggerSwing(){this.swingAnim=1}isCarryingContrabandVisibly(){return this.carryItem?.type==="body"||this.carryItem?.type==="linen"&&this.carryItem.state==="bloody"||!this.carryItem&&(this.beltItem==="pugio"||this.beltItem==="hemlock")}getForwardVector(e=new y){return this.camera.getWorldDirection(e),e}getEyePosition(e=new y){const t=this.crouching?1.08:1.66;return e.set(this.position.x,this.position.y+t,this.position.z)}update(e,t,i,n){const s=e>.001?this.recentMouseDelta/e:0;if(this.recentMouseDelta=0,this.mouseMotionSpeed+=(s-this.mouseMotionSpeed)*Math.min(1,e*8),this.activeAction){const h=this.activeAction;let d=1;if(h.needsMotion){const u=this.mouseMotionSpeed>=120&&this.mouseMotionSpeed<=950,f=this.mouseMotionSpeed>=45;h.sweetActive=u,u?(d=1.65,h.sweetSpotScore=Math.min(1,h.sweetSpotScore+e*.65)):f?(d=1.15,h.sweetSpotScore=Math.min(1,h.sweetSpotScore+e*.25)):d=.62}else h.sweetActive=!0,h.sweetSpotScore=Math.min(1,h.sweetSpotScore+e*.5);if(h.progress+=e/Math.max(.4,h.baseDuration)*d,h.soundTimer-=e,h.soundTimer<=0&&(h.soundTimer=h.needsMotion&&h.sweetActive?.28:.48,h.kind==="scrub_blood"||h.kind==="skim_pool"||h.kind==="groom_guest"||h.kind==="rinse_linen"?this.sound.playScrubStroke():h.kind==="repair_fixture"?this.sound.playMalletHit():h.kind==="drown_victim"?this.sound.playDrownBubble():h.kind==="poison_oil"?this.sound.playPoisonPour():h.kind==="pump_bellows"&&this.sound.playNoiseBurst(320,.22,.2,"lowpass")),h.progress>=1){const u=h.onComplete,f=h.sweetSpotScore;this.activeAction=null,u(f)}}let a=0;if(!i){let h=0,d=0;if((this.keys.has("KeyW")||this.keys.has("ArrowUp"))&&(h+=1),(this.keys.has("KeyS")||this.keys.has("ArrowDown"))&&(h-=1),(this.keys.has("KeyD")||this.keys.has("ArrowRight"))&&(d+=1),(this.keys.has("KeyA")||this.keys.has("ArrowLeft"))&&(d-=1),h!==0||d!==0){const u=Math.hypot(h,d);h/=u,d/=u;const f=(this.keys.has("ShiftLeft")||this.keys.has("ShiftRight"))&&!this.crouching&&!this.carryItem;let g=this.crouching?2.25:f?5.2:3.65;this.carryItem?.type==="body"?g=1.65+(n-1)*.14:this.carryItem?.type==="firewood"&&(g=2.85),this.inWater&&(g*=.72),this.activeAction&&(g*=.25);const v=Math.sin(this.yaw),m=Math.cos(this.yaw),p=(-v*h+m*d)*g*e,w=(-m*h-v*d)*g*e;this.tryMove(p,w,t),a=g}}const o=__(this.position.x,this.position.y,this.position.z);if(this.inWater=o!==null&&this.position.y<o.waterY-.1,a>.2){if(this.bobPhase+=e*(a*2.5),this.stepTimer-=e*(a/3.4),this.stepTimer<=0){this.stepTimer=.48;const h=this.inWater?"water":this.roomId==="praefurnium"||this.roomId==="tunnel"?"brick":"marble";this.sound.playFootstep(h,this.crouching)}}else this.bobPhase*=.92;const l=this.crouching?1.08:1.66,c=a>.2?Math.sin(this.bobPhase)*.036:0;this.camera.position.set(this.position.x,this.position.y+l+c,this.position.z),this.camera.rotation.order="YXZ",this.camera.rotation.y=this.yaw,this.camera.rotation.x=this.pitch,this.camera.rotation.z=0,this.updateViewmodel(e,a)}tryMove(e,t,i){const n=(s,a)=>{if(i.isDoorBlocking(this.position.x,this.position.z,s,a,this.position.y))return!1;for(const l of i.colliders){if(this.position.y<l.yMin||this.position.y>l.yMax)continue;if(Math.hypot(s-l.x,a-l.z)<l.r+.32)return!1}const o=qo(s,a,this.position.y);return o.valid?(this.position.x=s,this.position.z=a,this.position.y+=(o.y-this.position.y)*.45,Math.abs(o.y-this.position.y)<.02&&(this.position.y=o.y),this.roomId=_i(this.position.x,this.position.y,this.position.z),!0):!1};n(this.position.x+e,this.position.z+t)||n(this.position.x+e,this.position.z)||n(this.position.x,this.position.z+t)}updateViewmodel(e,t){let i="";if(this.carryItem?this.carryItem.type==="firewood"?i="firewood":this.carryItem.type==="skimmer"?i="skimmer":this.carryItem.type==="linen"?i=`linen_${this.carryItem.state}`:i="":this.beltItem!=="hands"&&(i=this.beltItem),i!==this.currentViewKey){for(const[c,h]of this.toolMeshes)h.visible=c===i;this.currentViewKey=i}this.swingAnim=Math.max(0,this.swingAnim-e*4.5);const n=Math.cos(this.bobPhase*.5)*.015*Math.min(1,t/3),s=Math.abs(Math.sin(this.bobPhase*.5))*-.018*Math.min(1,t/3);let a=0,o=0,l=0;if(this.activeAction){const c=performance.now()*.011;a=Math.sin(c)*.07,o=Math.cos(c)*.04,l=Math.sin(c)*.22}else if(this.swingAnim>0){const c=Math.sin(this.swingAnim*Math.PI);o=-c*.16,l=-c*.55}this.viewRoot.position.set(n+a,s,o),this.viewRoot.rotation.set(0,0,l)}}function gn(r){return Math.min(10,1+Math.floor(Math.sqrt(Math.max(0,r)/22)))}function P_(r){const e=gn(r);if(e>=10)return 1;const t=(e-1)*(e-1)*22,i=e*e*22;return Math.min(1,Math.max(0,(r-t)/Math.max(1,i-t)))}const Pu=[{key:"aqueductFilter",title:"Bronze Aqueduct Filters",desc:"Fine perforated bronze screens slow sediment buildup in all pools and flush murky or bloodied water faster.",maxTier:3,costs:[85,165,270]},{key:"furnaceBellows",title:"Hypocaust Draft Bellows",desc:"Twin leather bellows extend oak firewood burn time and push the Caldarium to scorching heat rapidly.",maxTier:3,costs:[95,180,290]},{key:"oilAlcoves",title:"Imperial Oil & Strigil Alcoves",desc:"Imported Campanian olive oils and carved marble basins boost grooming tips and VIP satisfaction.",maxTier:2,costs:[115,220]},{key:"latchReinforce",title:"Reinforced Iron Door Brackets",desc:"Oiled iron brackets let you bar or unbar the Caldarium door swiftly and silently.",maxTier:1,costs:[120]},{key:"servusCount",title:"Hire Servus Attendant",desc:"Recruit an autonomous bathhouse helper who cleans and restocks whichever wing you order them to tend (remember: they are honest witnesses!).",maxTier:2,costs:[130,250]}];class D_{day=1;phase="dawn";phaseElapsed=0;openDuration=210;duskDuration=55;denarii=120;reputation=55;hemlockDoses=2;skills={craft:0,hospitality:0,subterfuge:0};upgrades={aqueductFilter:0,furnaceBellows:0,oilAlcoves:0,latchReinforce:0,servusCount:0};servusOrders=["atrium","tepidarium"];graphicsQuality="high";furnaceFuel=18;furnaceHeat=.25;bellowsBoost=0;spokeToGaiusToday=!1;stokedFurnaceToday=!1;flushedImpluviumToday=!1;stockedLinensToday=!1;crassusOutcome="pending";crassusSpawnedToday=!1;activeContract=null;watchActive=!1;watchTimer=0;watchSuspicion=0;totalKills=0;totalCleanKills=0;totalGuestsServed=0;tally=this.emptyTally();onSkillLevelUp;onPhaseChanged;onToast;emptyTally(){return{entryFees:0,tips:0,lootDenarii:0,contractPayout:0,bribesPaid:0,guestsServed:0,killsToday:0,bodiesBurned:0,watchVisits:0}}applySave(e){this.day=e.day,this.denarii=e.denarii,this.reputation=e.reputation,this.hemlockDoses=e.hemlockDoses,this.skills={...e.skills},this.upgrades={...e.upgrades},this.crassusOutcome=e.crassusOutcome,this.totalKills=e.totalKills,this.totalCleanKills=e.totalCleanKills,this.totalGuestsServed=e.totalGuestsServed,this.activeContract=e.activeContract,this.servusOrders=[...e.servusOrders],this.graphicsQuality=e.graphicsQuality}toSaveSnapshot(){return{version:1,day:this.day,denarii:Math.round(this.denarii),reputation:Math.round(this.reputation),hemlockDoses:this.hemlockDoses,skills:{...this.skills},upgrades:{...this.upgrades},crassusOutcome:this.crassusOutcome,totalKills:this.totalKills,totalCleanKills:this.totalCleanKills,totalGuestsServed:this.totalGuestsServed,activeContract:this.activeContract?{...this.activeContract}:null,servusOrders:[...this.servusOrders],graphicsQuality:this.graphicsQuality}}grantSkillXp(e,t){const i=gn(this.skills[e]);this.skills[e]=Math.min(2e3,this.skills[e]+t);const n=gn(this.skills[e]);n>i&&this.onSkillLevelUp?.(e,n)}get craftLevel(){return gn(this.skills.craft)}get hospitalityLevel(){return gn(this.skills.hospitality)}get subterfugeLevel(){return gn(this.skills.subterfuge)}startDawn(e,t){this.day=e,this.phase="dawn",this.phaseElapsed=0,this.tally=this.emptyTally(),this.spokeToGaiusToday=!1,this.stokedFurnaceToday=e>1,this.flushedImpluviumToday=e>1,this.stockedLinensToday=e>1,this.crassusSpawnedToday=!1,this.watchActive=!1,this.watchTimer=0,this.watchSuspicion=0,t.clearAllBloodStains(),t.setDoorBarred("door_caldarium",!1),t.setDoorBarred("door_womens_caldarium",!1),t.damperClosed=!1,t.damperBroken=!1;for(const i of t.oilAlcoves)i.state.poisoned=!1;for(const i of t.cubbies)i.state.ownerNpcId=null,i.state.hasLoot=!1,i.state.looted=!1,i.purseNode&&(i.purseNode.visible=!1);if(e===1){this.furnaceFuel=14,this.furnaceHeat=.2,t.cleanLinenStock=1;const i=t.pools.get("impluvium");i&&(i.state.clarity=48,i.state.valveOpen=!1,i.state.bloodLevel=0),this.activeContract=null}else{this.furnaceFuel=48,this.furnaceHeat=.55,t.cleanLinenStock=3;for(const i of t.pools.values())i.state.clarity=Math.max(76,i.state.clarity),i.state.bloodLevel=0,i.state.valveOpen=!0,i.state.valveBroken=!1;this.generateDailyContract()}t.syncLinenVisuals(),t.contractScrollMesh&&(t.contractScrollMesh.visible=this.activeContract!==null)}generateDailyContract(){if(this.day===2&&this.crassusOutcome==="pending"){this.activeContract={id:"contract_crassus",dayIssued:2,title:"The Silencing of Senator Crassus",targetName:"Senator Marcus Crassus",targetRole:"senator",preferredMethod:"overheat",methodLabel:"Caldarium Overheat Accident (or Hemlock)",rewardDenarii:320,bonusDenarii:150,accepted:!1,completed:!1,bonusEarned:!1,description:"A rival patrician faction left crimson wax in your furnace room: eliminate Senator Crassus during his inspection and burn every trace. Bonus if it looks like heatstroke or poison."};return}const e=[{name:"Cassius Longinus (Wine Trader)",role:"merchant",method:"poison",methodLabel:"Tainted Tepidarium Bath Oil",reward:240,bonus:110,title:"Bitter Vintage"},{name:"Aulus Vettius (Silk Merchant)",role:"merchant",method:"drown",methodLabel:"Silent Deep-Pool Drowning",reward:260,bonus:120,title:"Weighted Silk"},{name:"Numerius Popidius (Olive Magnate)",role:"merchant",method:"overheat",methodLabel:"Caldarium Heatstroke Trap",reward:275,bonus:130,title:"Scorched Press"},{name:"Flavius Sabinus (Spice Importer)",role:"merchant",method:"blade",methodLabel:"Quiet Pugio Strike + Incineration",reward:250,bonus:100,title:"Debt to the Aventine"}],t=e[(this.day-3+e.length)%e.length];this.activeContract={id:`contract_day_${this.day}`,dayIssued:this.day,title:t.title,targetName:t.name,targetRole:t.role,preferredMethod:t.method,methodLabel:t.methodLabel,rewardDenarii:t.reward,bonusDenarii:t.bonus,accepted:!1,completed:!1,bonusEarned:!1,description:`An anonymous Roman broker demands the quiet disappearance of ${t.name}. Dispose of the body in the furnace and avoid City Watch arrest.`}}advanceToOpenHours(){this.phase==="dawn"&&(this.phase="open",this.phaseElapsed=0,this.onPhaseChanged?.("open"))}advanceToDusk(){this.phase==="open"&&(this.phase="dusk",this.phaseElapsed=0,this.onPhaseChanged?.("dusk"))}stokeFurnace(){const e=36+(this.craftLevel-1)*3;this.furnaceFuel=Math.min(100,this.furnaceFuel+e),this.stokedFurnaceToday=!0,this.grantSkillXp("craft",18)}pumpBellows(e){const t=1+this.upgrades.furnaceBellows*.25+(this.craftLevel-1)*.06;this.bellowsBoost=Math.min(.6,this.bellowsBoost+(.24+e*.16)*t),this.furnaceFuel=Math.min(100,this.furnaceFuel+4),this.grantSkillXp("craft",Math.round(12+e*10))}purchaseUpgrade(e){const t=Pu.find(s=>s.key===e);if(!t)return!1;const i=this.upgrades[e];if(i>=t.maxTier)return!1;const n=t.costs[i];return this.denarii<n?!1:(this.denarii-=n,this.upgrades[e]=i+1,this.reputation=Math.min(100,this.reputation+4),!0)}getFormattedClock(){let e=390;if(this.phase==="dawn")e=390+Math.min(90,Math.floor(this.phaseElapsed*.6));else if(this.phase==="open"){const n=Math.min(1,this.phaseElapsed/this.openDuration);e=480+Math.floor(n*10*60)}else{const n=Math.min(1,this.phaseElapsed/this.duskDuration);e=1080+Math.floor(n*2*60)}const t=Math.floor(e/60),i=e%60;return`${String(t).padStart(2,"0")}:${String(i).padStart(2,"0")}`}getDayProgress(){return this.phase==="dawn"?.05:this.phase==="dusk"?.96:Math.min(1,this.phaseElapsed/this.openDuration)}getMissionObjective(){return this.watchActive?{title:"CITY WATCH INSPECTION",step:`Hide bodies, scrub blood, vent Caldarium, or bribe/bluff the Watch (${Math.ceil(this.watchTimer)}s left)`}:this.day===1?this.spokeToGaiusToday?this.flushedImpluviumToday?this.stokedFurnaceToday?this.phase==="dawn"?{title:"MISSION I · AQUAE SULIS OPENING",step:'Stock linens if needed, then click "Open the Gates" (top-right) or speak to Gaius'}:this.phase==="open"?{title:"MISSION I · AQUAE SULIS OPENING",step:"Tend the Great Bath, Men's & Women's Suites, Outdoor Gym, heat & grooming to earn Denarii"}:{title:"DUSK CLOSING",step:"Finish cleanup or close the evening ledger when ready"}:{title:"MISSION I · AQUAE SULIS OPENING",step:"Descend a service door to the Dual Hypocausts and feed firewood into the furnace"}:{title:"MISSION I · AQUAE SULIS OPENING",step:"Turn the Great Bath Thermal Sluice Valve (NW corner) to clarify the water"}:{title:"MISSION I · AQUAE SULIS OPENING",step:"Speak with Gaius on the Great Bath North Dais"}:this.day===2&&this.crassusOutcome==="pending"?this.phase==="dawn"?{title:"MISSION II · SENATORIAL INSPECTION",step:"Prep Aquae Sulis for Senator Crassus — or inspect the wax contract downstairs in the West Hypocaust"}:{title:"MISSION II · SENATORIAL INSPECTION",step:"Win Senator Crassus with flawless service — OR eliminate him quietly and incinerate every trace"}:this.activeContract&&this.activeContract.accepted&&!this.activeContract.completed?{title:`DAY ${this.day} · ${this.activeContract.title.toUpperCase()}`,step:`Eliminate ${this.activeContract.targetName} (${this.activeContract.methodLabel}) & burn remains`}:{title:`DAY ${this.day} · AQUAE SULIS`,step:this.phase==="dawn"?"Inspect the West Hypocaust wax contract, buy upgrades via Tab, or open the Precinct Archway":this.phase==="open"?"Run the Bath Roman Baths honestly, or stalk targets through the steam and Great Drain":"Clean remaining evidence before closing the Dusk Ledger"}}update(e,t,i){this.phaseElapsed+=e;const n=Math.max(.28,.72-this.upgrades.furnaceBellows*.14-(this.craftLevel-1)*.03);this.furnaceFuel=Math.max(0,this.furnaceFuel-n*e),this.bellowsBoost=Math.max(0,this.bellowsBoost-e*.055);const s=Math.min(1,this.furnaceFuel/100*.85+this.bellowsBoost);this.furnaceHeat+=(s-this.furnaceHeat)*Math.min(1,e*.8);const a=t.doors.get("door_caldarium"),o=a?!a.open||a.barred:!1,l=t.damperClosed?34+this.furnaceHeat*36+(o?6:-4):26+this.furnaceHeat*22+(o?2:-3),c=t.climates.caldarium;if(c.temperature+=(l-c.temperature)*Math.min(1,e*(t.damperClosed?.35:.48)),c.steamDensity=Math.min(1,Math.max(.12,(c.temperature-28)/34)),t.climates.east_womens){const g=t.doors.get("door_womens_caldarium"),v=g?!g.open||g.barred:!1,m=t.damperClosed&&v?34+this.furnaceHeat*35+6:26+this.furnaceHeat*21+(v?2:-2),p=t.climates.east_womens;p.temperature+=(m-p.temperature)*Math.min(1,e*(t.damperClosed&&v?.34:.44)),p.steamDensity=Math.min(.95,Math.max(.1,(p.temperature-28)/36))}t.climates.sacred_spring.temperature=46,t.climates.sacred_spring.steamDensity=.48;const h=this.phase==="dawn"||this.phase==="dusk"?15:19;t.climates.temple_precinct.temperature=h,t.climates.temple_precinct.steamDensity=0,t.climates.north_plaza&&(t.climates.north_plaza.temperature=h,t.climates.north_plaza.steamDensity=0),t.climates.south_gym&&(t.climates.south_gym.temperature=this.phase==="dawn"||this.phase==="dusk"?16:21,t.climates.south_gym.steamDensity=0);const d=24+this.furnaceHeat*14+(c.temperature-35)*.16;t.climates.tepidarium.temperature+=(d-t.climates.tepidarium.temperature)*Math.min(1,e*.25),t.climates.tepidarium.steamDensity=Math.max(.06,Math.min(.35,(t.climates.tepidarium.temperature-28)/28));const u=28+(t.climates.tepidarium.temperature-24)*.22;t.climates.atrium.temperature+=(u-t.climates.atrium.temperature)*Math.min(1,e*.2),t.climates.atrium.steamDensity=.14,t.climates.frigidarium.temperature=14+(1-(t.pools.get("frigidarium")?.state.valveOpen?1:0))*4,t.climates.praefurnium.temperature=28+this.furnaceHeat*34;const f=1+this.upgrades.aqueductFilter*.35;for(const g of t.pools.values()){g.state.valveOpen&&!g.state.valveBroken&&(g.state.clarity=Math.min(100,g.state.clarity+2.4*f*e),g.state.bloodLevel>0&&(g.state.bloodLevel=Math.max(0,g.state.bloodLevel-4.2*f*e)));const v=t.climates[g.state.roomId]?.temperature??g.rect.targetTemp;g.state.temperature+=(v-g.state.temperature)*Math.min(1,e*.15)}if(this.phase==="open"&&Math.random()<e*.0045){const g=Array.from(t.pools.values()).filter(v=>(v.rect.id==="impluvium"||v.rect.id==="frigidarium"||v.rect.id==="tepidarium")&&!v.state.valveBroken);if(g.length>0){const v=g[Math.floor(Math.random()*g.length)];v.state.valveBroken=!0,this.onToast?.(`Bronze seal sprung on the ${v.rect.name} valve! Repair it with your Mallet [4].`,"warn")}}if(this.watchActive&&(this.watchTimer-=e,this.watchTimer<=0)){this.watchActive=!1,this.watchTimer=0;for(const g of i)g.role==="guard"&&g.state!=="dead"&&g.state!=="incinerated"&&(g.state="gone",g.root.visible=!1);this.onToast?.("The City Watch found nothing decisive and departed. Breathe easy, Bathkeeper.","skill")}if(this.phase==="open"&&this.phaseElapsed>=this.openDuration)this.advanceToDusk();else if(this.phase==="dusk"&&this.phaseElapsed>=this.duskDuration)return{duskFinished:!0};return{duskFinished:!1}}}class N_{ledgerOpen=!1;activeDialogue=null;activeLedgerTab="upgrades";callbacks;elHud=document.getElementById("hud");elDay=document.getElementById("hud-day-label");elClock=document.getElementById("hud-clock");elDenarii=document.getElementById("hud-denarii");elRep=document.getElementById("hud-reputation");elSat=document.getElementById("hud-satisfaction");elWatchBanner=document.getElementById("hud-watch-alert");elWatchText=document.getElementById("hud-watch-text");elRoomName=document.getElementById("hud-room-name");elRoomTemp=document.getElementById("hud-room-temp");elRoomClarity=document.getElementById("hud-room-clarity");elRoomWarn=document.getElementById("hud-room-warning");elMissionTitle=document.getElementById("hud-mission-title");elMissionStep=document.getElementById("hud-mission-step");elStealthEye=document.getElementById("stealth-eye");elStealthText=document.getElementById("stealth-state-text");elSuspFill=document.getElementById("suspicion-fill");elContractPill=document.getElementById("hud-contract-pill");elContractText=document.getElementById("hud-contract-text");elPhaseBtn=document.getElementById("btn-phase-advance");elActionSvg=document.getElementById("action-ring-svg");elActionProg=document.getElementById("action-ring-progress");elActionSweet=document.getElementById("action-ring-sweet");elMotionHint=document.getElementById("action-motion-hint");elLookPrompt=document.getElementById("look-prompt");elLookName=document.getElementById("look-target-name");elLookActions=document.getElementById("look-target-actions");elCarry=document.getElementById("hud-carry-label");elSkCraft=document.getElementById("sk-craft");elSkHosp=document.getElementById("sk-hosp");elSkSubt=document.getElementById("sk-subt");elHemlock=document.getElementById("hemlock-count");elDialogue=document.getElementById("dialogue-box");elDlgSpeaker=document.getElementById("dialogue-speaker");elDlgRole=document.getElementById("dialogue-role");elDlgText=document.getElementById("dialogue-text");elDlgChoices=document.getElementById("dialogue-choices");elLedger=document.getElementById("ledger-modal");elLedgerBody=document.getElementById("ledger-body");elToastFeed=document.getElementById("toast-feed");elPointerBanner=document.getElementById("pointer-banner");elFxHeat=document.getElementById("fx-heat");elFxStealth=document.getElementById("fx-stealth");elFxDanger=document.getElementById("fx-danger");elSummary=document.getElementById("summary-modal");elSummaryCrest=document.getElementById("summary-crest");elSummaryHeading=document.getElementById("summary-heading");elSummaryStats=document.getElementById("summary-stats");elSummaryActions=document.getElementById("summary-actions");constructor(e){this.callbacks=e,this.elPhaseBtn.addEventListener("click",()=>this.callbacks.onAdvancePhase()),document.getElementById("btn-close-ledger").addEventListener("click",()=>this.closeLedger()),document.querySelectorAll(".tab-btn").forEach(t=>{t.addEventListener("click",()=>{const i=t.dataset.tab;this.activeLedgerTab=i,document.querySelectorAll(".tab-btn").forEach(n=>n.classList.toggle("active",n===t)),this.renderLedgerContent()})})}lastSim;isMuted=!1;showHud(){this.elHud.classList.remove("hidden")}setPointerBanner(e){this.elPointerBanner.classList.toggle("hidden",!e)}toast(e,t="normal"){const i=document.createElement("div");for(i.className=`toast ${t}`,i.textContent=e,this.elToastFeed.appendChild(i),setTimeout(()=>{i.style.opacity="0",i.style.transition="opacity 0.35s ease",setTimeout(()=>i.remove(),380)},4400);this.elToastFeed.children.length>5;)this.elToastFeed.firstChild?.remove()}openDialogue(e){this.activeDialogue=e,this.elDlgSpeaker.textContent=e.speaker.toUpperCase(),this.elDlgRole.textContent=e.role,this.elDlgText.textContent=e.text,this.elDlgChoices.innerHTML="",e.choices.forEach((t,i)=>{const n=document.createElement("button");n.className="dialogue-choice",t.disabled&&(n.disabled=!0),n.innerHTML=`<kbd>${i+1}</kbd><span>${t.label}${t.hint?` <em style="color:#c9a66b">(${t.hint})</em>`:""}</span>`,n.addEventListener("click",()=>{t.disabled||t.onSelect()}),this.elDlgChoices.appendChild(n)}),this.elDialogue.classList.remove("hidden")}closeDialogue(){this.activeDialogue=null,this.elDialogue.classList.add("hidden")}selectDialogueIndex(e){if(!this.activeDialogue)return!1;const t=this.activeDialogue.choices[e];return!t||t.disabled?!1:(t.onSelect(),!0)}openLedger(e,t){this.lastSim=e,t&&(this.activeLedgerTab=t),this.ledgerOpen=!0,document.querySelectorAll(".tab-btn").forEach(i=>{i.classList.toggle("active",i.dataset.tab===this.activeLedgerTab)}),this.renderLedgerContent(),this.elLedger.classList.remove("hidden")}closeLedger(){this.ledgerOpen&&(this.ledgerOpen=!1,this.elLedger.classList.add("hidden"),this.callbacks.onCloseLedger())}renderLedgerContent(){const e=this.lastSim;if(e){if(this.activeLedgerTab==="upgrades"){const t=Pu.map(i=>{const n=e.upgrades[i.key],s=n>=i.maxTier,a=s?0:i.costs[n],o=!s&&e.denarii>=a;return`
          <div class="ledger-item">
            <h3>${i.title} <span style="float:right;color:#bfa98b">Tier ${n}/${i.maxTier}</span></h3>
            <p>${i.desc}</p>
            <button class="btn-roman ${o?"btn-primary":""}" data-buy="${i.key}" ${o?"":"disabled"}>
              ${s?"IMPERIAL MAX":`Commission · ${a} Denarii`}
            </button>
          </div>
        `}).join("");this.elLedgerBody.innerHTML=`
        <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:4px;font-size:13px;color:#d9c7a6">
          <span>Treasury: <b style="color:#f2ca77">${Math.round(e.denarii)} Denarii</b> · Reputation: <b>${Math.round(e.reputation)}</b></span>
          <span>Speak to hired Servus attendants directly to assign their wing!</span>
        </div>
        <div class="ledger-grid">${t}</div>
      `,this.elLedgerBody.querySelectorAll("[data-buy]").forEach(i=>{i.addEventListener("click",()=>{const n=i.dataset.buy;this.callbacks.onPurchaseUpgrade(n),this.renderLedgerContent()})});return}if(this.activeLedgerTab==="skills"){const t=[{key:"craft",name:"Thermae Craft",desc:"Stoking the hypocaust furnace, pumping bellows, skimming murky basins, washing linens, and repairing valves. Higher skill speeds all bathkeeping strokes and stretches firewood."},{key:"hospitality",name:"Hospitality & Rhetoric",desc:"Oil & strigil grooming, welcoming VIPs, and bluffing or bribing Roman Watch Officers. Higher skill widens grooming sweet-spots, boosts Denarii tips, and lowers Watch bribes."},{key:"subterfuge",name:"Subterfuge",desc:"Sneaking in Caldarium steam, looting Apodyterium cubbies, quiet stabbings, drowning, hemlock dosing, and dragging corpses faster & quieter down service tunnels."}];this.elLedgerBody.innerHTML=t.map(i=>{const n=e.skills[i.key],s=gn(n),a=Math.round(P_(n)*100);return`
            <div class="ledger-item">
              <h3>${i.name} <span style="float:right;color:#f2ca77">Level ${s} / 10</span></h3>
              <div class="skill-bar-track"><div class="skill-bar-fill" style="width:${a}%"></div></div>
              <p>${i.desc}</p>
            </div>
          `}).join("");return}if(this.activeLedgerTab==="contracts"){const t=e.activeContract,i=t?`
          <div class="ledger-item" style="border-color:rgba(195,55,45,0.65)">
            <h3>${t.title} <span style="float:right;color:#e97568">${t.completed?"FULFILLED":t.accepted?"ACTIVE":"UNCLAIMED IN PRAEFURNIUM"}</span></h3>
            <p>${t.description}</p>
            <p><b>Target:</b> ${t.targetName} · <b>Method Bonus:</b> ${t.methodLabel}<br/>
            <b>Payout:</b> ${t.rewardDenarii} Denarii (+${t.bonusDenarii} bonus)</p>
          </div>`:'<div class="ledger-item"><h3>No Wax Contract Active</h3><p>Check the exterior SW Furnace Stoking Yard (S2) table starting on Day II for secret Roman political commissions — or act freely on any patron in the baths.</p></div>';this.elLedgerBody.innerHTML=`
        ${i}
        <div class="ledger-item">
          <h3>Bathkeeper Dossier</h3>
          <p>
            Guests Served: <b>${e.totalGuestsServed}</b> · Total Eliminations: <b>${e.totalKills}</b> · Clean Unseen Kills: <b>${e.totalCleanKills}</b><br/>
            Senator Crassus Status: <b style="text-transform:uppercase">${e.crassusOutcome}</b> · Hemlock Doses on Belt: <b>${e.hemlockDoses}</b>
          </p>
        </div>
      `;return}this.elLedgerBody.innerHTML=`
      <div class="ledger-grid">
        <div class="ledger-item">
          <h3>Imperial Save Ledger</h3>
          <p>Your bathhouse auto-saves at every Dawn and Dusk. Save manually or export a JSON backup anytime.</p>
          <div style="display:flex;gap:8px;flex-wrap:wrap">
            <button id="btn-save-now" class="btn-roman btn-primary">Save Now</button>
            <button id="btn-export-json" class="btn-roman">Export JSON</button>
            <button id="btn-reset-run" class="btn-roman btn-ghost">Reset Campaign</button>
          </div>
        </div>
        <div class="ledger-item">
          <h3>Graphics & Audio</h3>
          <p>Adjust rendering fidelity (shadows, god-rays, steam count) and audio ambience.</p>
          <div style="display:flex;gap:10px;align-items:center;flex-wrap:wrap">
            <select id="modal-quality" style="background:#241a14;color:#efe4cf;border:1px solid rgba(215,168,79,0.45);padding:8px;border-radius:4px">
              <option value="high" ${e.graphicsQuality==="high"?"selected":""}>Imperial (High)</option>
              <option value="medium" ${e.graphicsQuality==="medium"?"selected":""}>Balanced (Medium)</option>
              <option value="low" ${e.graphicsQuality==="low"?"selected":""}>Performance (Low)</option>
            </select>
            <button id="btn-toggle-mute" class="btn-roman">${this.isMuted?"Unmute Audio":"Mute Audio"}</button>
          </div>
        </div>
      </div>
    `,document.getElementById("btn-save-now")?.addEventListener("click",()=>this.callbacks.onSaveNow()),document.getElementById("btn-export-json")?.addEventListener("click",()=>this.callbacks.onExportSave()),document.getElementById("btn-reset-run")?.addEventListener("click",()=>this.callbacks.onResetGame()),document.getElementById("modal-quality")?.addEventListener("change",t=>{this.callbacks.onQualityChange(t.target.value)}),document.getElementById("btn-toggle-mute")?.addEventListener("click",()=>{this.isMuted=this.callbacks.onToggleMute(),this.renderLedgerContent()})}}showSummaryModal(e){this.elSummaryCrest.textContent=e.crest,this.elSummaryHeading.textContent=e.heading,this.elSummaryStats.innerHTML=e.rows.map(([t,i])=>`<div class="summary-row"><span>${t}</span><b style="color:#f2ca77">${i}</b></div>`).join(""),this.elSummaryActions.innerHTML="";for(const t of e.buttons){const i=document.createElement("button");i.className=`btn-roman ${t.primary?"btn-primary":""}`,i.textContent=t.label,i.addEventListener("click",()=>{this.elSummary.classList.add("hidden"),t.onClick()}),this.elSummaryActions.appendChild(i)}this.elSummary.classList.remove("hidden")}update(e){const{sim:t,world:i,roomId:n}=e,a=["I","II","III","IV","V","VI","VII","VIII","IX","X"][t.day-1]??String(t.day),o=t.phase==="dawn"?"DAWN PREP":t.phase==="open"?"OPEN HOURS":"DUSK CLOSING";this.elDay.textContent=`DAY ${a} · ${o}`,this.elClock.textContent=t.getFormattedClock(),this.elDenarii.textContent=String(Math.round(t.denarii)),this.elRep.textContent=String(Math.round(t.reputation)),this.elSat.textContent=`${Math.round(e.avgSatisfaction)}%`,t.watchActive?(this.elWatchBanner.classList.remove("hidden"),this.elWatchText.textContent=`CITY WATCH INSPECTING · ${Math.ceil(t.watchTimer)}s`):this.elWatchBanner.classList.add("hidden");const l=n==="tunnel"?"North Great Drain Culvert (Z = -17.0m · -2.00m)":m_[n].label,c=i.climates[n]??{temperature:20};this.elRoomName.textContent=l.toUpperCase(),this.elRoomTemp.textContent=`${Math.round(c.temperature)}°C`;const h=Array.from(i.pools.values()).find(f=>f.state.roomId===n);n==="south_gym"?this.elRoomClarity.textContent="Outdoor Roman Palaestra & Sunken Latrines (-0.76m)":n==="north_plaza"?this.elRoomClarity.textContent="NE Tholos Civic Plaza & East Street":n==="east_womens"?this.elRoomClarity.textContent=h?h.state.bloodLevel>15?`BLOODIED (${Math.round(h.state.bloodLevel)}%)`:`Women's Heated Wing · Water ${Math.round(h.state.clarity)}%`:"Women's Heated Wing (Rooms D -> E -> F)":h?this.elRoomClarity.textContent=h.state.bloodLevel>15?`BLOODIED (${Math.round(h.state.bloodLevel)}%)`:`Water ${Math.round(h.state.clarity)}%`:n==="sacred_spring"?this.elRoomClarity.textContent="46°C Sacred Spring · 3 South Windows (W3) / Priest Door (P1)":n==="temple_precinct"?this.elRoomClarity.textContent="Sealed Temenos (+1.15m) · East Gate (T1)":n==="praefurnium"?this.elRoomClarity.textContent=`S1 NE / S2 SW Furnaces · Fuel ${Math.round(t.furnaceFuel)}%`:this.elRoomClarity.textContent="North Flank Overflow Culvert (Staff Only)",c.temperature>=55&&(n==="caldarium"||n==="east_womens")?(this.elRoomWarn.textContent="LETHAL HEAT",this.elRoomWarn.classList.remove("hidden")):h&&h.state.bloodLevel>15?(this.elRoomWarn.textContent="CRIMSON WATER",this.elRoomWarn.classList.remove("hidden")):h&&h.state.clarity<42?(this.elRoomWarn.textContent="MURKY POOL",this.elRoomWarn.classList.remove("hidden")):this.elRoomWarn.classList.add("hidden");const d=t.getMissionObjective();if(this.elMissionTitle.textContent=d.title,this.elMissionStep.textContent=d.step,t.phase==="dawn"?(this.elPhaseBtn.textContent="Open the Gates →",this.elPhaseBtn.classList.remove("hidden")):t.phase==="dusk"?(this.elPhaseBtn.textContent="Close Evening Ledger →",this.elPhaseBtn.classList.remove("hidden")):this.elPhaseBtn.classList.add("hidden"),this.elSuspFill.style.width=`${Math.round(e.awareness)}%`,e.awareness>60?(this.elStealthEye.className="eye-icon exposed",this.elStealthText.textContent=e.beingWatchedBy?`SEEN: ${e.beingWatchedBy.split(" ")[0].toUpperCase()}`:"SPOTTED"):e.awareness>12?(this.elStealthEye.className="eye-icon caution",this.elStealthText.textContent="SUSPICIOUS"):e.inSteamCover?(this.elStealthEye.className="eye-icon",this.elStealthText.textContent="SHROUDED IN STEAM"):e.crouching?(this.elStealthEye.className="eye-icon",this.elStealthText.textContent="CROUCHED · UNSEEN"):(this.elStealthEye.className="eye-icon",this.elStealthText.textContent="UNSEEN"),t.activeContract&&t.activeContract.accepted&&!t.activeContract.completed?(this.elContractPill.classList.remove("hidden"),this.elContractText.textContent=`${t.activeContract.targetName} — ${t.activeContract.methodLabel}`):this.elContractPill.classList.add("hidden"),e.carryItem){const f=e.carryItem;this.elCarry.textContent=f.type==="firewood"?"Oak Firewood Bundle [F drop]":f.type==="skimmer"?"Bronze Pool Skimmer [F drop]":f.type==="linen"?`Folded Linens (${f.state.toUpperCase()}) [F drop]`:`Dragging: ${f.npcName} [F release]`}else this.elCarry.textContent=e.beltItem==="hands"?"Empty Hands":`Belt: ${e.beltItem.toUpperCase()}`;this.elSkCraft.textContent=String(t.craftLevel),this.elSkHosp.textContent=String(t.hospitalityLevel),this.elSkSubt.textContent=String(t.subterfugeLevel),this.elHemlock.textContent=String(t.hemlockDoses);const u={hands:"1",pugio:"2",strigil:"3",mallet:"4",hemlock:"5"};if(document.querySelectorAll(".belt-slot").forEach(f=>{f.classList.toggle("active",!e.carryItem&&f.dataset.slot===u[e.beltItem])}),e.activeAction){const f=e.activeAction;this.elActionSvg.classList.remove("hidden");const g=220*(1-Math.min(1,f.progress));this.elActionProg.style.strokeDashoffset=String(g),this.elActionSweet.style.strokeDashoffset=String(176*(1-f.sweetSpotScore)),this.elActionSweet.style.stroke=f.sweetActive?"#6ce8a0":"rgba(215,168,79,0.45)",this.elMotionHint.classList.remove("hidden"),this.elMotionHint.textContent=f.sweetActive?`${f.label} · SWEET SPOT!`:f.motionHint}else this.elActionSvg.classList.add("hidden"),this.elMotionHint.classList.add("hidden");e.lookPrompt&&!this.activeDialogue?(this.elLookPrompt.classList.remove("hidden"),this.elLookName.textContent=e.lookPrompt.title,this.elLookActions.innerHTML=e.lookPrompt.lines.join("<br/>")):this.elLookPrompt.classList.add("hidden"),this.elFxHeat.style.opacity=(n==="caldarium"||n==="east_womens")&&c.temperature>50?String(Math.min(.85,(c.temperature-50)/22)):"0",this.elFxStealth.style.opacity=e.crouching?"0.65":"0",this.elFxDanger.style.opacity=t.watchActive||e.awareness>60?"0.65":"0"}}class U_{renderer;scene;camera;assets=new h_;sound=new u_;world;player;npcs;sim=new D_;hud;started=!1;paused=!1;gameOver=!1;clock=new Su;elapsed=0;guestSpawnTimer=5;maxGuestsToday=5;spawnedGuestsToday=0;currentLook=null;holdInteractDown=!1;duskSummaryShown=!1;aerialMode=!1;aerialTarget=new y(-5,0,-14);aerialAzimuth=0;aerialElevation=1.25;aerialRadius=112;aerialDragging=!1;aerialDragLastX=0;aerialDragLastY=0;aerialKeys=new Set;tmpForward=new y;tmpEye=new y;tmpDir=new y;isSoftwareWebGL=!1;composer;bloomPass;filmicPass;smaaPass;tourSpots={atrium:[0,z,8.2,0,-.04],great_bath:[0,z,8.2,0,-.04],gaius:[.2,z,-8.4,0,.02],temple_precinct:[-16.5,Ue,-38,Math.PI/2,.08],north_plaza:[19.5,ii,-32,Math.PI/2,.04],sacred_spring:[-22.1,z,-7.8,0,-.02],spring_priest_door:[-23.1,Ue,-23.7,Math.PI,-.22],vestibule_forecourt:[-23.3,z,17.5,0,-.04],south_gym:[-6,z,16,-1.45,-.02],latrines:[-16.8,cs,18.6,Math.PI,-.18],frigidarium:[-18.2,z,2.6,1.15,-.14],caldarium:[-30.5,Re,3.2,1.35,-.08],west_suite:[-30.5,Re,3.2,1.35,-.08],laconicum:[-34.2,Re,10.6,Math.PI*.92,-.06],tepidarium:[18.2,z,0,-Math.PI/2,-.12],east_womens:[32.4,Re,4.8,0,-.08],praefurnium:[-49.2,dt,11.2,-Math.PI/2,-.04],sw_furnace:[-49.2,dt,11.2,-Math.PI/2,-.04],ne_furnace:[34.3,Xt,-14.2,Math.PI,-.04],north_drain:[8,hs,-17,Math.PI/2,-.02],bridge_river:[108,7.5,16,-.35,-.18],aerial:[-5,28,-14,0,-1.25]};async boot(){const e=document.getElementById("game-canvas");try{const d=document.createElement("canvas"),u=d.getContext("webgl2")||d.getContext("webgl");if(u){const f=u.getExtension("WEBGL_debug_renderer_info"),g=f?String(u.getParameter(f.UNMASKED_RENDERER_WEBGL)||""):"";this.isSoftwareWebGL=/swiftshader|llvmpipe|software|softpipe|angle.*swift/i.test(g)}}catch{this.isSoftwareWebGL=!1}this.renderer=new q0({canvas:e,antialias:!0,powerPreference:"high-performance"});const t=this.isSoftwareWebGL?.75:Math.min(window.devicePixelRatio,1.5);this.renderer.setSize(window.innerWidth,window.innerHeight),this.renderer.setPixelRatio(t),this.renderer.shadowMap.enabled=!this.isSoftwareWebGL,this.renderer.shadowMap.type=xh,this.renderer.toneMapping=jo,this.renderer.toneMappingExposure=1.08,this.renderer.outputColorSpace=yt,this.scene=new iu,this.scene.background=new ge(8369372),this.scene.fog=new cl(14475994,.004),this.scene.environment=y_(this.renderer),this.scene.environmentIntensity=.34,this.camera=new kt(68,window.innerWidth/window.innerHeight,.08,720),this.scene.add(this.camera);const i=this.renderer.capabilities.isWebGL2?Math.min(4,this.renderer.capabilities.maxSamples||0):0,n=Math.max(1,Math.round(window.innerWidth*t)),s=Math.max(1,Math.round(window.innerHeight*t)),a=new Zt(n,s,{type:ri,samples:this.isSoftwareWebGL?0:i});this.composer=new mx(this.renderer,a),this.composer.setPixelRatio(t),this.composer.setSize(window.innerWidth,window.innerHeight);const o=new gx(this.scene,this.camera),l=o.render.bind(o);o.render=(d,u,f,g,v)=>{l(d,u,f,g,v),this.sceneDrawCalls=d.info.render.calls,this.sceneTriangles=d.info.render.triangles},this.composer.addPass(o),this.bloomPass=new ls(new Q(Math.max(1,Math.floor(window.innerWidth/2)),Math.max(1,Math.floor(window.innerHeight/2))),.28,.45,1.12),this.composer.addPass(this.bloomPass),this.composer.addPass(new _x),this.filmicPass=new Tu(T_),this.composer.addPass(this.filmicPass),this.smaaPass=new yx(n,s),this.composer.addPass(this.smaaPass),this.bloomPass.setSize(Math.max(1,Math.floor(window.innerWidth/2)),Math.max(1,Math.floor(window.innerHeight/2)));const c=document.getElementById("loading-bar-fill"),h=document.getElementById("loading-status");if(await this.assets.loadAll(this.renderer,(d,u)=>{c.style.width=`${d}%`,h.textContent=u}),this.world=new A_(this.assets),this.scene.add(this.world.group),this.isSoftwareWebGL){this.sim.graphicsQuality="medium",this.world.sunLight.castShadow=!1,this.world.furnaceLight.castShadow=!1;const d=document.getElementById("select-quality");d&&(d.value="medium")}this.player=new L_(this.camera,this.assets,this.sound),this.npcs=new I_(this.scene,this.assets,this.world,this.sound),this.hud=new N_({onPurchaseUpgrade:d=>{this.sim.purchaseUpgrade(d)&&(this.sound.playCoin(),this.hud.toast("Commissioned upgrade! Reputation increased.","skill"),d==="servusCount"&&this.syncServusHelpers(),Dr(this.sim.toSaveSnapshot()))},onSaveNow:()=>{Dr(this.sim.toSaveSnapshot()),this.hud.toast("Imperial Ledger saved to local archive.","skill")},onExportSave:()=>{f_(this.sim.toSaveSnapshot()),this.hud.toast("Exported save file as JSON.","normal")},onResetGame:()=>{d_(),this.sim.applySave(ks()),this.hud.closeLedger(),this.beginDay(1),this.hud.toast("Campaign reset to Day I — Opening Day.","warn")},onQualityChange:d=>this.applyGraphicsQuality(d),onToggleMute:()=>(this.sound.setMuted(!this.sound.muted),this.sound.muted),onAdvancePhase:()=>{this.sim.phase==="dawn"?this.openBathhouseGates():this.sim.phase==="dusk"&&this.showDuskSummary()},onCloseLedger:()=>{this.paused=!1,this.aerialMode||this.requestPointerLock()}}),this.wireCallbacks(),this.wireInputs(),this.wireTourBar(),this.setupTitleScreen(),this.camera.position.set(-10.8,3.1,0),this.camera.lookAt(8,1.3,0),this.npcs.spawnNpc("gaius",.2,Dt.topY,-11.8,{yaw:0}),window.__THERMAE__={TELEPORT_POINTS:this.tourSpots,startNewGame:()=>this.startSession(ks(),!1),teleport:(d,u,f,g=0,v=-.06)=>{this.aerialMode&&this.setAerialMode(!1,void 0,!1),this.player.position.set(d,u,f),this.player.yaw=g,this.player.pitch=v,this.player.roomId=_i(d,u,f),this.snapFogNextFrame=!0,this.scheduleImmediateFrame()},tour:d=>{if(d==="aerial")return this.hud.ledgerOpen&&this.hud.closeLedger(),this.paused=!1,this.setAerialMode(!0,{azimuth:0,elevation:1.25,radius:112,target:[-5,0,-14]}),!0;if(d==="topdown"||d==="blueprint")return this.hud.ledgerOpen&&this.hud.closeLedger(),this.paused=!1,this.setAerialMode(!0,{azimuth:0,elevation:1.55,radius:118,target:[-5,0,-14]}),!0;const u=this.tourSpots[d];return u?(this.hud.ledgerOpen&&this.hud.closeLedger(),this.aerialMode&&this.setAerialMode(!1,void 0,!1),this.paused=!1,this.player.position.set(u[0],u[1],u[2]),this.player.yaw=u[3],this.player.pitch=u[4],this.player.roomId=d==="bridge_river"?"north_plaza":_i(u[0],u[1],u[2]),this.snapFogNextFrame=!0,this.scheduleImmediateFrame(),!0):!1},setAerial:(d,u,f,g,v)=>(this.hud.ledgerOpen&&this.hud.closeLedger(),this.paused=!1,this.setAerialMode(d,{azimuth:u,elevation:f,radius:g,target:v},!1),{aerialMode:this.aerialMode,azimuth:this.aerialAzimuth,elevation:this.aerialElevation,radius:this.aerialRadius,target:[this.aerialTarget.x,this.aerialTarget.y,this.aerialTarget.z]}),openGates:()=>this.openBathhouseGates(),setQuality:(d,u=!1)=>this.applyGraphicsQuality(d,u),setManualHold:d=>{this.manualRenderHold=d,d||this.scheduleImmediateFrame()},renderOneFrame:()=>{this.softTimer!==null&&(window.clearTimeout(this.softTimer),this.softTimer=null),this.loop()},getState:()=>({day:this.sim.day,phase:this.sim.phase,room:this.player.roomId,aerialMode:this.aerialMode,denarii:this.sim.denarii,reputation:this.sim.reputation,caldariumTemp:Math.round(this.world.climates.caldarium.temperature),npcCount:this.npcs.npcs.length,softwareWebGL:this.isSoftwareWebGL,quality:this.sim.graphicsQuality,pixelRatio:this.renderer.getPixelRatio(),shadowEnabled:this.renderer.shadowMap.enabled&&this.world.sunLight.castShadow,drawCalls:this.sceneDrawCalls||this.renderer.info.render.calls,triangles:this.sceneTriangles||this.renderer.info.render.triangles,renderMs:Math.round(this.lastRenderMs*10)/10})},window.addEventListener("resize",()=>{const d=window.innerWidth,u=window.innerHeight,f=this.renderer.getPixelRatio();this.camera.aspect=d/u,this.camera.updateProjectionMatrix(),this.renderer.setSize(d,u),this.composer.setSize(d,u),this.smaaPass.setSize(Math.max(1,Math.round(d*f)),Math.max(1,Math.round(u*f))),this.bloomPass.setSize(Math.max(1,Math.floor(d/2)),Math.max(1,Math.floor(u/2)))}),this.clock.start(),this.loop()}wireTourBar(){const e=document.getElementById("tour-bar");e&&(window.location.search.includes("tour=1")&&e.classList.remove("hidden"),e.querySelectorAll("[data-tour]").forEach(t=>{t.addEventListener("click",i=>{i.stopPropagation();const n=t.dataset.tour;if(n==="pugio"){this.aerialMode&&this.setAerialMode(!1,void 0,!1),this.player.carryItem=null,this.player.beltItem=this.player.beltItem==="pugio"?"hands":"pugio",this.scheduleImmediateFrame();return}if(n==="ledger"){this.hud.ledgerOpen?this.hud.closeLedger():(this.paused=!0,this.hud.openLedger(this.sim,"upgrades")),this.scheduleImmediateFrame();return}if(n==="aerial"){this.hud.ledgerOpen&&this.hud.closeLedger(),this.paused=!1,this.setAerialMode(!0,{azimuth:0,elevation:1.25,radius:112,target:[-5,0,-14]});return}const s=this.tourSpots[n];s&&(this.hud.ledgerOpen&&this.hud.closeLedger(),this.aerialMode&&this.setAerialMode(!1,void 0,!1),this.paused=!1,this.player.position.set(s[0],s[1],s[2]),this.player.yaw=s[3],this.player.pitch=s[4],this.player.roomId=n==="bridge_river"?"north_plaza":_i(s[0],s[1],s[2]),this.snapFogNextFrame=!0,this.scheduleImmediateFrame())})}))}setupTitleScreen(){document.getElementById("loading-block").classList.add("hidden"),document.getElementById("title-actions").classList.remove("hidden");const e=!window.location.search.includes("tour=1"),t=ch(),i=document.getElementById("btn-continue");t&&(i.classList.remove("hidden"),i.textContent=`Continue Shift (Day ${t.day} · ${t.denarii} Denarii)`,i.addEventListener("click",()=>{const s=document.getElementById("select-quality").value;t.graphicsQuality=s,this.startSession(t,e)})),document.getElementById("btn-new-game").addEventListener("click",()=>{const s=ks();s.graphicsQuality=document.getElementById("select-quality").value,this.startSession(s,e)});const n=document.getElementById("input-import-save");document.getElementById("btn-import-save").addEventListener("click",()=>n.click()),n.addEventListener("change",async()=>{const s=n.files?.[0];if(!s)return;const a=p_(await s.text());a?this.startSession(a):this.hud.toast("Invalid save JSON file.","danger")})}startSession(e,t=!0){this.sound.unlock(),this.sim.applySave(e),this.applyGraphicsQuality(e.graphicsQuality),document.getElementById("title-overlay").classList.add("hidden"),this.hud.showHud(),this.started=!0,this.paused=!1,this.gameOver=!1,this.beginDay(e.day),t&&this.requestPointerLock()}beginDay(e){this.aerialMode&&this.setAerialMode(!1,void 0,!1),this.duskSummaryShown=!1,this.gameOver=!1,this.paused=!1,this.hud.closeDialogue(),this.npcs.clearAllExceptPermanent(),this.sim.startDawn(e,this.world),this.syncServusHelpers(),this.player.position.set(0,z,8.2),this.player.yaw=0,this.player.pitch=-.04,this.player.roomId="atrium",this.player.carryItem=null,this.player.beltItem="hands",this.player.activeAction=null,this.world.skimmerWorldMesh&&(this.world.skimmerWorldMesh.visible=!0),this.npcs.spawnNpc("plebeian",17.5,z,15.8,{gender:"male",activityFocus:"gym",isAmbient:!0}),this.npcs.spawnNpc("plebeian",-5,z,15.8,{gender:"male",activityFocus:"gym",isAmbient:!0}),this.npcs.spawnNpc("plebeian",-19.5,Ue,-37.2,{gender:"female",activityFocus:"worship",isAmbient:!0,yaw:-Math.PI/2}),this.npcs.spawnNpc("merchant",-23.1,Ue,-25.8,{name:"Sacerdos Sulis",gender:"male",activityFocus:"priest",isAmbient:!0,yaw:0}),this.npcs.spawnNpc("merchant",3.5,Ue,-32,{gender:"male",activityFocus:"plaza",isAmbient:!0}),this.npcs.spawnNpc("plebeian",32.4,Re,3.2,{gender:"female",activityFocus:"bath",isAmbient:!0}),this.npcs.spawnNpc("plebeian",-32.8,Re,3.2,{gender:"male",activityFocus:"bath",isAmbient:!0}),this.spawnedGuestsToday=0,this.maxGuestsToday=Math.min(10,5+e),this.guestSpawnTimer=2.5,Dr(this.sim.toSaveSnapshot()),e===1?this.hud.toast("Day I Dawn: Meet Gaius in the Great Bath North Alcove to prepare Aquae Sulis.","normal"):e===2?this.hud.toast("Day II Dawn: Senator Crassus inspects Aquae Sulis today! Check the SW Furnace Yard (S2) table for a wax-sealed offer…","warn"):this.hud.toast(`Day ${e} Dawn: A new wax-sealed contract awaits in the SW Furnace Yard (S2).`,"normal")}syncServusHelpers(){const e=this.npcs.npcs.filter(t=>t.role==="servus");for(let t=e.length;t<this.sim.upgrades.servusCount;t++){const i=this.sim.servusOrders[t]??"atrium";this.npcs.spawnNpc("servus",10+t*1.4,z,8.2,{servusOrder:i,servusIndex:t})}}openBathhouseGates(){this.sim.phase==="dawn"&&(this.sim.advanceToOpenHours(),this.world.setDoorOpen("door_entrance",!0),this.sound.playDoor(!0),this.hud.toast("The Sanctuary & Bath House Gates swing open! Pilgrims & bathers enter Aquae Sulis.","skill"))}wireCallbacks(){this.sim.onSkillLevelUp=(e,t)=>{const i=e==="craft"?"Thermae Craft":e==="hospitality"?"Hospitality & Rhetoric":"Subterfuge";this.sound.playSkillUp(),this.hud.toast(`${i} reached Level ${t}! Tasks are now smoother and faster.`,"skill")},this.sim.onPhaseChanged=e=>{if(e==="dusk"){this.hud.toast("Dusk descends — braziers flare. Send off stragglers and clean any evidence!","warn");for(const t of this.npcs.npcs)(t.role==="plebeian"||t.role==="merchant"||t.role==="senator")&&t.state!=="dead"&&t.state!=="dragged"&&t.state!=="incinerated"&&t.state!=="gone"&&(t.role==="senator"&&this.sim.crassusOutcome==="pending"&&this.evaluateCrassusHonestDeparture(t),t.state="leaving",t.path=this.npcs.buildPathTo(t.position,this.npcs.getNearestPublicExit(t.position),this.npcs.getAccessLevel(t)))}},this.sim.onToast=(e,t)=>this.hud.toast(e,t),this.npcs.onToast=(e,t)=>this.hud.toast(e,t),this.npcs.onGuestPaid=(e,t,i)=>{const n=e+t;this.sim.denarii+=n,this.sim.tally.entryFees+=e,this.sim.tally.tips+=t,e>0&&(this.sim.tally.guestsServed++,this.sim.totalGuestsServed++),t>0&&(this.sound.playCoin(),this.hud.toast(`${i} left a generous +${t} Denarii tip!`,"skill"))},this.npcs.onNpcDied=e=>{this.sim.totalKills++,this.sim.tally.killsToday++,(e.deathCause==="blade"?this.npcs.alertNearbyWitnesses(e.position,"a brutal stabbing",9,this.sim.subterfugeLevel,e.id):!1)||(this.sim.totalCleanKills++,this.sim.grantSkillXp("subterfuge",28)),e.role==="senator"&&(this.sim.crassusOutcome="assassinated",this.hud.toast("Senator Crassus is dead! Drag his body to the SW Furnace (S2) and wipe all traces!","warn"));const i=this.sim.activeContract;if(i&&!i.completed&&(e.name===i.targetName||i.targetRole==="senator"&&e.role==="senator")){const n=i.preferredMethod==="any"||i.preferredMethod===e.deathCause||i.targetRole==="senator"&&(e.deathCause==="overheat"||e.deathCause==="poison");i.bonusEarned=n,this.hud.toast(`Contract target eliminated! Burn ${e.name}'s body in the furnace to claim payout.`,"skill")}this.sim.tally.killsToday>=2&&!this.sim.watchActive&&(this.sim.watchSuspicion+=55,this.sim.watchSuspicion>=100&&this.summonCityWatch("rumors of mysterious collapses inside the baths"))},this.npcs.onWitnessEscaped=(e,t)=>{this.sim.reputation=Math.max(0,this.sim.reputation-14),this.summonCityWatch(`a panicked witness reported ${t}`)},this.npcs.onGuardCaughtRedHanded=e=>{this.triggerArrest(e)},this.npcs.onGuardFoundMinor=(e,t)=>{this.hud.toast(`Watch Optio spotted ${t}! Speak to him immediately [E] to bluff or bribe!`,"danger"),e.stateTimer=8}}evaluateCrassusHonestDeparture(e){e.satisfaction>=78?(this.sim.crassusOutcome="honored",this.sim.denarii+=220,this.sim.reputation=Math.min(100,this.sim.reputation+24),this.sim.grantSkillXp("hospitality",55),this.sound.playSkillUp(),this.hud.toast("Senator Crassus praises your Imperial Baths! +220 Denarii & +24 Reputation!","skill")):(this.sim.crassusOutcome="disgraced",this.sim.reputation=Math.max(5,this.sim.reputation-16),this.hud.toast("Senator Crassus departs displeased with the bathhouse standards. (-16 Reputation)","danger"))}summonCityWatch(e){if(this.sim.watchActive){this.sim.watchTimer=Math.min(75,this.sim.watchTimer+20);return}this.sim.watchActive=!0,this.sim.watchTimer=55,this.sim.tally.watchVisits++,this.sound.playWatchHorn(),this.hud.toast(`ROMAN CITY WATCH ENTERING: ${e}! Hide bodies, scrub blood & vent the Caldarium!`,"danger"),this.npcs.spawnNpc("guard",-23.8,z,25.6,{name:"Watch Optio Marcus"}),this.npcs.spawnNpc("guard",-22.8,z,25.6,{name:"Watch Legionary Titus"})}triggerArrest(e){this.gameOver||(this.aerialMode&&this.setAerialMode(!1,void 0,!1),this.gameOver=!0,this.paused=!0,this.holdInteractDown=!1,this.player.activeAction=null,document.exitPointerLock?.(),this.hud.closeDialogue(),this.sound.playWatchHorn(),this.hud.showSummaryModal({crest:"COHORTES URBANAE · ARRESTED",heading:"Seized by the Roman City Watch",rows:[["Charge",`Caught with ${e}`],["Day",`Day ${this.sim.day}`],["Treasury Seized",`${Math.round(this.sim.denarii)} Denarii`],["House Reputation",`${Math.round(this.sim.reputation)} / 100`]],buttons:[{label:"Reload Dawn of Current Day",primary:!0,onClick:()=>{const t=ch()??this.sim.toSaveSnapshot();this.sim.applySave(t),this.beginDay(t.day),this.requestPointerLock()}}]}))}showDuskSummary(){if(this.duskSummaryShown||this.gameOver)return;this.aerialMode&&this.setAerialMode(!1,void 0,!1),this.duskSummaryShown=!0,this.paused=!0,this.player.activeAction=null,document.exitPointerLock?.(),this.hud.closeDialogue();const e=this.npcs.npcs.filter(s=>s.state==="dead"||s.state==="dragged").length;e>0&&(this.sim.reputation=Math.max(0,this.sim.reputation-e*15));const t=this.sim.day+1,i=this.sim.toSaveSnapshot();i.day=t,Dr(i);const n=this.sim.tally;this.hud.showSummaryModal({crest:`DUSK LEDGER · DAY ${this.sim.day} COMPLETE`,heading:"Evening Tally of Thermae Imperium",rows:[["Entry Fees & Tips",`+${n.entryFees+n.tips} Denarii (${n.guestsServed} bathers)`],["Stolen Purses & Contracts",`+${n.lootDenarii+n.contractPayout} Denarii`],["Watch Bribes Paid",`-${n.bribesPaid} Denarii`],["Treasury Balance",`${Math.round(this.sim.denarii)} Denarii`],["House Reputation",`${Math.round(this.sim.reputation)} / 100`],["Eliminations / Burned",`${n.killsToday} killed · ${n.bodiesBurned} incinerated`],["Unhidden Corpses Left",e>0?`${e} (-${e*15} Rep!)`:"None (Spotless)"],["Skills (Craft/Hosp/Subt)",`Lv ${this.sim.craftLevel} / Lv ${this.sim.hospitalityLevel} / Lv ${this.sim.subterfugeLevel}`]],buttons:[{label:`Begin Day ${t} (Dawn Prep)`,primary:!0,onClick:()=>{this.beginDay(t),this.requestPointerLock()}},{label:"Open Upgrade Ledger First",onClick:()=>{this.beginDay(t),this.paused=!0,this.hud.openLedger(this.sim,"upgrades")}}]})}setAerialMode(e,t,i=!0){this.aerialMode=e,this.aerialDragging=!1,this.aerialKeys.clear();const n=document.getElementById("btn-aerial-toggle"),s=document.getElementById("aerial-banner"),a=document.getElementById("reticle-wrap"),o=document.getElementById("hud-bottom-left"),l=document.getElementById("hud-belt");if(e){typeof t?.azimuth=="number"&&(this.aerialAzimuth=t.azimuth),typeof t?.elevation=="number"&&(this.aerialElevation=Math.max(.12,Math.min(1.55,t.elevation))),typeof t?.radius=="number"&&(this.aerialRadius=Math.max(22,Math.min(240,t.radius))),t?.target&&t.target.length===3&&this.aerialTarget.set(t.target[0],t.target[1],t.target[2]),this.holdInteractDown=!1,this.cancelActiveAction(),this.player.clearKeys(),document.exitPointerLock?.(),this.hud.setPointerBanner(!1);for(const h of this.camera.children)h.visible=!1;a?.classList.add("hidden"),o?.classList.add("hidden"),l?.classList.add("hidden"),s?.classList.remove("hidden"),n&&(n.textContent="First-Person [O]"),this.syncAerialCameraTransform(),this.world.setActiveLevel("north_plaza",this.camera.position.y,this.camera.position.x,this.camera.position.z),this.world.updateSunShadowFocus(this.camera.position,!0);const c=this.scene.fog;c.color.copy(this.fogColorAerial),c.density=.00175,this.snapFogNextFrame=!0,this.scheduleImmediateFrame()}else{for(const h of this.camera.children)h.visible=!0;a?.classList.remove("hidden"),o?.classList.remove("hidden"),l?.classList.remove("hidden"),s?.classList.add("hidden"),n&&(n.textContent="Overview [O]");const c=this.player.crouching?1.08:1.66;this.camera.position.set(this.player.position.x,this.player.position.y+c,this.player.position.z),this.camera.rotation.order="YXZ",this.camera.rotation.y=this.player.yaw,this.camera.rotation.x=this.player.pitch,this.camera.rotation.z=0,i&&this.started&&!this.paused&&!this.gameOver&&!window.location.search.includes("tour=1")?this.requestPointerLock():this.hud.setPointerBanner(this.started&&!this.paused&&!this.gameOver&&!this.player.pointerLocked&&!this.hud.activeDialogue),this.snapFogNextFrame=!0,this.scheduleImmediateFrame()}}syncAerialCameraTransform(){const e=Math.cos(this.aerialElevation),t=Math.sin(this.aerialElevation),i=this.aerialTarget.x+this.aerialRadius*e*Math.sin(this.aerialAzimuth),n=Math.max(7.5,this.aerialTarget.y+this.aerialRadius*t),s=this.aerialTarget.z+this.aerialRadius*e*Math.cos(this.aerialAzimuth);this.camera.position.set(i,n,s),this.camera.lookAt(this.aerialTarget)}updateAerialCamera(e){let t=0,i=0;if((this.aerialKeys.has("KeyW")||this.aerialKeys.has("ArrowUp"))&&(t+=1),(this.aerialKeys.has("KeyS")||this.aerialKeys.has("ArrowDown"))&&(t-=1),(this.aerialKeys.has("KeyD")||this.aerialKeys.has("ArrowRight"))&&(i+=1),(this.aerialKeys.has("KeyA")||this.aerialKeys.has("ArrowLeft"))&&(i-=1),t!==0||i!==0){const n=Math.hypot(t,i);t/=n,i/=n;const s=(22+this.aerialRadius*.42)*e,a=Math.sin(this.aerialAzimuth),o=Math.cos(this.aerialAzimuth);this.aerialTarget.x+=(-a*t+o*i)*s,this.aerialTarget.z+=(-o*t-a*i)*s,this.aerialTarget.x=Math.max(-165,Math.min(165,this.aerialTarget.x)),this.aerialTarget.z=Math.max(-165,Math.min(145,this.aerialTarget.z))}this.syncAerialCameraTransform()}wireInputs(){const e=this.renderer.domElement;document.getElementById("btn-aerial-toggle")?.addEventListener("click",t=>{t.stopPropagation(),!(!this.started||this.paused||this.gameOver)&&this.setAerialMode(!this.aerialMode)}),e.addEventListener("click",()=>{!this.started||this.paused||this.gameOver||this.aerialMode||(this.sound.unlock(),!this.player.pointerLocked&&!this.hud.activeDialogue&&this.requestPointerLock())}),document.addEventListener("pointerlockchange",()=>{this.player.pointerLocked=document.pointerLockElement===e,this.hud.setPointerBanner(this.started&&!this.paused&&!this.gameOver&&!this.aerialMode&&!this.player.pointerLocked&&!this.hud.activeDialogue)}),e.addEventListener("mousedown",t=>{if(!(!this.started||this.paused||this.gameOver)&&this.aerialMode&&(t.button===0||t.button===2)){this.aerialDragging=!0,this.aerialDragLastX=t.clientX,this.aerialDragLastY=t.clientY;return}}),window.addEventListener("mousemove",t=>{if(!this.aerialMode||!this.aerialDragging)return;const i=t.clientX-this.aerialDragLastX,n=t.clientY-this.aerialDragLastY;this.aerialDragLastX=t.clientX,this.aerialDragLastY=t.clientY,this.aerialAzimuth-=i*.0065,this.aerialElevation=Math.max(.14,Math.min(1.55,this.aerialElevation+n*.0055)),this.syncAerialCameraTransform(),this.scheduleImmediateFrame()}),e.addEventListener("wheel",t=>{!this.started||this.paused||this.gameOver||!this.aerialMode||(t.preventDefault(),this.aerialRadius=Math.max(32,Math.min(220,this.aerialRadius+t.deltaY*.055)),this.syncAerialCameraTransform(),this.scheduleImmediateFrame())},{passive:!1}),window.addEventListener("mousedown",t=>{!this.started||this.paused||this.gameOver||this.aerialMode||t.button!==0||this.player.pointerLocked&&(this.holdInteractDown=!0,this.onInteractPressed())}),window.addEventListener("mouseup",t=>{this.aerialDragging=!1,t.button===0&&(this.holdInteractDown=!1,this.cancelActiveAction())}),window.addEventListener("keydown",t=>{if(!this.started||this.gameOver)return;if(this.aerialMode&&this.aerialKeys.add(t.code),this.hud.activeDialogue){if(t.code==="Digit1"){this.hud.selectDialogueIndex(0);return}if(t.code==="Digit2"){this.hud.selectDialogueIndex(1);return}if(t.code==="Digit3"){this.hud.selectDialogueIndex(2);return}if(t.code==="Digit4"){this.hud.selectDialogueIndex(3);return}if(t.code==="Escape"){this.hud.closeDialogue();return}}if(t.code==="Tab"){t.preventDefault(),this.hud.ledgerOpen?this.hud.closeLedger():(this.paused=!0,this.player.clearKeys(),this.aerialKeys.clear(),document.exitPointerLock?.(),this.hud.openLedger(this.sim));return}if(t.code==="Escape"){this.hud.ledgerOpen?this.hud.closeLedger():this.aerialMode?this.setAerialMode(!1):this.paused||(this.paused=!0,this.player.clearKeys(),this.hud.openLedger(this.sim,"settings"));return}if(this.paused)return;if(t.code==="KeyO"&&!t.repeat&&!this.hud.activeDialogue){this.setAerialMode(!this.aerialMode);return}if(t.code==="F9"){document.getElementById("tour-bar")?.classList.toggle("hidden");return}if(this.aerialMode)return;const i={Digit1:"hands",Digit2:"pugio",Digit3:"strigil",Digit4:"mallet",Digit5:"hemlock"};if(i[t.code]&&!this.hud.activeDialogue){this.player.carryItem?this.hud.toast("Drop what you are carrying [F] before drawing belt tools.","normal"):this.player.beltItem=i[t.code];return}t.code==="KeyE"&&!t.repeat&&(this.holdInteractDown=!0,this.onInteractPressed()),t.code==="KeyF"&&!t.repeat&&this.onDropOrDragPressed()}),window.addEventListener("keyup",t=>{this.aerialKeys.delete(t.code),t.code==="KeyE"&&(this.holdInteractDown=!1,this.cancelActiveAction())})}cancelActiveAction(){this.player.activeAction&&(this.player.activeAction=null)}requestPointerLock(){try{this.renderer.domElement.requestPointerLock?.()}catch{}}applyGraphicsQuality(e,t=!1){this.sim.graphicsQuality=e;const i=(t||!this.isSoftwareWebGL)&&e!=="low";let n=1,s=2048;e==="high"?(n=this.isSoftwareWebGL?t?1:.75:Math.min(window.devicePixelRatio,1.5),s=2048):e==="medium"?(n=this.isSoftwareWebGL?t?1:.75:Math.min(window.devicePixelRatio,1.25),s=1024):(n=this.isSoftwareWebGL?.6:1,s=512);const a=window.innerWidth,o=window.innerHeight;this.renderer.setPixelRatio(n),this.composer.setPixelRatio(n),this.composer.setSize(a,o),this.smaaPass.setSize(Math.max(1,Math.round(a*n)),Math.max(1,Math.round(o*n))),this.bloomPass.setSize(Math.max(1,Math.floor(a/2)),Math.max(1,Math.floor(o/2))),this.renderer.shadowMap.enabled=i,this.world.sunLight.castShadow=i,this.world.furnaceLight.castShadow=i,i&&this.world.sunLight.shadow.mapSize.x!==s&&(this.world.sunLight.shadow.mapSize.set(s,s),this.world.sunLight.shadow.map?.dispose(),this.world.sunLight.shadow.map=null)}computeLookTarget(){this.player.getEyePosition(this.tmpEye),this.player.getForwardVector(this.tmpForward);let e=1/0,t=null;for(const i of this.npcs.npcs){if(i.state==="incinerated"||i.state==="gone"||i.state==="dragged")continue;const n=i.state==="dead"?i.position.y+.25:i.position.y+1.25;this.tmpDir.set(i.position.x-this.tmpEye.x,n-this.tmpEye.y,i.position.z-this.tmpEye.z);const s=this.tmpDir.length();if(s>2.8)continue;this.tmpDir.divideScalar(Math.max(.001,s));const a=this.tmpDir.dot(this.tmpForward);if(a<.78)continue;const o=s*(1.25-a);o<e&&(e=o,t=this.describeNpcTarget(i,s))}for(const i of this.world.interactables){this.tmpDir.subVectors(i.position,this.tmpEye);const n=this.tmpDir.length();if(n>i.radius)continue;this.tmpDir.divideScalar(Math.max(.001,n));const s=this.tmpDir.dot(this.tmpForward),a=i.kind==="pool"||i.kind==="blood"?.58:.76;if(s<a||i.kind==="pool"&&this.player.carryItem?.type!=="skimmer")continue;const o=n*(1.3-s);o<e&&(e=o,t=this.describeWorldTarget(i,n))}return t}describeNpcTarget(e,t){const i=[];return e.state==="dead"?(i.push(`[F] Drag ${e.name}'s Body to Praefurnium`),e.corpseLooted||i.push(`[E] Loot Purse & Signet (${e.purseValue} Denarii)`),{type:"npc",npc:e,title:`${e.name} (Deceased)`,lines:i,dist:t}):(e.role==="gaius"?i.push("[E] Speak with Gaius (Briefing / Upgrades)"):e.role==="servus"?i.push(`[E] Order Helper (Currently: ${(e.servusOrder??"atrium").toUpperCase()})`):e.role==="guard"?i.push("[E] Speak with Watch Officer (Bluff / Bribe)"):(e.state==="needs_grooming"&&this.player.beltItem==="strigil"&&!this.player.carryItem?i.push("[Hold E/LMB] Oil & Strigil Grooming (Sweep smoothly!)"):e.state==="needs_grooming"&&i.push("Equip Bronze Strigil [3] to groom for tips"),this.player.beltItem==="pugio"&&!this.player.carryItem&&i.push('<span style="color:#ff7b72">[E/LMB] Silent Pugio Assassination</span>'),e.state==="soaking"&&!this.player.carryItem&&this.player.beltItem==="hands"&&nn.find(s=>s.id===e.targetPoolId)?.deepEnoughToDrown&&i.push('<span style="color:#ff9b70">[Hold E/LMB] Silently Drown in Deep Pool</span>'),i.push(`Mood: ${Math.round(e.satisfaction)}%${e.heatStress>25?` · Heatstroke ${Math.round(e.heatStress)}%`:""}`)),{type:"npc",npc:e,title:e.name,lines:i,dist:t})}describeWorldTarget(e,t){const i=[],n=this.player.carryItem,s=this.player.beltItem;switch(e.kind){case"door":{const a=this.world.doors.get(e.refId);a?.spec.isEntranceGate?i.push(this.sim.phase==="dawn"?"[E] Open Imperial Gates (Start Open Hours)":"Imperial Entrance Gate"):a?.barred?i.push('<span style="color:#ff9b70">BARRED FROM OUTSIDE</span>'):i.push(`[E] ${a?.open?"Close":"Open"} Door`);break}case"door_bar":{const a=this.world.doors.get(e.refId);i.push(a?.barred?"[Hold E] Remove Timber Locking Bar":'<span style="color:#ff9b70">[Hold E] Bar Caldarium Door Shut (Trap Bathers)</span>');break}case"valve":{const a=this.world.pools.get(e.refId);a?.state.valveBroken?i.push(s==="mallet"?"[Hold E/LMB] Repair Valve with Mallet":"BROKEN · Equip Mallet [4] to repair"):i.push(`[E] ${a?.state.valveOpen?"Shut":"Open"} Aqueduct Valve (Clarity ${Math.round(a?.state.clarity??0)}%)`);break}case"damper":{i.push(this.world.damperClosed?"[E] Open Steam Damper (Vent Lethal Heat)":'<span style="color:#ff9b70">[E] Seal Steam Damper (Overheat Caldarium)</span>');break}case"furnace":{n?.type==="body"?i.push(`<span style="color:#ff7b72">[E] Shove ${n.npcName}'s Body into Furnace (Destroy Evidence)</span>`):n?.type==="firewood"?i.push("[E] Feed Oak Firewood into Furnace"):n?.type==="linen"&&n.state==="bloody"?i.push("[E] Burn Blood-Soaked Linens"):i.push(`Fuel: ${Math.round(this.sim.furnaceFuel)}% · Bring firewood or bodies here`);break}case"bellows":i.push("[Hold E/LMB] Pump Furnace Bellows (Sweep rhythmically!)");break;case"woodpile":i.push(n?"Hands full [F to drop]":"[E] Pick Up Oak Firewood Bundle");break;case"linen_stand":n?.type==="linen"&&n.state==="clean"?i.push(`[E] Stock Clean Linens (${this.world.cleanLinenStock}/6)`):n?i.push("Hands full [F to drop]"):i.push(`[E] Take Folded Linen Towel (${this.world.cleanLinenStock}/6 stocked)`);break;case"wash_basin":n?.type==="linen"&&n.state!=="clean"?i.push("[Hold E/LMB] Rinse Linens Clean (slightly clouds Impluvium)"):i.push("Bring damp or bloodied linens here to rinse clean");break;case"skimmer_rack":i.push(n?.type==="skimmer"?"[E] Return Bronze Pool Skimmer":n?"Hands full [F to drop]":"[E] Pick Up Bronze Pool Skimmer");break;case"pool":{const a=this.world.pools.get(e.refId);i.push(`[Hold E/LMB] Skim ${a?.rect.name} (Sweep mouse! Clarity ${Math.round(a?.state.clarity??0)}%)`);break}case"blood":i.push(n?.type==="linen"?"[Hold E/LMB] Scrub Bloodstain with Linen (Sweep mouse!)":"[Hold E/LMB] Scrub Bloodstain (Faster with a Linen Towel!)");break;case"oil_amphora":{this.world.oilAlcoves.find(o=>o.state.id===e.refId)?.state.poisoned?i.push('<span style="color:#6ce0a8">TAINTED WITH HEMLOCK — Awaiting next bather</span>'):s==="hemlock"&&!n&&this.sim.hemlockDoses>0?i.push('<span style="color:#ff9b70">[Hold E/LMB] Slip Hemlock into Bath Oil</span>'):i.push("Campanian Bath Oil · Equip Hemlock [5] to tamper");break}case"cubby":{const a=this.world.cubbies.find(o=>o.state.id===e.refId);a?.state.hasLoot&&!a.state.looted?i.push(`<span style="color:#f2ca77">[Hold E/LMB] Steal Guest Purse (~${a.state.lootValue} Denarii)</span>`):i.push("Empty Apodyterium Changing Cubby");break}case"contract_table":{const a=this.sim.activeContract;a?a.completed?i.push(`Fulfilled: ${a.title}`):i.push(`[E] Inspect Crimson Wax Contract (${a.title})`):i.push("No sealed letters today — check back on Day II+");break}case"hemlock_stash":i.push(this.sim.hemlockDoses<3?"[E] Refill Hemlock Phial (Max 3)":"Hemlock Phial Full (3/3)");break}return{type:"world",worldItem:e,title:e.label,lines:i,dist:t}}onDropOrDragPressed(){if(this.player.carryItem){if(this.player.carryItem.type==="body"){const e=this.npcs.npcs.find(t=>t.id===this.player.carryItem?.npcId);e&&(e.state="dead",this.hud.toast(`Released ${e.name}'s body.`,"normal"))}else this.player.carryItem.type==="skimmer"&&this.world.skimmerWorldMesh&&(this.world.skimmerWorldMesh.visible=!0);this.player.carryItem=null;return}if(this.currentLook?.type==="npc"&&this.currentLook.npc?.state==="dead"){const e=this.currentLook.npc;e.state="dragged",this.player.carryItem={type:"body",npcId:e.id,npcName:e.name},this.player.beltItem="hands",this.hud.toast(`Dragging ${e.name} — haul down a hidden service door to the Praefurnium furnace!`,"warn")}}onInteractPressed(){if(!this.currentLook){!this.player.carryItem&&this.player.beltItem!=="hands"&&this.player.triggerSwing();return}if(this.currentLook.type==="npc"&&this.currentLook.npc){this.handleNpcInteract(this.currentLook.npc);return}this.currentLook.type==="world"&&this.currentLook.worldItem&&this.handleWorldInteract(this.currentLook.worldItem)}handleNpcInteract(e){if(e.state==="dead"){e.corpseLooted?this.onDropOrDragPressed():(e.corpseLooted=!0,this.sim.denarii+=e.purseValue,this.sim.tally.lootDenarii+=e.purseValue,this.sim.grantSkillXp("subterfuge",12),this.sound.playCoin(),this.hud.toast(`Looted ${e.purseValue} Denarii and a signet ring from ${e.name}.`,"skill"));return}if(e.role==="gaius"){this.openGaiusDialogue();return}if(e.role==="servus"){this.openServusDialogue(e);return}if(e.role==="guard"){this.openGuardDialogue(e);return}if(this.player.beltItem==="pugio"&&!this.player.carryItem){this.player.triggerSwing(),this.sound.playStab(),this.npcs.killNpc(e,"blade"),this.hud.toast(`Eliminated ${e.name} with the Pugio. Clean the blood and burn the body!`,"warn");return}if(e.state==="soaking"&&!this.player.carryItem&&this.player.beltItem==="hands"){const t=nn.find(i=>i.id===e.targetPoolId);if(t?.deepEnoughToDrown){const i=Math.max(1.5,3.2-(this.sim.subterfugeLevel-1)*.16);this.player.activeAction={kind:"drown_victim",targetId:e.id,label:`Drowning ${e.name}`,motionHint:"HOLD STEADY & WATCH DOORWAYS",progress:0,baseDuration:i,sweetSpotScore:0,sweetActive:!0,needsMotion:!1,soundTimer:.1,onComplete:()=>{this.npcs.killNpc(e,"drown"),this.hud.toast(`${e.name} drowned silently in the ${t.name}. Drag the body before bathers see!`,"warn")}};return}}if(e.state==="needs_grooming"&&this.player.beltItem==="strigil"&&!this.player.carryItem){const t=Math.max(1.6,3.4-(this.sim.hospitalityLevel-1)*.18);this.player.activeAction={kind:"groom_guest",targetId:e.id,label:`Grooming ${e.name}`,motionHint:"SWEEP MOUSE SMOOTHLY FOR BIGGER TIPS",progress:0,baseDuration:t,sweetSpotScore:0,sweetActive:!1,needsMotion:!0,soundTimer:.1,onComplete:i=>{e.groomed=!0,e.state="lounging",e.satisfaction=Math.min(100,e.satisfaction+18+i*15);const n=this.sim.upgrades.oilAlcoves*12,s=Math.round((12+i*16+n)*(e.role==="senator"?2:e.role==="merchant"?1.4:1));this.sim.denarii+=s,this.sim.tally.tips+=s,this.sim.grantSkillXp("hospitality",Math.round(18+i*18)),this.sound.playCoin();const a=this.world.oilAlcoves.find(o=>o.state.id===e.targetAlcoveId);a&&a.state.poisoned?(a.state.poisoned=!1,this.npcs.triggerPoisonOnNpc(e),this.hud.toast(`Applied hemlock-tainted oil to ${e.name} (+${s} Denarii). Give them a few moments…`,"warn")):this.hud.toast(`Exquisite strigil grooming for ${e.name}! +${s} Denarii tip.`,"skill")}}}}handleWorldInteract(e){const t=this.player.carryItem,i=this.player.beltItem;switch(e.kind){case"door":{const n=this.world.doors.get(e.refId);if(!n)return;if(n.spec.isEntranceGate){this.sim.phase==="dawn"&&this.openBathhouseGates();return}if(n.barred){this.sound.playBarLatch(),this.hud.toast(`${n.spec.label} is barred from the outside!`,"warn");return}this.world.setDoorOpen(n.spec.id,!n.open),this.sound.playDoor(n.spec.barrable);break}case"door_bar":{const n=this.world.doors.get(e.refId);if(!n)return;const s=!n.barred,a=Math.max(.7,(this.sim.upgrades.latchReinforce?1:1.9)-(this.sim.subterfugeLevel-1)*.08),o=n.spec.id==="door_womens_caldarium"?"Women's East Caldarium":"Men's West Caldarium";this.player.activeAction={kind:"bar_door",targetId:n.spec.id,label:s?`Barring ${o} Door`:"Unbarring Door",motionHint:"HOLD TO SLIDE TIMBER BAR",progress:0,baseDuration:a,sweetSpotScore:0,sweetActive:!0,needsMotion:!1,soundTimer:.2,onComplete:()=>{this.world.setDoorBarred(n.spec.id,s),this.sound.playBarLatch(),s?(this.sim.grantSkillXp("subterfuge",14),this.hud.toast(`${o} door BARRED shut! Remember to unbar it before guests or Watch notice.`,"warn")):this.hud.toast(`Removed the ${o} timber bar.`,"normal")}};break}case"valve":{const n=this.world.pools.get(e.refId);if(!n)return;if(n.state.valveBroken){if(i!=="mallet"){this.hud.toast("Equip your Repair Mallet [4] to mend the sprung bronze valve!","warn");return}const s=Math.max(1.2,2.8-(this.sim.craftLevel-1)*.16);this.player.activeAction={kind:"repair_fixture",targetId:n.rect.id,label:"Repairing Aqueduct Valve",motionHint:"TAP/SWEEP MALLET STEADILY",progress:0,baseDuration:s,sweetSpotScore:0,sweetActive:!1,needsMotion:!0,soundTimer:.1,onComplete:a=>{n.state.valveBroken=!1,n.state.valveOpen=!0,this.sim.grantSkillXp("craft",Math.round(22+a*14)),this.hud.toast(`Repaired the ${n.rect.name} valve! Fresh spring water flows again.`,"skill")}};return}n.state.valveOpen=!n.state.valveOpen,this.sound.playDoor(!1),n.rect.id==="impluvium"&&n.state.valveOpen?(this.sim.flushedImpluviumToday=!0,this.sim.grantSkillXp("craft",14),this.hud.toast("Opened the Atrium Aqueduct Inlet! Turquoise spring water is flushing the Impluvium.","skill")):this.hud.toast(`${n.rect.name} valve ${n.state.valveOpen?"OPENED":"CLOSED"}.`,"normal");break}case"damper":{this.world.damperClosed=!this.world.damperClosed,this.sound.playBarLatch(),this.world.damperClosed?this.hud.toast("Caldarium steam damper SEALED! Chamber heat will climb to lethal temperatures!","warn"):this.hud.toast("Caldarium steam damper OPENED. Venting excess heat safely.","normal");break}case"woodpile":{if(t)return;this.player.carryItem={type:"firewood"},this.player.beltItem="hands",this.sound.playNoiseBurst(520,.14,.14),this.hud.toast("Picked up Oak Firewood bundle. Haul it to the Hypocaust Furnace.","normal");break}case"furnace":{if(this.world.fireboxOpenAnim=1,t?.type==="body"){const n=this.npcs.npcs.find(s=>s.id===t.npcId);if(n){this.npcs.incinerateNpc(n),this.sim.tally.bodiesBurned++,this.sim.grantSkillXp("subterfuge",32),this.player.carryItem=null,this.hud.toast(`${n.name}'s remains reduced to silent ash in the Hypocaust Furnace!`,"skill");const s=this.sim.activeContract;if(s&&!s.completed&&(n.name===s.targetName||s.targetRole==="senator"&&n.role==="senator")){s.completed=!0;const a=s.rewardDenarii+(s.bonusEarned?s.bonusDenarii:0);this.sim.denarii+=a,this.sim.tally.contractPayout+=a,this.sound.playCoin(),this.hud.toast(`WAX CONTRACT FULFILLED! Earned +${a} Denarii${s.bonusEarned?" (includes clean method bonus!)":""}`,"skill")}}}else t?.type==="firewood"?(this.sim.stokeFurnace(),this.player.carryItem=null,this.sound.playFurnaceWhoosh(),this.hud.toast(`Stoked Hypocaust Furnace! Fuel now at ${Math.round(this.sim.furnaceFuel)}%.`,"skill")):t?.type==="linen"&&t.state==="bloody"?(this.player.carryItem=null,this.sound.playFurnaceWhoosh(),this.hud.toast("Burned blood-soaked linens in the furnace. Evidence destroyed.","skill")):this.hud.toast("Bring Oak Firewood, bloodied linens, or a body to the firebox.","normal");break}case"bellows":{const n=Math.max(1.2,2.4-(this.sim.craftLevel-1)*.1);this.player.activeAction={kind:"pump_bellows",targetId:"bellows",label:"Pumping Draft Bellows",motionHint:"SWEEP MOUSE IN STEADY RHYTHM",progress:0,baseDuration:n,sweetSpotScore:0,sweetActive:!1,needsMotion:!0,soundTimer:.1,onComplete:s=>{this.world.bellowsPumpAnim=1,this.sim.pumpBellows(s),this.sound.playFurnaceWhoosh(),this.hud.toast("The hypocaust roars hotter — heat surges toward the Caldarium!","skill")}};break}case"linen_stand":{t?.type==="linen"&&t.state==="clean"?(this.world.cleanLinenStock=Math.min(6,this.world.cleanLinenStock+1),this.world.syncLinenVisuals(),this.player.carryItem=null,this.sim.stockedLinensToday=!0,this.sim.grantSkillXp("craft",10),this.hud.toast(`Stocked fresh linens (${this.world.cleanLinenStock}/6).`,"skill")):t||(this.player.carryItem={type:"linen",state:"clean"},this.player.beltItem="hands",this.world.cleanLinenStock>0&&(this.world.cleanLinenStock--,this.world.syncLinenVisuals()),this.hud.toast("Carrying folded Roman linen towels (use to restock stands or scrub blood).","normal"));break}case"wash_basin":{if(t?.type==="linen"&&t.state!=="clean"){const n=t.state==="bloody",s=Math.max(1.2,2.4-(this.sim.craftLevel-1)*.12);this.player.activeAction={kind:"rinse_linen",targetId:"wash_basin",label:"Rinsing Linens",motionHint:"SWEEP MOUSE TO WASH CLEAN",progress:0,baseDuration:s,sweetSpotScore:0,sweetActive:!1,needsMotion:!0,soundTimer:.1,onComplete:()=>{this.player.carryItem={type:"linen",state:"clean"};const a=this.world.pools.get("impluvium");a&&(a.state.clarity=Math.max(15,a.state.clarity-6),n&&(a.state.bloodLevel=Math.min(100,a.state.bloodLevel+18))),this.sim.grantSkillXp("craft",12),this.hud.toast(n?"Washed blood from linens — watch the Impluvium water tint!":"Linens rinsed fresh and crisp!",n?"warn":"skill")}}}break}case"skimmer_rack":{t?.type==="skimmer"?(this.player.carryItem=null,this.world.skimmerWorldMesh&&(this.world.skimmerWorldMesh.visible=!0)):t||(this.player.carryItem={type:"skimmer"},this.player.beltItem="hands",this.world.skimmerWorldMesh&&(this.world.skimmerWorldMesh.visible=!1),this.hud.toast("Picked up Bronze Pool Skimmer. Hold [E/LMB] & sweep over any pool.","normal"));break}case"pool":{if(t?.type!=="skimmer")return;const n=this.world.pools.get(e.refId);if(!n)return;const s=Math.max(1.4,2.8-(this.sim.craftLevel-1)*.14);this.player.activeAction={kind:"skim_pool",targetId:n.rect.id,label:`Skimming ${n.rect.name}`,motionHint:"SWEEP SKIMMER SMOOTHLY ACROSS WATER",progress:0,baseDuration:s,sweetSpotScore:0,sweetActive:!1,needsMotion:!0,soundTimer:.1,onComplete:a=>{n.state.clarity=Math.min(100,n.state.clarity+26+a*20),n.state.bloodLevel=Math.max(0,n.state.bloodLevel-18),this.sim.grantSkillXp("craft",Math.round(14+a*12)),this.hud.toast(`Skimmed ${n.rect.name} — clarity now ${Math.round(n.state.clarity)}%!`,"skill")}};break}case"blood":{const n=t?.type==="linen",s=Math.max(1.2,(n?2.4:4.2)-(this.sim.craftLevel-1)*.14);this.player.activeAction={kind:"scrub_blood",targetId:e.refId,label:"Scrubbing Marble Bloodstain",motionHint:"SWEEP MOUSE BACK & FORTH TO SCRUB FASTER",progress:0,baseDuration:s,sweetSpotScore:0,sweetActive:!1,needsMotion:!0,soundTimer:.1,onComplete:a=>{this.world.scrubBloodStain(e.refId,1),t?.type==="linen"&&(this.player.carryItem={type:"linen",state:"bloody"}),this.sim.grantSkillXp("subterfuge",Math.round(14+a*10)),this.hud.toast("Bloodstain scrubbed spotless from the marble!","skill")}};break}case"oil_amphora":{const n=this.world.oilAlcoves.find(a=>a.state.id===e.refId);if(!n||n.state.poisoned)return;if(i!=="hemlock"||t||this.sim.hemlockDoses<=0){this.hud.toast("Equip Hemlock Phial [5] (refill in Praefurnium) to taint bath oil.","normal");return}const s=Math.max(1.1,2.3-(this.sim.subterfugeLevel-1)*.12);this.player.activeAction={kind:"poison_oil",targetId:n.state.id,label:"Pouring Hemlock into Bath Oil",motionHint:"STEADY HANDS · WATCH FOR WITNESSES",progress:0,baseDuration:s,sweetSpotScore:0,sweetActive:!0,needsMotion:!1,soundTimer:.15,onComplete:()=>{n.state.poisoned=!0,n.state.poisonedByPlayer=!0,this.sim.hemlockDoses=Math.max(0,this.sim.hemlockDoses-1),this.sim.grantSkillXp("subterfuge",20),this.sound.playPoisonPour(),this.hud.toast("Tainted the Tepidarium bath oil amphora with Hemlock!","warn")}};break}case"cubby":{const n=this.world.cubbies.find(a=>a.state.id===e.refId);if(!n||!n.state.hasLoot||n.state.looted)return;const s=Math.max(1.1,2.5-(this.sim.subterfugeLevel-1)*.14);this.player.activeAction={kind:"loot_cubby",targetId:n.state.id,label:"Rummaging Guest Cubby",motionHint:"HOLD STEADY · DON'T LET BATHERS SEE",progress:0,baseDuration:s,sweetSpotScore:0,sweetActive:!0,needsMotion:!1,soundTimer:.25,onComplete:()=>{n.state.looted=!0,n.state.hasLoot=!1,n.purseNode&&(n.purseNode.visible=!1),this.sim.denarii+=n.state.lootValue,this.sim.tally.lootDenarii+=n.state.lootValue,this.sim.grantSkillXp("subterfuge",18),this.sound.playCoin(),this.hud.toast(`Pilfered +${n.state.lootValue} Denarii from guest changing cubby!`,"skill")}};break}case"contract_table":{const n=this.sim.activeContract;if(!n||n.completed){this.hud.toast("Only cold tallow and ash on the service table right now.","normal");return}this.hud.openDialogue({speaker:"Crimson Wax-Sealed Scroll",role:"Anonymous Roman Commission",text:`"${n.title}" — ${n.description} Reward: ${n.rewardDenarii} Denarii (+${n.bonusDenarii} Denarii bonus for: ${n.methodLabel}).`,choices:[{label:n.accepted?"Seal kept — I know my target.":"Break the crimson seal and accept the contract",onSelect:()=>{n.accepted=!0,this.hud.closeDialogue(),this.hud.toast(`Accepted Wax Contract: ${n.targetName}!`,"warn")}},{label:"Leave it untouched for now",onSelect:()=>this.hud.closeDialogue()}]});break}case"hemlock_stash":{this.sim.hemlockDoses<3&&(this.sim.hemlockDoses=3,this.sound.playPoisonPour(),this.hud.toast("Refilled Hemlock Apothecary Phial (3/3 doses on belt [5]).","skill"));break}}}openGaiusDialogue(){this.sim.spokeToGaiusToday=!0;const e=this.sim.day===2&&this.sim.crassusOutcome==="pending",t=this.sim.day===1?"Salve, Bathkeeper! Welcome to Aquae Sulis — our 1:1 4th-century Baths of Bath. From the Great Bath you command the Men's West Suite (Circular Bath, Raised Hypocaust Room L, Oblong Bath, Laconicum M & West Caldarium O/P), the Women's East Suite (Lucas Bath & Rooms D -> E -> F), and the sunlit South Outdoor Roman Gym. Turn the Great Bath NW thermal sluice valve, stoke the exterior SW Furnace (S2), and keep linens ready before opening the Bath House gates!":e?"Salve! Today is the Senatorial Inspection. Senator Marcus Crassus expects gleaming emerald water in the Great Bath, fragrant oils across both the Men's West Suite and Women's East Suite, brisk bouts in the South Outdoor Gym, and roaring steam from our exterior sunken furnaces (S1 & S2). Keep our ledger spotless… and watch the shadows in the SW stoking yard.":`Salve, Bathkeeper! Day ${this.sim.day} dawns crisp over Aquae Sulis. Our treasury holds ${Math.round(this.sim.denarii)} Denarii. Shall we commission new fixtures or open the Bath House gates?`;this.hud.openDialogue({speaker:"Gaius the Architect",role:"Imperial Steward of Aquae Sulis",text:t,choices:[...this.sim.phase==="dawn"?[{label:"Open the Bath House gates and welcome patrons!",hint:"Begin Open Hours",onSelect:()=>{this.hud.closeDialogue(),this.openBathhouseGates()}}]:[],{label:"Inspect the Imperial Upgrade Ledger",hint:`${Math.round(this.sim.denarii)} Denarii available`,onSelect:()=>{this.hud.closeDialogue(),this.paused=!0,document.exitPointerLock?.(),this.hud.openLedger(this.sim,"upgrades")}},{label:"Tell me about the Furnaces, North Great Drain & Sacred Spring",onSelect:()=>{this.hud.openDialogue({speaker:"Gaius the Architect",role:"Imperial Steward of Aquae Sulis",text:"Two exterior sunken staff furnaces feed our raised +0.65m hypocausts: the SW Stoking Yard (S2, -1.30m) behind West Caldarium O/P and the NE Furnace (S1, -1.52m) firing south into Women's Room F. Along the NORTH flank runs the walkable Great Drain culvert (Z = -17.0m, -2.00m) carrying overflow east from the Sacred Spring sluice. Public bathers may gaze into the Sacred Spring only through the 3 South Viewing Windows (W3), while Temple worshippers walk out East Gate (T1) and around the Roman streets to enter the South bath doors (E0 / E2).",choices:[{label:"Understood, Gaius.",onSelect:()=>this.hud.closeDialogue()}]})}},{label:"Back to my duties.",onSelect:()=>this.hud.closeDialogue()}]})}openServusDialogue(e){const t=(i,n)=>{typeof e.servusIndex=="number"&&(this.sim.servusOrders[e.servusIndex]=i),this.npcs.sendServusToOrder(e,i),this.hud.closeDialogue(),this.hud.toast(`${e.name}: "${n}"`,"normal")};this.hud.openDialogue({speaker:e.name,role:"Bathhouse Servus Attendant",text:`At your command, Dominus. I am currently assigned to the ${(e.servusOrder??"atrium").toUpperCase()}. Where should I work?`,choices:[{label:"Tend the Great Bath Hall (Emerald Pool & Linens)",onSelect:()=>t("atrium","On my way to the Great Bath, Dominus.")},{label:"Tend the East Baths (Lucas Bath & Oil Alcoves)",onSelect:()=>t("tepidarium","I will tend the East Baths.")},{label:"Tend the Circular Bath (Cold Plunge)",onSelect:()=>t("frigidarium","Heading to the Circular Bath.")},{label:"Wait quietly by the South Schola (Stay out of my way)",onSelect:()=>t("wait","I will wait by the South colonnade until summoned.")}]})}openGuardDialogue(e){const t=this.sim.hospitalityLevel,i=Math.max(45,110-(t-1)*8),n=Math.min(.92,.42+(t-1)*.08);this.hud.openDialogue({speaker:e.name,role:"Cohortes Urbanae · City Watch",text:e.guardFoundMinor?"Hold right there, Bathkeeper! My inspection uncovered disturbing irregularities in your halls. Give me one good reason not to haul you to the magistrate!":"Step aside, Bathkeeper. The City Watch is sweeping this complex on citizens' reports. Keep your hands visible.",choices:[{label:'Bluff: "Just spilled red Campanian wine & steam pressure, Optio!"',hint:`${Math.round(n*100)}% Rhetoric chance`,onSelect:()=>{this.hud.closeDialogue(),Math.random()<n?(e.guardFoundMinor=!1,e.guardBribed=!0,this.sim.grantSkillXp("hospitality",28),this.sim.watchTimer=Math.min(this.sim.watchTimer,8),this.hud.toast(`${e.name} buys your silver-tongued excuse and prepares to depart!`,"skill")):this.hud.toast(`${e.name} scowls: "Do not mock the Watch!" Offer coin or hide everything!`,"danger")}},{label:`Slip him ${i} Denarii to look the other way`,hint:this.sim.denarii>=i?"Guaranteed dismissal":"Not enough Denarii",disabled:this.sim.denarii<i,onSelect:()=>{this.sim.denarii-=i,this.sim.tally.bribesPaid+=i,this.sim.grantSkillXp("hospitality",18),this.sound.playCoin(),e.guardBribed=!0,e.guardFoundMinor=!1,this.sim.watchTimer=2,this.hud.closeDialogue(),this.hud.toast(`${e.name} pockets ${i} Denarii and calls off the Watch sweep!`,"skill")}},{label:'"Inspect whatever you wish, Optio."',onSelect:()=>this.hud.closeDialogue()}]})}spawnNextGuest(){if(this.sim.day===2&&!this.sim.crassusSpawnedToday&&this.spawnedGuestsToday>=1){this.sim.crassusSpawnedToday=!0,this.spawnedGuestsToday++,this.npcs.spawnNpc("senator",-23.8,z,25.8,{name:"Senator Marcus Crassus",gender:"male",isContractTarget:!0}),this.hud.toast("Senator Marcus Crassus has arrived at the SW Bath Forecourt (E0)!","warn");return}const e=this.sim.activeContract;if(e&&!e.completed&&this.spawnedGuestsToday===2&&!this.npcs.npcs.some(a=>a.name===e.targetName)){this.spawnedGuestsToday++,this.npcs.spawnNpc(e.targetRole,-23.8,z,25.8,{name:e.targetName,gender:"male",isContractTarget:!0}),e.accepted&&this.hud.toast(`Contract Target ${e.targetName} has arrived at Aquae Sulis.`,"warn");return}const t=Math.random()<.35?"merchant":"plebeian",i=this.spawnedGuestsToday%2===0?"female":"male";this.spawnedGuestsToday++;const n=i==="female"?36.4+(Math.random()-.5)*1.4:-23.8+(Math.random()-.5)*1.6;this.npcs.spawnNpc(t,n,z,25.8,{gender:i,activityFocus:"bath"})}lastRenderMs=0;sceneDrawCalls=0;sceneTriangles=0;softTimer=null;manualRenderHold=!1;snapFogNextFrame=!1;fogColorSub=new ge(13154722);fogColorSteam=new ge(15061948);fogColorSpring=new ge(13819346);fogColorDay=new ge(14475994);fogColorAerial=new ge(14410982);titleFocus=new y(0,0,0);scheduleImmediateFrame(){this.manualRenderHold||this.softTimer!==null&&(window.clearTimeout(this.softTimer),this.softTimer=null,requestAnimationFrame(this.loop))}renderAndSchedule(e=90){const t=performance.now(),i=this.started&&!this.aerialMode&&(this.player.roomId==="praefurnium"||this.player.roomId==="tunnel");this.filmicPass&&(this.filmicPass.uniforms.uTime.value=this.elapsed,this.filmicPass.uniforms.uSubterranean.value=i?.22:0,this.filmicPass.uniforms.uVignette.value=i?.28:this.aerialMode?.18:.24),this.scene.environmentIntensity=i?.28:.34,this.sim.graphicsQuality==="high"&&this.composer?(this.bloomPass.strength=i?.34:.28,this.composer.render()):(this.renderer.render(this.scene,this.camera),this.sceneDrawCalls=this.renderer.info.render.calls,this.sceneTriangles=this.renderer.info.render.triangles),this.lastRenderMs=performance.now()-t;const n=document.getElementById("tour-stats");if(n&&!n.parentElement?.classList.contains("hidden")&&(n.textContent=`${Math.round(this.sceneTriangles/1e3)}k tris · ${this.sceneDrawCalls} calls · ${Math.round(this.lastRenderMs)}ms · ${this.npcs.npcs.length} NPCs`),!this.manualRenderHold)if(this.isSoftwareWebGL){const s=Math.max(e,Math.min(3e3,Math.round(this.lastRenderMs*1.8)+450));this.softTimer=window.setTimeout(()=>{this.softTimer=null,requestAnimationFrame(this.loop)},s)}else requestAnimationFrame(this.loop)}loop=()=>{const e=Math.min(.05,this.clock.getDelta());if(this.elapsed+=e,!this.started){this.camera.position.x=-10.8,this.camera.position.y=3.1+Math.cos(this.elapsed*.2)*.22,this.camera.position.z=Math.sin(this.elapsed*.14)*3,this.camera.lookAt(8,1.3,0),this.world.update(e,this.elapsed,.45,.28,"open",this.sim.graphicsQuality,this.titleFocus,"atrium"),this.renderAndSchedule(520);return}if(!this.paused&&!this.gameOver){this.sim.phase==="open"&&this.spawnedGuestsToday<this.maxGuestsToday&&(this.guestSpawnTimer-=e,this.guestSpawnTimer<=0&&(this.spawnNextGuest(),this.guestSpawnTimer=14+Math.random()*10)),this.sim.update(e,this.world,this.npcs.npcs).duskFinished&&this.showDuskSummary(),this.aerialMode?this.updateAerialCamera(e):(this.player.update(e,this.world,this.paused,this.sim.subterfugeLevel),!this.holdInteractDown&&this.player.activeAction&&(this.player.activeAction=null));const i=this.aerialMode?this.camera.position:this.player.position,n=this.aerialMode?"north_plaza":this.player.roomId;this.world.update(e,this.elapsed,this.sim.furnaceHeat,this.sim.getDayProgress(),this.sim.phase,this.sim.graphicsQuality,i,n);const s=this.scene.fog,a=this.aerialMode||this.camera.position.y>6,o=this.snapFogNextFrame?1:Math.min(1,e*3.5);if(this.snapFogNextFrame=!1,!a&&(this.player.roomId==="praefurnium"||this.player.roomId==="tunnel"))s.color.lerp(this.fogColorSub,o),s.density+=(.0085-s.density)*o,this.world.hemiLight.intensity*=.78;else if(!a&&this.player.roomId==="caldarium"){const u=this.world.climates.caldarium.steamDensity;s.color.lerp(this.fogColorSteam,o),s.density+=(.015+u*.034-s.density)*o}else if(!a&&this.player.roomId==="east_womens"){const u=this.world.climates.east_womens?.steamDensity??.25;s.color.lerp(this.fogColorSteam,o),s.density+=(.012+u*.024-s.density)*o}else!a&&this.player.roomId==="sacred_spring"?(s.color.lerp(this.fogColorSpring,o),s.density+=(.012-s.density)*o):a?(s.color.lerp(this.fogColorAerial,o),s.density+=(.00175-s.density)*o):this.player.roomId==="temple_precinct"||this.player.roomId==="north_plaza"||this.player.roomId==="south_gym"?(s.color.lerp(this.fogColorAerial,o),s.density+=(.0018-s.density)*o):(s.color.lerp(this.fogColorDay,o),s.density+=(.004-s.density)*o);const l=this.npcs.update(e,this.player,this.sim.subterfugeLevel,this.sim.watchActive,this.sim.upgrades);this.currentLook=this.aerialMode?null:this.computeLookTarget();const c=this.npcs.npcs.filter(u=>(u.role==="plebeian"||u.role==="merchant"||u.role==="senator")&&u.state!=="dead"&&u.state!=="incinerated"&&u.state!=="gone"),h=c.length>0?c.reduce((u,f)=>u+f.satisfaction,0)/c.length:82,d=Math.max(l.maxAwareness/100,this.sim.watchActive?.72:0,this.player.carryItem?.type==="body"?.58:0);this.sound.updateAmbience(e,n,this.sim.furnaceHeat,this.world.climates.caldarium.steamDensity,c.length,d),this.hud.update({sim:this.sim,world:this.world,roomId:n,avgSatisfaction:h,beltItem:this.player.beltItem,carryItem:this.player.carryItem,crouching:this.player.crouching,awareness:l.maxAwareness,beingWatchedBy:l.beingWatchedBy,inSteamCover:!this.aerialMode&&(this.player.roomId==="caldarium"&&this.world.climates.caldarium.steamDensity>.45||this.player.roomId==="east_womens"&&(this.world.climates.east_womens?.steamDensity??0)>.45),lookPrompt:this.currentLook?{title:this.currentLook.title,lines:this.currentLook.lines}:null,activeAction:this.player.activeAction})}this.renderAndSchedule(this.paused?200:90)}}const F_=new U_;F_.boot().catch(r=>{console.error("Failed to boot Thermae Imperium:",r);const e=document.getElementById("loading-status");e&&(e.textContent=`Initialization error: ${String(r)}`)});
