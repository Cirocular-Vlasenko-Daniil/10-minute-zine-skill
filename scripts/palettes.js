// Appended only to the local editor's palette module. Keep the editor data private.
let agentsRandom = () => Math.random();
export function listPalettes(seed=1) {
  if (!Number.isInteger(seed) || seed<0 || seed>4294967295) throw Error('Invalid palette seed');
  let state=seed;
  const previous=agentsRandom;
  agentsRandom=()=>{
    state=(Math.imul(state,1664525)+1013904223)>>>0;
    return state/4294967296;
  };
  try {
    const names=[...SCHEMES.map(([name])=>name),riso().name];
    const found=new Map();
    for(let i=0;i<1000 && found.size<names.length;i++){
      const p=randomPalette();
      if(found.has(p.name))continue;
      const ratios=Object.fromEntries(Object.keys(MIN).map(role=>
        [role,Math.floor(100*contrast(fromHex(p[role]),fromHex(p.paper)))/100]));
      if(ratios.ink<4.5 || ratios.meta<4.5 || ratios.accent<3)continue;
      found.set(p.name,{id:names.indexOf(p.name)+1,seed,...p,ratios});
    }
    if(!names.every(n=>found.has(n)))throw Error('Incomplete palette list, change seed');
    return names.map(n=>found.get(n));
  } finally { agentsRandom=previous; }
}
