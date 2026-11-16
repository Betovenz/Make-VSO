import { spawn } from 'child_process';

const chromeExe = 'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe';
const userDataDir = 'C:\\Users\\Betovenz\\AppData\\Local\\Temp\\chrome-cdp-ins2-' + Date.now();
const proc = spawn(chromeExe, ['--headless=new', '--remote-debugging-port=9314', '--user-data-dir=' + userDataDir, 'http://127.0.0.1:8765']);

async function run() {
  await new Promise(r => setTimeout(r, 2200));
  const res = await fetch('http://127.0.0.1:9314/json');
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
    ws.send(JSON.stringify({ id, method, params }));
  });

  ws.onmessage = (m) => {
    const d = JSON.parse(m.data);
    if (d.method === 'Runtime.exceptionThrown') {
      console.error('PAGE EXCEPTION:', d.params.exceptionDetails);
    }
  };

  await new Promise(r => ws.onopen = r);
  await send('Runtime.enable');
  await send('Page.enable');

  await send('Runtime.evaluate', { expression: 'window.go("batch");' });
  await new Promise(r => setTimeout(r, 1200));

  const check = await send('Runtime.evaluate', {
    expression: `(() => {
      return {
        hasGo: typeof window.go,
        hasState: typeof window.state,
        batchEl: !!document.getElementById('view-batch'),
        listHtml: document.getElementById('batch-clip-library-list')?.innerHTML?.slice(0, 300)
      };
    })()`,
    returnByValue: true
  });
  console.log('Result:', check.result.result.value);

  ws.close();
  proc.kill();
}

run();
