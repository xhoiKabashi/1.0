// node helper.js          read the LIVE named in settings.json
// node helper.js --fake   sixty fake viewers, without TikTok
import fs from 'node:fs';
import readline from 'node:readline/promises';
import { Bridge, PORT } from './bridge.js';
import { Reader } from './reader.js';
import { FakeLive, run } from './fake.js';
import { openLog } from './log.js';
import { fileURLToPath } from 'node:url';

const file = new URL('./settings.json', import.meta.url);
const defaults = {
  tiktok: '',          // your TikTok name
  pointsPerCoin: 50,   // what a gift is worth in the game for each coin it costs
  mostPoints: 50000,   // the most that one gift or combo can bring
  gifts: {},           // a fixed value for single gifts, for example { "Rose": 100 }
  badWords: [],        // more words that must not be in a name
  signKey: ''          // only if the free limit of eulerstream.com is not enough
};
const log = openLog(fileURLToPath(new URL('./log', import.meta.url)));
const fake = process.argv.includes('--fake');

function read() {
  if (!fs.existsSync(file)) return { ...defaults };
  try {
    const own = { ...defaults, ...JSON.parse(fs.readFileSync(file, 'utf8').replace(/^\ufeff/, '')) };
    for (const name of ['pointsPerCoin', 'mostPoints'])
      if (!(own[name] > 0)) throw new Error(`${name} must be a number above 0`);
    for (const [name, points] of Object.entries(own.gifts))
      if (!(points >= 0)) throw new Error(`the gift "${name}" needs a number`);
    if (!Array.isArray(own.badWords)) throw new Error('badWords must be a list, for example ["word"]');
    return own;
  } catch (error) {
    console.error(`settings.json has a mistake: ${error.message}`);
    process.exit(1);
  }
}

const settings = read();
if (!fake && !settings.tiktok) {
  const ask = readline.createInterface({ input: process.stdin, output: process.stdout });
  settings.tiktok = (await ask.question('Your TikTok name (without @): ')).trim().replace(/^@/, '');
  ask.close();
  if (!settings.tiktok) process.exit(1);
  fs.writeFileSync(file, JSON.stringify(settings, null, 2) + '\n');
}

const bridge = new Bridge(log);
try { await bridge.listen(); }
catch (error) {
  console.error(error.code === 'EADDRINUSE' ? `The helper is already running, or another program uses port ${PORT}.` : error.message);
  process.exit(1);
}
const reader = new Reader(settings, bridge, log);
setInterval(() => reader.tick(), 1000);
// Something unexpected inside the TikTok package must not end the stream.
process.on('unhandledRejection', error => log(`Problem: ${error?.message ?? error}`));
let closing = false;
for (const end of ['SIGINT', 'SIGHUP']) process.on(end, () => {
  if (closing) return;
  closing = true;
  reader.finish();
  // The game confirms a gift once it has saved it. In its menu that waits for the next match.
  const until = Date.now() + 1500;
  setInterval(() => {
    if (bridge.open.size && bridge.game && Date.now() < until) return;
    if (bridge.open.size) log(`The game has not confirmed ${bridge.open.size} gifts: ${[...bridge.open.keys()].join(', ')}.`);
    process.exit();
  }, 50);
});
log('Ready. Start the game; it connects by itself. Close with Ctrl+C.');
if (fake) {
  const live = new FakeLive();
  reader.listen(live);
  run(live, bridge, log);
} else {
  const { follow } = await import('./tiktok.js');
  await follow(settings, reader, bridge, log);
}
