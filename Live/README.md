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

A combo counts once, when it ends. What viewers write is never shown in the game, only their names.

## Settings

`settings.json` appears after the first start. Close the helper before you change it.

- `tiktok`: your TikTok name.
- `pointsPerCoin`, `mostPoints`: the two numbers of the table above.
- `gifts`: a fixed value for single gifts, for example `{ "Rose": 100, "Doughnut": 2000 }`. The name is the one the black window shows when the gift comes.
- `signKey`: usually empty. Only if the window says "Rate Limited" often, make a free key at https://www.eulerstream.com.

## Good to know

- TikTok has no official way to read a LIVE. This uses the unofficial package `tiktok-live-connector`, which can stop working when TikTok changes something. Only `tiktok.js` knows about it, so it can be swapped.
- To connect, that package sends the name of your LIVE to the service eulerstream.com. No password is needed; never type one here.
- The package has the licence AGPL-3.0. It is downloaded by the start file and is not part of the game. Before the game is published or sold together with this helper, check that licence again.

## For developers

`npm test` checks combos, repeated messages and lost connections. The helper listens on 127.0.0.1:21213; the game (`Assets/Scripts/Live.cs`) calls it and sends `kruja<TAB>1`. After that come lines with tabs: `hello run`, `state live|waiting|lost`, `chat id name`, `follow id name`, `like id name count`, `gift number id name points`, and `ping`. The game answers `ok number` once a gift has counted; without that answer the gift is sent again at the next connection.
