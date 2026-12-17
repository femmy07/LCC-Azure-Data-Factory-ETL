// Run the actual inline dashboard code against a tiny offline DOM stand-in.
const fs=require('node:fs'), vm=require('node:vm'),assert=require('node:assert/strict');
const html=fs.readFileSync('sample/Dashboard.html','utf8');
const elements={};
const ctx={document:{getElementById:id=>elements[id]??={value:'',add(){}},querySelectorAll:()=>[]},Option:function(){}};
vm.runInNewContext(html.split('<script>')[1].split('</script>')[0],ctx);
assert.match(elements.quality.innerHTML,/100,760/);
assert.match(elements.metrics.innerHTML,/49,920/);
elements.period.value='2025';
vm.runInNewContext('view(1);draw()',ctx);
assert.equal(elements.quality.hidden,true);
assert.match(elements.metrics.innerHTML,/>2025</);
assert.doesNotMatch(elements.metrics.innerHTML,/>2024</);
console.log('PASS dashboard totals and year selection');
