// Optional real-browser regression. The HTML and Node unit tests need no Playwright.
'use strict';
const {test} = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const {pathToFileURL} = require('node:url');
const {chromium} = require('playwright');

const local = name => path.join(__dirname, name);
const read = name => fs.readFileSync(local(name));
const header = read('template.csv').toString();
const csv = rows => header + rows.join('\n');
const input = (name, content) => ({name, mimeType: 'text/csv', buffer: Buffer.from(content)});

async function run(check) {
  const browser = await chromium.launch({channel: 'chrome', headless: true, args: ['--disable-gpu']});
  try {
    const page = await browser.newPage({offline: true, locale: 'en-US',
      viewport: {width: 1280, height: 900}});
    const issues = [];
    page.on('pageerror', e => issues.push(e.message));
    page.on('request', request => {
      if (!/^(file|blob|data):/.test(request.url())) issues.push('Unexpected network request');
    });
    page.setDefaultTimeout(5000);
    await page.goto(pathToFileURL(local('GASP-Stop-Review.html')).href);
    await check(page);
    assert.deepEqual(issues, []);
  } finally {
    await browser.close();
  }
}

async function open(page, file) {
  const [picker] = await Promise.all([page.waitForEvent('filechooser'), page.click('#load')]);
  await picker.setFiles(file);
  await page.waitForFunction(() => !document.getElementById('load').disabled);
}

test('offline demo, two clocks, pagination, language, filters and keyboard selection', () => run(async p => {
  assert.equal(await p.innerText('#scope'), '16 of 24 trials in view');
  assert.match(await p.innerText('#sourceText'), /Synthetic/);
  await p.selectOption('#batch','A');
  assert.equal(await p.innerText('.caption.clip strong'), '3');
  await p.click('.point[title*="T04"]');
  assert.equal(await p.innerText('.mark'),'A / T04');
  assert.equal(await p.innerText('.value'),'0.910 s');
  const scale = await p.innerText('.marks');
  await p.selectOption('#clock','release_elapsed_s');
  assert.equal(await p.innerText('.value'),'0.350 s');
  await p.click('#lang');
  assert.match(await p.innerText('h1'),/急停/);
  assert.match(await p.innerText('#axisTitle'),/松键后/);
  await p.selectOption('#clock','selected_time_s');
  await p.click('#next');
  assert.equal(await p.innerText('#pages'),'7–8 / 8');
  await p.click('#prev');
  await p.selectOption('#batch','B');
  assert.equal(await p.innerText('.marks'),scale);
  assert.equal(await p.innerText('.caption.clip strong'),'0');
  assert.equal(await p.innerText('.caption.unknown strong'),'1');
  await p.selectOption('#sequence','Demo_Stop_Left');
  await p.selectOption('#result','unknown');
  assert.match(await p.innerText('#missing'),/1 次/);
  assert.equal(await p.locator('#rows tr').count(),2);
  const missing = p.locator('#rows button').last();
  await missing.press('Enter');
  assert.equal(await p.innerText('.mark'),'B / T12');
  assert.equal(await p.innerText('.value'),'—');
  assert.ok(await missing.evaluate(el => document.activeElement === el));
  await p.selectOption('#result','clip');
  assert.equal(await p.locator('#rows tr').count(),0);
  assert.equal(await p.innerText('.caption.unknown strong'),'2');
  await p.click('.point.clear');
  assert.equal(await p.inputValue('#result'),'');
}));

test('downloads match shipped bytes, import is atomic, duplicates and invalid files report errors', () => run(async p => {
  for (const [id, name] of [['#save','example.csv'],['#template','template.csv'],['#blank','template.csv']]) {
    if (id==='#blank') await p.click('#reset');
    const [file] = await Promise.all([p.waitForEvent('download'), p.click(id)]);
    assert.equal(file.suggestedFilename(),name);
    assert.deepEqual(fs.readFileSync(await file.path()),read(name));
  }
  await open(p, local('example.csv'));
  assert.match(await p.innerText('#sourceText'),/Synthetic/);
  await open(p,input('local.csv', csv(['A,1,,,0,,unknown','A,2,,,,,unknown'])));
  assert.equal(await p.inputValue('#clock'),'release_elapsed_s');
  assert.equal(await p.innerText('.value'),'0.000 s');
  assert.equal(await p.locator('.point').count(),1);
  await p.selectOption('#clock','selected_time_s');
  assert.equal(await p.locator('.point').count(),0);
  await open(p,input('bad.csv',csv(['A,1,,,,,clip','A,1,,,,,clear'])));
  assert.match(await p.innerText('#error'),/Line 3: Duplicate/);
  await p.click('#lang');
  assert.match(await p.innerText('#error'),/第 3 行.*重复/);
  for (const bad of [header, csv(['A,1,,0,,,clip']),csv(['A,2,,,,,ok']),
    Buffer.from([255,254]),Buffer.alloc(2097153)]) {
    await open(p,input('bad.csv',bad));
    assert.ok(await p.isVisible('#error'));
    assert.match(await p.innerText('#sourceText'),/local.csv/);
    assert.equal(await p.locator('#rows tr').count(),2);
  }
  await p.click('#reset');
  assert.match(await p.innerText('#sourceText'),/合成示例/);
  assert.ok(await p.isHidden('#error'));
}));

