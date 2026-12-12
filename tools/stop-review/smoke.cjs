/* Exercise shipped handlers with a simulated DOM. No layout or real browser verification. */
const {test} = require('node:test');
const assert=require('node:assert/strict'),vm=require('node:vm'),fs=require('node:fs'),path=require('node:path');
const source=fs.readFileSync(path.join(__dirname,'GASP-Stop-Review.html'),'utf8');
const scripts=[...source.matchAll(/<script([^>]*)>([\s\S]*?)<\/script>/g)].map(x=>x[2]);
function setup(width) {
  class El {
    constructor(tag) {
      this.tag=tag;this.style={};this.children=[];this.value='';this.clientWidth=width;this.dataset={};this.className='';
      this.classList={toggle:(name,on)=>{
        this.className=this.className.split(' ').filter(x=>x && x!==name).concat(on?[name]:[]).join(' ');
      }};
    }
    append(...els){this.children.push(...els)}
    replaceChildren(...els){this.children=els;if(this.tag==='select')this.value=els[0]?.value??''}
    setAttribute(k,v){this[k]=v}
    scrollIntoView(){}
    click(){if(!this.disabled)this.onclick()}
    set textContent(v){this.txt=String(v)}
    get textContent(){return (this.txt??'')+this.children.map(n=>n.textContent).join(' ')}
  }
  class Option extends El {constructor(text,value){super('option');this.textContent=text;this.value=value}}
  const ids={};
  for(const m of source.matchAll(/<([a-z0-9]+)\b[^>]*?\sid="([a-zA-Z0-9]+)"[^>]*>/g)) ids[m[2]]=new El(m[1]);
  const translations=[...source.matchAll(/data-t="([^"]*)"/g)].map(m=>{let el=new El('span');el.dataset.t=m[1];return el});
  ids.sample.textContent=scripts[1];
  function points(){return ids.tracks.children.slice(0,3).flatMap(el=>el.children[1].children.filter(x=>x.trials))}
  const document={documentElement:new El('html'),createElement:tag=>new El(tag),getElementById:k=>ids[k],querySelectorAll:q=>q==='[data-t]'?translations:q==='thead th'?translations.slice(-6):points()};
  const ctx={document,Option,window:{addEventListener(){}},navigator:{language:'zh-CN'},TextDecoder};
  vm.runInNewContext(scripts[0]+'\n'+scripts[2],ctx);
  const upload=async(name,text)=>{
    const file={name,size:Buffer.byteLength(text),arrayBuffer:async()=>Buffer.from(text)};
    await ids.file.onchange({target:{files:[file]}});
  };
  const change=(k,v)=>{ids[k].value=v;ids[k].onchange()};
  return {ids,points,upload,change,translations};
}
test('bilingual text, selection and pagination',()=>{
  const {ids,points,translations}=setup(620);
  assert.equal(ids.scope.textContent,'当前 16 次 / 全部 24 次');
  assert.match(ids.detail.textContent,/T03/);
  assert.equal(points().reduce((n,p)=>n+p.trials.length,0),16);
  points().filter(x=>x.className.includes('clear')).at(-1).click();
  assert.match(ids.detail.textContent,/T08/);
  assert.equal(ids.pages.textContent,'13–16 / 16');
  ids.prev.click();assert.equal(ids.pages.textContent,'7–12 / 16');
  ids.next.click();assert.equal(ids.pages.textContent,'13–16 / 16');
  ids.lang.click();
  assert.ok(translations.every(x=>x.textContent.length>0));
  assert.match(ids.detail.textContent,/After release/);
  assert.equal(ids.scope.textContent,'16 of 24 trials in view');
});
test('batch and sequence filters, missing data, outcome filter and manual row selection',()=>{
  const {ids,change}=setup(430);
  change('batch','B');
  assert.equal(ids.tracks.children[0].children[0].children[1].textContent,'0');
  change('sequence','Demo_Stop_Left');change('result','unknown');
  assert.match(ids.missing.textContent,/1 次/);
  assert.equal(ids.rows.children.length,2);
  ids.rows.children[1].children[1].children[0].click();
  assert.match(ids.detail.textContent,/—/);
  change('result','clip');assert.equal(ids.rows.children.length,0);
});
test('local file, grouped dot, duplicate rejection preserving the previous data and demo reset',async()=>{
  const {ids,points,upload}=setup(170);
  const h=ids.sample.textContent.split('\n')[0]+'\n';
  await upload('new.csv',h+'X,1,"<p>test</p>",1,0,-80,clip\nX,2,"<p>test</p>",1,0,-80,clip');
  assert.equal(ids.sequence.value,'<p>test</p>');
  assert.equal(points().length,1);
  assert.equal(points()[0].textContent,'2');
  points()[0].click();assert.match(ids.detail.textContent,/X \/ 2/);
  await upload('bad.csv',h+'X,1,A,0.7,0,-80,clip\nX,1,A,0.4,0,-80,clear');
  assert.match(ids.error.textContent,/第 3 行.*重复/);
  ids.lang.click();assert.match(ids.error.textContent,/Line 3: Duplicate/);
  ids.lang.click();
  assert.match(ids.sourceText.textContent,/new.csv/);
  ids.reset.click();
  assert.equal(ids.scope.textContent,'当前 16 次 / 全部 24 次');
  ids.reset.click();assert.equal(ids.help.open,true);
});
test('2500 trials, narrow chart grouping, missing sequence and invalid encoding',async()=>{
  const {ids,points,upload}=setup(168);
  const h=ids.sample.textContent.split('\n')[0]+'\n';
  await upload('max.csv',h+Array.from({length:2500},(_,i)=>'M,'+i+',Clip,1,1,-80,clip').join('\n'));
  assert.equal(points()[0].textContent,'2500');
  await upload('untimed.csv',h+'A,1,,,,,unknown');
  assert.equal(points().length,0);
  assert.match(ids.missing.textContent,/1 次/);
  await upload('invalid.csv',Buffer.from([0xff,0xfe]));
  assert.equal(ids.error.hidden,false);
  assert.match(ids.sourceText.textContent,/untimed/);
});

