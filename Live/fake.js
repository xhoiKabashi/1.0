// Sixty people who do not exist, with messages in the form TikTok uses. They repeat messages, send
// combos and lose the connection, as a real LIVE does.
import { EventEmitter } from 'node:events';

const names = ['Arta', 'Blerim', 'Drita 🦅', 'Ermal', 'Flutura', 'Gent', 'Hana', 'Ilir', 'Jeta', 'Kushtrim',
  '𝓛𝓮𝓪', 'Mentor', 'Nora', 'Petrit', 'Rina ❤️', 'Shpend', 'Teuta', 'Valon', 'Xheni', 'Zana'];
export const people = Array.from({ length: 60 }, (_, i) => ({
  id: String(7000000 + i), displayId: `fake${i}`,
  nickname: i === 59 ? 'Një emër shumë shumë i gjatë për murin' : names[i % 20] + (i < 20 ? '' : ` ${1 + i / 20 | 0}`)
}));
export const goods = [
  { id: '5655', name: 'Rose', type: 1, diamondCount: 1 },
  { id: '5269', name: 'TikTok', type: 1, diamondCount: 1 },
  { id: '5879', name: 'Doughnut', type: 1, diamondCount: 30 },
  { id: '5660', name: 'Hand Hearts', type: 2, diamondCount: 100 },
  { id: '6090', name: 'Fireworks', type: 2, diamondCount: 1088 }
];

export class FakeLive extends EventEmitter {
  constructor(speed = 1) { super(); this.speed = speed; this.number = 0; this.group = 0; this.sent = []; this.gifts = 0; this.coins = 0; }
  say(kind, data) {
    const message = { common: { msgId: String(++this.number), createTime: String(Date.now()) }, ...data };
    this.sent.push([kind, message]);
    if (this.sent.length > 40) this.sent.shift();
    this.emit(kind, message);
    return message;
  }
  chat(user) { this.say('chat', { user, content: 'Mbroje Krujën!' }); }
  like(user, count = 15) { this.say('like', { user, count }); }
  follow(user) { this.say('follow', { user }); }
  // A combo tells its running total several times; only the last message has repeatEnd.
  gift(user, gift, times, loseEnd = false) {
    const all = { user, gift, giftId: gift.id, groupId: String(++this.group) };
    this.gifts++; this.coins += gift.diamondCount * times;
    if (gift.type !== 1) { this.say('gift', { ...all, repeatCount: times, repeatEnd: 0 }); return; }
    for (let n = 1; n <= times; n++) this.say('gift', { ...all, repeatCount: n, repeatEnd: 0 });
    if (!loseEnd) this.say('gift', { ...all, repeatCount: times, repeatEnd: 1 });
  }
  // What TikTok does after a reconnect.
  repeat() { for (const [kind, message] of [...this.sent]) this.emit(kind, message); }
}

export function run(live, bridge, log) {
  let beat = 0;
  bridge.setState('live');
  log('Test: sixty fake viewers. Every two minutes the connection drops for ten seconds.');
  return setInterval(() => {
    const phase = ++beat % 240;
    if (phase === 220) { bridge.setState('lost'); log('Test: connection dropped.'); }
    if (phase >= 220) return;
    if (phase === 0) { bridge.setState('live'); live.repeat(); log('Test: connection is back.'); }
    const any = () => people[Math.random() * people.length | 0];
    if (beat <= 60) live.chat(people[beat - 1]);
    else if (Math.random() < .5) live.chat(any());
    if (Math.random() < .6) live.like(any());
    if (beat % 25 === 0) live.follow(any());
    if (beat % 12 === 0) live.gift(any(), goods[Math.random() * goods.length | 0], 1 + (Math.random() * 10 | 0), beat % 60 === 0);
  }, 500);
}
