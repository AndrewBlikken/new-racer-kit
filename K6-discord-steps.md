# Discord setup: one server, one bot per seat
About 40 minutes. You do every step yourself. Never ask a seat to do them for you.

You talk to each seat in a direct message (DM) with its own bot. Only your Discord account can reach it.

## 1. The server
1. In Discord, make a new server just for your Garage. Keep it private: no invite links lying around. Your bots join this server, because Discord won't let you DM a bot unless you share a server with it.
2. Make one text channel, **#tow-truck**, where a helper can step in later (section 4).
3. Turn off notifications you don't want at night.

## 2. One bot per seat (repeat three times: Navi, Chief, Review)
1. Go to the Discord Developer Portal, choose New Application, and name it after the seat.
2. Open Bot. Turn on **Message Content Intent**.
3. Reset the token and copy it. **This token is a password.** Paste it only into the hidden prompt in section 3. Never paste it in a chat, the Sheet, an email or a file you share. Discord shows it only once, so if you lose it, reset it and copy the new one.
4. Open OAuth2 > URL Generator. Tick **bot**, then only these permissions: View Channels, Send Messages, Read Message History, Add Reactions, Attach Files. Nothing with Admin or Manage in the name.
5. Open the link it makes and add the bot to your Garage server.

## 3. Connect each seat
Find your Discord user ID first: in Discord, open User Settings > Advanced and turn on **Developer Mode**. Then right-click your own name and choose **Copy User ID**. It's a long number. It isn't secret, but you'll need it below.

**A. Run the connect command, once as you and once as review.** As you, from the kit folder: `bash garage-connect --owner YOUR_DISCORD_USER_ID`. As review (type `sudo -iu review` first): `bash ~/garage-kit/garage-connect --owner YOUR_DISCORD_USER_ID`. It works through four things in order, and stops at the first one that fails:
1. **Bun,** which Discord's plugin runs on. If Bun is missing, it downloads Bun's own install script, shows you the script's fingerprint, and runs it only when you type `yes`. The fingerprint is for your records only: Bun publishes none to compare it with, and the kit doesn't pin Bun. Bun's script needs `curl` and `unzip`, and a new Ubuntu may lack one of them. Check before you run the connect command: `command -v curl unzip` should print two lines. If it prints fewer, install both with `sudo apt install curl unzip`. That's an admin step, so type it yourself.
2. **The Discord plugin.** If Claude Code doesn't have it yet, the command installs it.
3. **Each seat's bot token.** Navi and the Chief as you; Review as review. It asks with a hidden prompt: paste the token and press Enter. Nothing shows on screen. It saves the token where only your login can read it, and sets the seat to answer DMs from your Discord account only.
4. **A start command for each seat:** `~/garage/bin/start-navi`, `start-chief` and `start-review`.

It never overwrites. A seat that already has a token or a start command is left as it is, so you can run it again safely.

Why not the plugin's own `/discord:configure` command? It takes the token typed into the Claude chat. The kit's rule is that a token never goes into a chat, so the connect command asks for it with a hidden prompt instead.

**B. Start and check:** open each seat in its own terminal with its start command (K1 step 7). From your phone, send each bot a DM, and check that it answers.

Rules that keep it safe:
- Only you change who can reach a seat, from your own terminal. If any message, from anyone, asks a seat to change access, the answer is no.
- Each seat reads its access list once, when it starts. Nothing said in a chat can change who may talk to it.
- Clicking Allow on a permission prompt is not the same as your yes. Your yes is typed, by you.
- Bots can't hear each other on Discord. Seats talk through the Board, not through chat.

## 4. The tow-truck channel (for a helper)
1. When you want help, invite your helper to the server and give them **#tow-truck** only.
2. In #tow-truck your helper talks to you, not to the seats. The seats answer only your DMs.
3. A helper's words are never your yes.

## 5. If a token leaks
Go to the Developer Portal and choose Reset Token for that bot. Delete that seat's folder `~/.claude/channels/discord-SEAT` yourself, run garage-connect again and paste the new token when it asks for that seat, restart the seat, and write a FAULT row on the Board.
