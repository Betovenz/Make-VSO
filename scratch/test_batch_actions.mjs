import { spawn } from 'child_process';

const chromeExe = 'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe';
const userDataDir = 'C:\\Users\\Betovenz\\AppData\\Local\\Temp\\chrome-cdp-btest-' + Date.now();
const proc = spawn(chromeExe, ['--headless=new', '--remote-debugging-port=9304', '--user-data-dir=' + userDataDir, 'http://127.0.0.1:8765']);

async function run() {
  await new Promise(r => setTimeout(r, 2200));
  const res = await fetch('http://127.0.0.1:9304/json');
  const targets = await res.json();
  const ws = new WebSocket(targets[0].webSocketDebuggerUrl);
  let id = 1;
  const send = (method, params = {}) => new Promise(r => {
    const cur = id++;
    const handler = (m) => {
      const d = JSON.parse(m.data);
      if (d.id === cur) { ws.removeEventListener('message', handler); r(d); }
    };
    ws.addEventListener('message', handler);
    ws.send(JSON.stringify({ id: cur, method, params }));
  });
  await new Promise(r => ws.onopen = r);

  await send('Runtime.evaluate', { expression: 'window.go("batch");' });
  await new Promise(r => setTimeout(r, 1000));

  // Test 1: Click select all button
  await send('Runtime.evaluate', { expression: 'document.getElementById("btn-batch-select-all")?.click();' });
  await new Promise(r => setTimeout(r, 300));

  const check1 = await send('Runtime.evaluate', {
    expression: '(() => ({ checked: document.querySelectorAll(".batch-clip-checkbox:checked").length, label: document.getElementById("batch-selected-count-label")?.textContent }))()',
    returnByValue: true
  });
  console.log('Select All Result:', check1.result.result.value);

  // Test 2: Click clear selection button
  await send('Runtime.evaluate', { expression: 'document.getElementById("btn-batch-clear-select")?.click();' });
  await new Promise(r => setTimeout(r, 300));
  const check2 = await send('Runtime.evaluate', {
    expression: '(() => ({ checked: document.querySelectorAll(".batch-clip-checkbox:checked").length, label: document.getElementById("batch-selected-count-label")?.textContent }))()',
    returnByValue: true
  });
  console.log('Clear Result:', check2.result.result.value);

  // Test 3: Select all again
  await send('Runtime.evaluate', { expression: 'document.getElementById("btn-batch-select-all")?.click();' });
  await new Promise(r => setTimeout(r, 300));
  const check3 = await send('Runtime.evaluate', {
    expression: '(() => ({ checked: document.querySelectorAll(".batch-clip-checkbox:checked").length, label: document.getElementById("batch-selected-count-label")?.textContent }))()',
    returnByValue: true
  });
  console.log('Re-select Result:', check3.result.result.value);

  ws.close();
  proc.kill();
}

run();
