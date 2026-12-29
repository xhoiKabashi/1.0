# TikTok LIVE helper

A small program that reads your LIVE and passes chat, likes, follows and gifts to the game. It runs beside the game, on the same computer.

## Start

1. Once: install **Node.js** (the LTS version) from https://nodejs.org.
2. Try it without TikTok: double-click **Start test.cmd**, then start the game. Sixty fake viewers come to the wall and send gifts. Every two minutes the connection "drops" for ten seconds.
3. For a real LIVE: go LIVE, double-click **Start TikTok.cmd** and type your TikTok name the first time. The order does not matter; the helper waits until you are LIVE and the game connects by itself.

Leave the black window open while you stream. Close it with Ctrl+C. At the bottom of the game's menu you read **TikTok u lidh** when all is well. During a battle nothing is shown unless the connection is lost.

## What viewers do

| On TikTok | In the game |
| --- | --- |
| Writes in the chat or follows | Gets a place on the wall with his name |
| Writes again, or gives 15 likes | His archer shoots three arrows, within a few seconds |
| Does any of this in the last stand | Helps to save the gate |
| Sends a gift | Points: 50 for each coin, at most 50,000 for one gift or combo |

A combo counts once, when it ends. What viewers write is never shown in the game, only their names. A bad name or a link is shown as "Mbrojtës" and a number. The word list cannot know everything: click a name in the game with the right mouse button to remove that person.

Each gift also gets a show of its own in the game: another sound, another text, and for bigger gifts another camera. A Rose brings petals and a heart brings hearts, unless they were just shown.

## Where is my gift?

Open today's file in the folder `log`. Each gift has a number, the sender, the coins and the points:

```
21:03:11  Gift 17: Ana (@ana.k), 5 x Rose, 5 coins, 250 points
21:03:12  Gift 17 has counted.
```

Without the second line the game has not saved it yet: it was closed, or still in its menu. Such a gift counts as soon as a match runs, as long as the black window stays open. If the game crashes, leave this window open, start the game again and click **Vazhdo ndeshjen**. Files older than 30 days are deleted.

## Settings

`settings.json` appears after the first start. Close the helper before you change it.

- `tiktok`: your TikTok name.
- `pointsPerCoin`, `mostPoints`: the two numbers of the table above.
- `gifts`: a fixed value for single gifts, for example `{ "Rose": 100, "Doughnut": 2000 }`. The name is the one the black window shows when the gift comes.
- `badWords`: more words that must not be in a name, for example `["word"]`.
- `signKey`: usually empty. Only if the window says "Rate Limited" often, make a free key at https://www.eulerstream.com.

## Good to know

- TikTok has no official way to read a LIVE. This uses the unofficial package `tiktok-live-connector`, which can stop working when TikTok changes something. Only `tiktok.js` knows about it, so it can be swapped.
- To connect, that package sends the name of your LIVE to the service eulerstream.com. No password is needed; never type one here.
- The package has the licence AGPL-3.0. It is downloaded by the start file and is not part of the game. Before the game is published or sold together with this helper, check that licence again.

## For developers

`npm test` checks combos, repeated messages and lost connections. The helper listens on 127.0.0.1:21213; the game (`Assets/Scripts/Live.cs`) calls it and sends `kruja<TAB>1`. After that come lines with tabs: `hello run`, `state live|waiting|lost`, `chat id name`, `follow id name`, `like id name count`, `gift number id name points kind` (the last is the name of the gift), and `ping`. The game answers `ok number` once a gift is in its saved match; without that answer the gift is sent again at the next connection.
