// The connection to TikTok. TikTok has no official way to read a LIVE, so this uses an unofficial
// package that can break when TikTok changes something. Only this file knows about it.
import { TikTokLiveConnection, UserOfflineError, SignatureRateLimitError } from 'tiktok-live-connector';

const pause = ms => new Promise(done => setTimeout(done, ms));

export function waitFor(error, failures) {
  if (error instanceof UserOfflineError) return 30000;
  const wait = Math.min(60000, 5000 * 2 ** Math.min(failures, 4));
  // The service that signs the connection has a free limit and says when to come back.
  if (error instanceof SignatureRateLimitError) return Math.min(15 * 60000, Math.max(wait, error.retryAfter || 0));
  return wait;
}

export async function follow(settings, reader, bridge, log) {
  let failures = 0, before = false, told = '';
  for (;;) {
    const live = new TikTokLiveConnection(settings.tiktok, {
      // What was said before the first connection is old. After a drop it is what we missed.
      processInitialData: before,
      ...(settings.signKey ? { apiKey: settings.signKey } : {})
    });
    live.on('error', () => {}); // a single unreadable message is no reason to stop
    reader.listen(live);
    const over = new Promise(done => live.once('disconnected', done));
    let error;
    try {
      await live.connect();
      failures = 0; before = true; told = '';
      bridge.setState('live');
      log(`Reading the LIVE of ${settings.tiktok}.`);
      await over;
      log('The LIVE ended or the connection dropped. Trying again.');
    } catch (problem) {
      error = problem;
      live.removeAllListeners();
      live.on('error', () => {});
      const text = problem instanceof UserOfflineError ? `${settings.tiktok} is not LIVE yet. Waiting.` : `No connection: ${String(problem.message).split('\n')[0]}`;
      if (text !== told) log(told = text);
    }
    bridge.setState(before ? 'lost' : 'waiting');
    await pause(waitFor(error, failures++));
  }
}
