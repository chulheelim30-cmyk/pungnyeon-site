const L=(window.__calls=window.__calls||[]);const c=(n,r)=>async(a)=>{L.push([n,a]);if(window.__fail===n)throw new Error('x');return r};
export const SafeArea={get:()=>({top:44,bottom:20,left:0,right:0})};export const generateHapticFeedback=c('haptic');
export const Share={createLink:c('createLink','https://toss.im/_m/TEST'),sendMessage:c('sendMessage')};
export const Game={setLeaderboardScore:c('score')};export const Analytics={log:c('log')};
export const Review={request:Object.assign(c('review'),{isSupported:()=>true})};
const M=new URLSearchParams(location.search).get('m')||'ok',lo={};const Y=(f,ok)=>Object.assign(f,{isSupported:()=>ok});
export const Ads={loadFullScreenAd:Y(({options,onEvent,onError})=>{const g=options.adGroupId;L.push(['load',g]);setTimeout(()=>{if(M==='nofill'||(M==='noint'&&/inter/.test(g)))onError(new Error('no fill'));else{lo[g]=1;onEvent({type:'loaded'})}},100);return()=>{}},M!=='old'),
showFullScreenAd:Y(({options,onEvent,onError})=>{const g=options.adGroupId;L.push(['show',g]);if(!lo[g]||M==='throw'){setTimeout(()=>onError(new Error('x')),50);return()=>{}}lo[g]=0;if(M==='hang')return()=>{};onEvent({type:'requested'});onEvent({type:'show'});onEvent({type:'impression'});
setTimeout(()=>{if(/reward/.test(g)&&M==='ok')onEvent({type:'userEarnedReward',data:{unitType:'c',unitAmount:1}});onEvent({type:'dismissed'});if(/reward/.test(g)&&M==='late')setTimeout(()=>onEvent({type:'userEarnedReward',data:{}}),300)},900);return()=>{}},M!=='old')};
