export * from './fake_sdk.js';
const L=(window.__calls=window.__calls||[]);const c=n=>Object.assign(async a=>{L.push([n,a])},{isSupported:()=>true});
export const SafeArea={get:()=>window.__fakeSafe||({top:0,bottom:21,left:0,right:0}),subscribe:()=>()=>{}};
export const Screen={setOrientation:c('orient'),close:c('close')};
export const Game={setLeaderboardScore:c('score'),openLeaderboard:c('openLeaderboard')};
export const graniteEvent={addEventListener:(n,o)=>{window.__back=o.onEvent;return()=>{}}};
const S=()=>JSON.parse(sessionStorage.getItem('__toss')||'{}');export const Storage={getItem:async k=>{const v=S()[k];return v==null?null:v},setItem:async(k,v)=>{const o=S();o[k]=v;sessionStorage.setItem('__toss',JSON.stringify(o));L.push(['save',v.length])}};
