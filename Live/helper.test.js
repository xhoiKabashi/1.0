import test from 'node:test';
import assert from 'node:assert/strict';
import net from 'node:net';
import { Reader } from './reader.js';
import { Bridge } from './bridge.js';
import { nameFilter } from './names.js';
import { openLog } from './log.js';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { FakeLive, people, goods } from './fake.js';
import { waitFor } from './tiktok.js';
import { TikTokLiveConnection, UserOfflineError } from 'tiktok-live-connector';
import * as proto from 'tiktok-live-proto/v3';

const [rose, , doughnut, hearts] = goods, [ann, ben] = people;
function setup(more = {}) {
  const got = { chat: [], like: [], follow: [], gift: [] }, clock = { now: 1e6 };
  const bridge = Object.fromEntries(Object.keys(got).map(k => [k, (who, n) => got[k].push([who.id, n])]));
  const reader = new Reader({ tiktok: '@Streamer', pointsPerCoin: 50, mostPoints: 50000, gifts: {}, ...more }, bridge, () => {}, () => clock.now);
  const live = new FakeLive();
  reader.listen(live);
  return { got, clock, reader, live };
}

test('a combo counts once, at its end', () => {
  const { got, live, reader, clock } = setup();
  live.gift(ann, rose, 7);
  assert.deepEqual(got.gift, [[ann.id, 350]]);
  live.repeat(); clock.now += 60000; reader.tick(); live.repeat();
  assert.equal(got.gift.length, 1);
});
test('a gift without combo counts at once, and both kinds of repeat are dropped', () => {
  const { got, live } = setup();
  live.gift(ann, hearts, 1); live.chat(ann); live.like(ann, 9); live.follow(ann); live.repeat(); live.follow(ann);
  assert.deepEqual(got, { gift: [[ann.id, 5000]], chat: [[ann.id, undefined]], like: [[ann.id, 9]], follow: [[ann.id, undefined]] });
});
test('a combo whose end is lost still counts, and a late end adds only the rest', () => {
  const { got, live, reader, clock } = setup();
  live.gift(ann, rose, 4, true);
  reader.tick(); assert.equal(got.gift.length, 0);
  clock.now += 16000; reader.tick();
  assert.deepEqual(got.gift, [[ann.id, 200]]);
  live.say('gift', { user: ann, gift: rose, giftId: rose.id, groupId: '1', repeatCount: 6, repeatEnd: 1 });
  assert.deepEqual(got.gift[1], [ann.id, 100]);
});
test('combos of two people, and of one person without a group number, stay apart', () => {
  const { got, live } = setup();
  const say = (user, repeatCount, repeatEnd, groupId) => live.say('gift', { user, gift: rose, giftId: rose.id, groupId, repeatCount, repeatEnd });
  say(ann, 1, 0, '5'); say(ben, 1, 0, '5'); say(ann, 2, 1, '5'); say(ben, 1, 1, '5');
  say(ann, 3, 1, ''); say(ann, 2, 1, '');
  assert.deepEqual(got.gift.map(g => g[1]), [100, 50, 150, 100]);
});
test('fixed values and the limit', () => {
  const { got, live } = setup({ gifts: { Rose: 80, 5879: 10 }, mostPoints: 1000 });
  live.gift(ann, rose, 2); live.gift(ann, doughnut, 3); live.gift(ann, hearts, 1);
  assert.deepEqual(got.gift.map(g => g[1]), [160, 30, 1000]);
});
test('the streamer is left out, names are cleaned, old messages do not count', () => {
  const { got, live } = setup();
  live.chat({ id: '1', displayId: 'streamer', nickname: 'Me' });
  live.chat({ id: '2', displayId: 'x', nickname: 'A\tB\nC' });
  live.emit('chat', { common: { msgId: '900', createTime: String(Date.now() - 60000) }, user: ann });
  assert.deepEqual(got.chat, [['2', undefined]]);
});
test('waiting between attempts', () => {
  assert.equal(waitFor(new UserOfflineError('x'), 9), 30000);
  assert.deepEqual([0, 1, 9].map(n => waitFor(undefined, n)), [5000, 10000, 60000]);
});
test('the real TikTok message format is read correctly', async () => {
  const { got, reader } = setup();
  const live = new TikTokLiveConnection('someone');
  reader.listen(live);
  const full = (type, data) => ({ ...proto[type].decode(new Uint8Array()), ...data });
  const send = (type, { common: { msgId, displayText }, user, gift, ...rest }) => {
    const message = full(type, { ...rest, user: full('User', user),
      common: full('CommonMessageData', { msgId, displayText: displayText && full('Text', { pieces: [], ...displayText }) }) });
    if (gift) message.gift = full('Gift', gift);
    return live.processDecodedData({ type, data: proto[type].decode(proto[type].encode(message).finish()) });
  };
  const user = { id: '77', displayId: 'fan', nickname: 'Fan' };
  await send('WebcastChatMessage', { common: { msgId: '11' }, user, content: 'hi' });
  await send('WebcastLikeMessage', { common: { msgId: '12' }, user, count: 12 });
  await send('WebcastSocialMessage', { common: { msgId: '13', displayText: { key: 'pm_main_follow_message_viewer_2' } }, user });
  const gift = { id: '5655', name: 'Rose', type: 1, diamondCount: 1 };
  await send('WebcastGiftMessage', { common: { msgId: '14' }, user, giftId: '5655', gift, groupId: '3', repeatCount: 5 });
  await send('WebcastGiftMessage', { common: { msgId: '15' }, user, giftId: '5655', gift, groupId: '3', repeatCount: 5, repeatEnd: 1 });
  assert.deepEqual(got, { chat: [['77', undefined]], like: [['77', 12]], follow: [['77', undefined]], gift: [['77', 250]] });
});
test('the line to the game: strangers are refused, unconfirmed gifts come again', async () => {
  const bridge = new Bridge();
  await bridge.listen(0);
  const port = bridge.server.address().port;
  const call = async hello => {
    const socket = net.connect(port, '127.0.0.1'), line = { socket, text: '' };
    socket.setEncoding('utf8'); socket.on('data', d => line.text += d); socket.on('error', () => {});
    line.closed = new Promise(done => socket.on('close', done));
    socket.write(hello);
    await new Promise(done => setTimeout(done, 80));
    return line;
  };
  const web = await call('POST / HTTP/1.1\r\n\r\nkruja\t1\n');
  await web.closed; assert.equal(web.text, '');
  bridge.gift({ id: 'a', name: 'A' }, 10); bridge.gift({ id: 'b', name: 'B' }, 20, 'Rose');
  const game = await call('kruja\t1\n');
  assert.match(game.text, /gift\t1\ta\tA\t10\ngift\t2\tb\tB\t20\tRose\n/);
  const second = await call('kruja\t1\n');
  await second.closed; assert.equal(second.text, '');
  game.socket.write('ok\t1\n'); game.socket.end(); await game.closed;
  await new Promise(done => setTimeout(done, 80));
  const again = await call('kruja\t1\n');
  assert.doesNotMatch(again.text, /gift\t1/); assert.match(again.text, /gift\t2/);
  again.socket.destroy(); bridge.close();
});
test('bad names are hidden, also when they are disguised', () => {
  const bad = nameFilter(['tradhtar']);
  for (const name of ['Kurva 12', 'KURVË', 'k u r v e', 'K.u.r.v.e', 'kuuurva', 'Pidhi', 'p1dh', 'Kar', 'F_U_C_K', 'fuсk', '𝓯𝓾𝓬𝓴 you', 'n1gg3r', 'šiptar', 'Adolf Hitler', 'www.x.com', 'Tradhtari'])
    assert.ok(bad(name), name);
  for (const name of ['Oskar', 'Karl', 'Karina', 'Karin', 'Mutlu', 'Nazim', 'Ignazio', 'Nazifa', 'Isidora', 'Dionisis', 'Pedersen', 'Qirjako', 'Niger', 'Nigeria', 'Sussex Boy', 'Ashit', 'Blerim ❤️', 'Drita 🦅', 'Dr. Agron K.', 'Sikandar', 'Picasso', '𝓛𝓮𝓪', 'Наташа', 'محمد', '12345', '...', 'Skënderbeu', 'Shqipe', 'Liridon Krasniqi', 'Kari’na', 'Arta_78', 'Rapunzel', 'Dickens', ...people.map(p => p.nickname)])
    assert.ok(!bad(name), name);
});
test('a person with a bad name keeps one plain name', () => {
  const names = [], bridge = { chat: who => names.push(who.name), gift: who => names.push(who.name) };
  const live = new FakeLive();
  new Reader({ tiktok: 'me', pointsPerCoin: 50, mostPoints: 50000 }, bridge).listen(live);
  const user = { id: '77', displayId: 'x', nickname: 'Kurva' };
  live.chat(user); live.gift(user, hearts, 1);
  assert.match(names[0], /^Mbrojtës \d+$/); assert.equal(names[1], names[0]);
});
test('the log names every gift and says when it has counted', async t => {
  const folder = fs.mkdtempSync(path.join(os.tmpdir(), 'kruja-log-'));
  t.after(() => fs.rmSync(folder, { recursive: true }));
  fs.writeFileSync(path.join(folder, '2020-01-01.txt'), 'old'); fs.utimesSync(path.join(folder, '2020-01-01.txt'), 1, 1);
  fs.writeFileSync(path.join(folder, 'mine.txt'), 'mine'); fs.utimesSync(path.join(folder, 'mine.txt'), 1, 1);
  const log = openLog(folder, () => {}), bridge = new Bridge(log), live = new FakeLive();
  new Reader({ tiktok: 'me', pointsPerCoin: 50, mostPoints: 50000 }, bridge, log).listen(live);
  await bridge.listen(0); t.after(() => bridge.close());
  live.gift(ann, rose, 5);
  const game = net.connect(bridge.server.address().port, '127.0.0.1', () => game.write('kruja\t1\nok\t1\nok\t1\n'));
  t.after(() => game.destroy());
  for (let i = 0; i < 100 && bridge.open.size; i++) await new Promise(done => setTimeout(done, 10));
  const files = fs.readdirSync(folder).sort(), text = fs.readFileSync(path.join(folder, files[0]), 'utf8');
  assert.deepEqual([files.length, files[1]], [2, 'mine.txt']);
  assert.match(text, /Gift 1: Arta \(@fake0\), 5 x Rose, 5 coins, 250 points/);
  assert.equal(text.match(/Gift 1 has counted/g).length, 1);
});
