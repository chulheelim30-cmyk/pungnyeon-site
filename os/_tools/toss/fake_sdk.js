const L=(window.__calls=window.__calls||[]);const c=(n,r)=>async(a)=>{L.push([n,a]);if(window.__fail===n)throw new Error('x');return r};
export const SafeArea={get:()=>({top:44,bottom:20,left:0,right:0})};export const generateHapticFeedback=c('haptic');
export const Share={createLink:c('createLink','https://toss.im/_m/TEST'),sendMessage:c('sendMessage')};
export const Game={setLeaderboardScore:c('score')};export const Analytics={log:c('log')};
export const Review={request:Object.assign(c('review'),{isSupported:()=>true})};
