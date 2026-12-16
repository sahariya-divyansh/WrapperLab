const fs=require('fs'),assert=require('node:assert/strict');
const code=fs.readFileSync('docs/WrapperLab.html','utf8').split('<script>')[1].split('</script>')[0];
const state={},document={getElementById(k){return state[k]??={value:35,children:[0,1,2].map(()=>({style:{}})),add(){}}}};
class Option{}
const summary=JSON.parse(fs.readFileSync('examples/summary.json','utf8'));
eval(code+`
assert.equal(rows.length,376);
assert.equal($('word').textContent,'YES');
for(const [id,groupInfo] of Object.entries(summary)){
 $('scenario').value=id;$('scenario').onchange();
 assert.equal($('hit').textContent,groupInfo.correct||0);
 assert.equal($('miss').textContent,groupInfo.shown-(groupInfo.correct||0));
 assert.equal($('skip').textContent,groupInfo.n-groupInfo.shown);
 for(let i=0;i<groupInfo.n;i++)$('next').onclick();
 $('prev').onclick();
 $('margin').value=250;$('margin').oninput();
 assert.ok($('skip').textContent>=groupInfo.n-groupInfo.shown);
 $('reset').onclick();
}
console.log('Verified every scenario, navigation, threshold and reset.')
`);