test('dense grouping, extreme ticks, escaped text and responsive layout', () => run(async p => {
  const rows = Array.from({length:2500},(_,i)=>'A,'+i+',<b>Stop</b>,86400,0,-90,unknown');
  await open(p,input('dense.csv',csv(rows)));
  assert.equal(await p.inputValue('#sequence'),'<b>Stop</b>');
  assert.equal(await p.locator('b').count(),0);
  assert.equal(await p.innerText('.point.group'),'2500');
  for (const width of [320,390,431,768,820,1280]) {
    await p.setViewportSize({width,height:850});
    await p.waitForTimeout(160); // layout is redrawn after a 100 ms resize debounce
    assert.ok(await p.evaluate(() => {
      const boxes = Array.from(document.querySelectorAll('.marks span:not([hidden])'),
        el => el.getBoundingClientRect());
      const graph = document.querySelector('.graph').getBoundingClientRect();
      return document.documentElement.scrollWidth<=innerWidth && boxes.length>=2 &&
        boxes.every((b,i) => b.left>=graph.left && b.right<=graph.right &&
          (!i || boxes[i-1].right<=b.left));
    }), 'Layout at width '+width);
    await p.click('.point.group');
  }
  assert.equal(await p.innerText('.mark'),'A / 6');
  assert.equal(await p.innerText('#pages'),'7–12 / 2500');
  await p.reload();
  assert.match(await p.innerText('#sourceText'),/Synthetic/);
}));

async function selectTrial(page, trial) {
  const button = page.getByRole('button',{name:trial,exact:true});
  if (!await button.count()) await page.click('#next');
  await button.press('Enter');
  assert.equal(await button.getAttribute('aria-pressed'),'true');
  assert.ok(await button.evaluate(el => el===document.activeElement));
}

async function exactPosition(page, seconds, expected) {
  assert.equal(await page.locator('.exact-label').innerText(),seconds);
  assert.equal(await page.locator('.exact-dot:visible').count(),1);
  const chart = await page.evaluate(() => {
    const bounds = sel => document.querySelector(sel).getBoundingClientRect();
    const lane = bounds('.lane'), dot = bounds('.exact-dot:not([hidden])');
    const line = bounds('.exact-line'), label = bounds('.exact-label');
    return {laneX:lane.left, laneWidth:lane.width, lineX:line.left+line.width/2,
      dotX:dot.left+dot.width/2, labelL:label.left,labelR:label.right};
  });
  const ideal = chart.laneX + chart.laneWidth*expected;
  assert.ok(Math.abs(chart.lineX-ideal)<0.7, JSON.stringify(chart));
  assert.ok(Math.abs(chart.dotX-ideal)<0.7, JSON.stringify(chart));
  assert.ok(chart.labelL>=chart.laneX-1 && chart.labelR<=chart.laneX+chart.laneWidth+1);
}

