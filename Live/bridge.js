// The line to the game: plain text over TCP, on this computer only. The game calls in and says
// hello, so a web page cannot reach it. A gift stays here until the game says that it was counted.
import net from 'node:net';
import { randomUUID } from 'node:crypto';

export const PORT = 21213;
const HELLO = 'kruja\t1';

export class Bridge {
  constructor(log = () => {}, quiet = log.quiet ?? (() => {})) {
    this.log = log;
    this.quiet = quiet; // for the file only
    this.run = randomUUID();
    this.number = 0;
    this.open = new Map(); // gifts the game has not confirmed: number -> line
    this.state = 'waiting';
    this.game = null;
    this.server = net.createServer(socket => this.#call(socket));
  }

  listen(port = PORT) {
    return new Promise((done, fail) => {
      this.server.once('error', fail);
      this.server.listen(port, '127.0.0.1', () => { this.pulse = setInterval(() => this.#send('ping'), 2000); done(); });
    });
  }

  close() {
    clearInterval(this.pulse);
    this.game?.destroy();
    this.server.close();
  }

  setState(state) {
    if (state === this.state) return;
    this.state = state;
    this.#send(`state\t${state}`);
  }

  chat(who) { this.#send(`chat\t${who.id}\t${who.name}`); }
  follow(who) { this.#send(`follow\t${who.id}\t${who.name}`); }
  like(who, count) { this.#send(`like\t${who.id}\t${who.name}\t${count}`); }
  // The name of the gift, when there is one, chooses the show that the game gives it.
  gift(who, points, kind = '') {
    const line = `gift\t${++this.number}\t${who.id}\t${who.name}\t${points}${kind && `\t${kind}`}`;
    this.open.set(this.number, line);
    this.#send(line);
    return this.number;
  }

  #send(line) { if (this.game) this.game.write(line + '\n'); }

  #call(socket) {
    let text = '', known = false;
    socket.setEncoding('utf8');
    socket.setNoDelay(true);
    const stranger = setTimeout(() => socket.destroy(), 3000);
    socket.on('error', () => {});
    socket.on('close', () => {
      clearTimeout(stranger);
      if (this.game === socket) { this.game = null; this.log('The game is gone. Gifts wait for it, and those of its last second are sent again.'); }
    });
    socket.on('data', part => {
      text += part;
      if (text.length > 100000) return socket.destroy();
      const lines = text.split('\n');
      text = lines.pop();
      for (const line of lines) {
        if (!known) {
          // One game at a time; a second one keeps trying until the first is closed.
          if (line !== HELLO || this.game) return socket.destroy();
          known = true;
          clearTimeout(stranger);
          this.game = socket;
          this.#send(`hello\t${this.run}`);
          this.#send(`state\t${this.state}`);
          for (const gift of this.open.values()) this.#send(gift);
          this.log(this.open.size ? `The game is connected. ${this.open.size} gifts were waiting.` : 'The game is connected.');
        } else if (line.startsWith('ok\t')) {
          const number = Number(line.slice(3));
          if (this.open.delete(number)) this.quiet(`Gift ${number} has counted.`);
        }
      }
    });
  }
}
