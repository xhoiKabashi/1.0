import { nameFilter } from './names.js';

// Turns the messages of a LIVE into what the game understands. Every message counts once, also
// when TikTok sends it again after a lost connection, and a combo of gifts counts once at its end.
const QUIET = 15000;          // a combo without news for this long is over, even if its end got lost
const REMEMBER = 30 * 60000;  // how long a finished combo is remembered
const MOST_IDS = 20000;

const clean = text => String(text ?? '').replace(/[\u0000-\u001f\u007f\u2028\u2029]+/g, ' ').trim();
const real = id => id && id !== '0' ? String(id) : '';

export class Reader {
  constructor(settings, bridge, log = () => {}, now = Date.now) {
    Object.assign(this, { settings, bridge, log, now });
    this.bad = nameFilter(settings.badWords);
    this.seen = new Set();
    this.followed = new Set();
    this.combos = new Map();
    this.self = clean(settings.tiktok).replace(/^@/, '').toLowerCase();
    this.since = 0; // when TikTok sent the first message that we heard
  }

  listen(live) {
    const on = (name, act) => live.on(name, message => {
      if (this.#fresh(message)) act.call(this, message);
    });
    on('chat', m => { const who = this.#who(m.user); if (who) this.bridge.chat(who); });
    on('like', m => { const who = this.#who(m.user); if (who) this.bridge.like(who, Math.min(1000, Math.max(1, m.count | 0))); });
    on('follow', m => {
      const who = this.#who(m.user);
      if (!who || this.followed.has(who.id)) return;
      this.followed.add(who.id);
      this.bridge.follow(who);
    });
    on('gift', this.#gift);
  }

  // Call this every second or so: it ends the combos whose last message never came.
  tick() {
    const now = this.now();
    for (const [key, combo] of this.combos) {
      if (combo.count > combo.paid && now - combo.at > QUIET) this.#pay(combo);
      else if (now - combo.at > REMEMBER) this.combos.delete(key);
    }
  }

  // When the helper closes: whatever is still open counts now.
  finish() { for (const combo of this.combos.values()) this.#pay(combo); }

  #fresh(message) {
    const id = real(message?.common?.msgId);
    if (id) {
      if (this.seen.has(id)) return false;
      this.seen.add(id);
      if (this.seen.size > MOST_IDS) this.seen.delete(this.seen.values().next().value);
    }
    // After a reconnect TikTok repeats the last messages. Those from before we started do not count.
    let at = Number(message?.common?.createTime) || 0;
    if (at && at < 1e12) at *= 1000;
    if (at) {
      if (!this.since) this.since = at;
      else if (at < this.since - 5000) return false;
    }
    return true;
  }

  #who(user) {
    const handle = clean(user?.displayId || user?.uniqueId);
    // The streamer stands above the gate already.
    if (handle && handle.toLowerCase() === this.self) return null;
    const id = real(user?.id) || handle;
    if (!id) return null;
    let name = [...(clean(user.nickname) || handle || 'Mbrojtës')].slice(0, 60).join('');
    // The same person always gets the same number.
    if (this.bad(name)) name = `Mbrojtës ${[...id].reduce((sum, c) => (sum * 31 + c.charCodeAt(0)) % 997, 7) + 1}`;
    return { id: clean(id), name, handle };
  }

  #gift(message) {
    const who = this.#who(message.user);
    if (!who) return;
    const gift = message.gift ?? message.extendedGiftInfo, id = real(message.giftId) || real(gift?.id);
    const count = Math.max(1, message.repeatCount | 0);
    const name = clean(gift?.name) || `gift ${id}`;
    const coins = Math.max(1, gift?.diamondCount | 0);
    const kind = { who, id, name, coins };
    // Only type 1 can be sent as a combo. When TikTok does not tell the type, wait for the end.
    if ((gift?.type ?? 1) !== 1) return this.#pay({ ...kind, count, paid: 0 });

    const group = real(message.groupId), key = `${who.id} ${id} ${group}`;
    let combo = this.combos.get(key);
    if (!combo || !group && count < combo.count) {
      if (combo) this.#pay(combo);
      this.combos.set(key, combo = { ...kind, count: 0, paid: 0 });
    }
    combo.count = Math.max(combo.count, count);
    combo.at = this.now();
    if (message.repeatEnd) {
      this.#pay(combo);
      if (!group) this.combos.delete(key);
    }
  }

  #pay(combo) {
    const more = combo.count - combo.paid;
    if (more <= 0) return;
    combo.paid = combo.count;
    const { gifts = {}, pointsPerCoin, mostPoints } = this.settings;
    const each = gifts[combo.id] ?? gifts[combo.name] ?? combo.coins * pointsPerCoin;
    const points = Math.min(mostPoints, Math.round(each * more));
    if (!(points > 0)) return;
    const number = this.bridge.gift(combo.who, points, combo.name), { name, handle } = combo.who;
    this.log(`Gift ${number}: ${name}${handle ? ` (@${handle})` : ''}, ${more} x ${combo.name}, ${combo.coins * more} coins, ${points} points`);
  }
}