test('exact cursor at 620 px and 215 px, both clocks and grouping independent of selection', () => run(async p => {
  const width = await p.addStyleTag({content:'.lane,.marks,.cursorLane {width:620px}'});
  await p.selectOption('#batch','A');
  await p.selectOption('#clock','release_elapsed_s');
  await selectTrial(p,'T04');
  await exactPosition(p,'0.350 s',0.70);
  await selectTrial(p,'T08');
  await exactPosition(p,'0.350 s',0.70);
  assert.equal(await p.locator('.point.current').evaluate(el => Math.round(parseFloat(el.style.left))),70);
  await p.setViewportSize({width:347,height:800});
  await width.evaluate(el => {el.textContent='.lane,.marks,.cursorLane {width:215px}'});
  await p.waitForFunction(() => document.querySelector('.point.current')?.classList.contains('group'));
  assert.equal(await p.locator('.point.current.group').innerText(),'3');
  assert.equal(await p.locator('.point.current').evaluate(el => Math.round(parseFloat(el.style.left))),62);
  await exactPosition(p,'0.350 s',0.70);
  await p.selectOption('#clock','selected_time_s');
  await exactPosition(p,'1.550 s',0.775);
  await p.click('#lang');
  await exactPosition(p,'1.550 s',0.775);
  await p.selectOption('#batch','B');
  assert.match(await p.locator('.mark').innerText(),/^B \//);
  assert.equal(await p.locator('.exact-dot:visible').count(),1);
  await width.evaluate(el => el.remove());
  await p.setViewportSize({width:320,height:800});
  await p.click('#lang');
  await p.selectOption('#batch','A');
  await selectTrial(p,'T04');
  await exactPosition(p,'0.910 s',0.455);
  await p.selectOption('#clock','release_elapsed_s');
  await exactPosition(p,'0.350 s',0.70);
}));

test('guided lesson and comparison preserve imported state, keyboard focus and manual labels', () => run(async p => {
  assert.ok(await p.locator('#guided').isHidden());
  await p.selectOption('#batch','A');
  await selectTrial(p,'T04');
  await p.click('#pin');
  await selectTrial(p,'T08');
  await p.click('#pin');
  const comparison = p.locator('#compareBody');
  const measured = comparison.getByRole('row',{name:/^Playback/});
  assert.deepEqual(await measured.getByRole('cell').allInnerTexts(),['0.910 s','1.550 s','0.640 s']);
  assert.deepEqual(await comparison.getByRole('row',{name:/^After release/}).getByRole('cell').allInnerTexts(),['0.350 s','0.350 s','0.000 s']);
  assert.deepEqual(await comparison.getByRole('row',{name:/^Camera pitch/}).getByRole('cell').allInnerTexts(),['-80°','-80°','0°']);
  assert.deepEqual(await comparison.getByRole('row',{name:/^Result/}).getByRole('cell').allInnerTexts(),['Clipping','No clip seen','—']);
  assert.match(await comparison.innerText(),/cannot explain clipping/);
  await p.selectOption('#batch','B');
  assert.ok(await p.locator('#pin').isDisabled());
  assert.equal(await measured.getByRole('cell').last().innerText(),'0.640 s');
  await open(p,input('own.csv',csv(['X,1,Test,0,0,,unknown','X,2,Test,,0.13124,-45,unknown'])));
  assert.ok(await p.locator('#comparison').isHidden());
  await selectTrial(p,'1');
  await exactPosition(p,'0.000 s',0);
  await p.click('#pin');
  await selectTrial(p,'2');
  assert.ok(await p.locator('.exact-line').isHidden());
  await p.click('#pin');
  assert.deepEqual(await measured.getByRole('cell').allInnerTexts(),['0.000 s','—','—']);
  await p.selectOption('#clock','release_elapsed_s');
  await exactPosition(p,'0.13124 s',0.13124/0.16);
  await p.locator('#guideStart').press('Enter');
  assert.ok(await p.locator('#guideTitle').evaluate(el => el===document.activeElement));
  assert.match(await p.locator('#guided').innerText(),/Synthetic demo/);
  assert.match(await p.locator('#guideStep').innerText(),/^1 \/ 3/);
  await p.locator('#guideNext').press('Enter');
  assert.match(await p.locator('#guideStep').innerText(),/^2 \/ 3/);
  await p.locator('#guidePrev').press('Enter');
  assert.match(await p.locator('#guideStep').innerText(),/^1 \/ 3/);
  await p.click('#guideNext');
  await p.click('#guideNext');
  assert.match(await p.locator('#guideText').innerText(),/0\.640 s/);
  await p.click('#lang');
  assert.match(await p.locator('#guideStep').innerText(),/对照/);
  assert.match(await p.locator('#compareBody').innerText(),/无法判断/);
  await p.click('#guideRestart');
  assert.match(await p.locator('#guideStep').innerText(),/^1 \/ 3/);
  await p.locator('#guideTitle').press('Escape');
  assert.ok(await p.locator('#guided').isHidden());
  assert.ok(await p.locator('#guideStart').evaluate(el => el===document.activeElement));
  await p.click('#guideStart'); await p.click('#guideSkip');
  await p.click('#guideStart'); await p.click('#guideExit');
  await p.click('#guideStart');
  for (let i=0;i<3;i++) await p.click('#guideNext');
  assert.ok(await p.locator('#guided').isHidden());
  assert.match(await p.locator('#guideStart').innerText(),/重新体验/);
  assert.match(await p.locator('#sourceText').innerText(),/own\.csv/);
  assert.equal(await p.inputValue('#clock'),'release_elapsed_s');
  assert.equal(await p.locator('.mark').innerText(),'X / 2');
  assert.equal(await p.locator('#compareBody').getByRole('row',{name:/^试次编号/}).getByRole('cell').nth(1).innerText(),'2');
  await p.click('#clearCompare');
  assert.ok(await p.locator('#comparison').isHidden());
}));

test('cursor stays exact for a 2500-trial cluster and for a timed unknown', () => run(async p => {
  const rows = Array.from({length:2500},(_,i)=>'A,'+i+',Stop,'+(i===2499?'0.350':'0.340')+',,,unknown');
  await open(p,input('dense-cursor.csv',csv(rows)));
  const point = p.locator('.point.group');
  assert.equal(await point.innerText(),'2500');
  await point.focus();
  await point.press('Enter');
  assert.equal(await p.locator('.mark').innerText(),'A / 1');
  await exactPosition(p,'0.340 s',0.85);
  await p.evaluate(() => {
    document.querySelector('.point.group').trials.at(-1) && selectRecord(document.querySelector('.point.group').trials.at(-1),true);
  });
  assert.match(await p.locator('.indicator').innerText(),/Unknown/);
  await exactPosition(p,'0.350 s',0.875);
  await p.selectOption('#clock','release_elapsed_s');
  assert.ok(await p.locator('.exact-line').isHidden());
  assert.equal(await p.locator('.mark').innerText(),'A / 2499');
}));