test('partial telemetry uses release time and keeps unknown and zero separate',async()=>{
  const {ids,points,change,upload}=setup(360);
  const header=ids.sample.textContent.split('\n')[0];
  await upload('partial.csv',header+'\nA,1,,,0,-45,unknown\nA,2,,,,,unknown');
  assert.equal(ids.clock.value,'release_elapsed_s');
  assert.equal(points().length,1);
  assert.equal(points()[0].trials[0].result,'unknown');
  assert.equal(ids.detail.children[3].textContent,'0.000 s');
  change('clock','selected_time_s');
  assert.equal(points().length,0);
  assert.equal(ids.detail.children[3].textContent,'—');
  assert.equal(ids.rows.children.length,2);
  assert.match(ids.missing.textContent,/2 次/);
});

test('batch scale is stable and clock changes keep the selected trial and page',()=>{
  const {ids,change}=setup(520);
  const labels=()=>ids.tracks.children[3].children[1].textContent;
  const initial=labels();
  change('batch','A');
  assert.equal(labels(),initial);
  ids.next.click();
  ids.rows.children[0].children[1].children[0].click();
  change('clock','release_elapsed_s');
  assert.match(ids.detail.textContent,/T07/);
  assert.equal(ids.pages.textContent,'7–8 / 8');
  assert.equal(ids.detail.children[3].textContent,'0.320 s');
  ids.lang.click();
  assert.equal(ids.clock.value,'release_elapsed_s');
  assert.match(ids.axisTitle.textContent,/after release/);
});

test('import limits and malformed encoding preserve current selection',async()=>{
  const {ids,upload}=setup(620);
  const h=ids.sample.textContent.split('\n')[0];
  await upload('a.csv',h+'\nA,abc,S,0,0,,unknown');
  for (const text of [Buffer.from([0xfe,0xff]),' '.repeat(2097153),h,h+'\nA,abc,,0,0,,unknown']) {
    await upload('bad.csv',text);
    assert.equal(ids.error.hidden,false);
    assert.match(ids.sourceText.textContent,/a\.csv/);
    assert.match(ids.detail.textContent,/abc/);
    assert.equal(ids.load.disabled,false);
  }
});
