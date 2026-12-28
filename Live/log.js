// Everything the black window says is also in a file for each day, so that "where is my gift?" has an
// answer the day after. Files older than thirty days are deleted.
import fs from 'node:fs';
import path from 'node:path';

const KEEP_DAYS = 30;
const two = n => String(n).padStart(2, '0');

export function openLog(folder, print = console.log) {
  try {
    fs.mkdirSync(folder, { recursive: true });
    for (const name of fs.readdirSync(folder)) {
      if (!/^\d{4}-\d\d-\d\d\.txt$/.test(name)) continue;
      const file = path.join(folder, name);
      if (Date.now() - fs.statSync(file).mtimeMs > KEEP_DAYS * 86400000) fs.unlinkSync(file);
    }
  } catch { /* without a log the LIVE goes on */ }
  const write = (text, shown) => {
    const now = new Date(), day = `${now.getFullYear()}-${two(now.getMonth() + 1)}-${two(now.getDate())}`;
    const line = `${two(now.getHours())}:${two(now.getMinutes())}:${two(now.getSeconds())}  ${text}`;
    if (shown) print(line);
    try { fs.appendFileSync(path.join(folder, `${day}.txt`), line + '\n'); } catch { /* the same */ }
  };
  const log = text => write(text, true);
  log.quiet = text => write(text, false);
  return log;
}
