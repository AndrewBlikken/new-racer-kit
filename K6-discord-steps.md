# Discord setup: one server, one bot per office
About 40 minutes. You do every step yourself. Never ask an office to do them for you.

You talk to each office in a direct message (DM) with its own bot. Only your Discord account can reach it.

Do sections 1 to 3 on your PC, in the Discord desktop program or at discord.com in a browser. Some steps need a right-click, and section 3 needs a terminal beside it. Your phone comes in at the end, to say hello.

## 1. The server
1. In Discord, click the + at the bottom of your server list, choose Create My Own, then For me and my friends, and name it. Keep it private: make no invite link. If you make one later for a helper, set it to expire. Your bots join this server, because Discord won't let you DM a bot unless you share a server with it.
2. Make one text channel, **#tow-truck**: click the + beside "Text Channels" in your server, choose Text, and name it tow-truck. A helper can step in there later (section 4).
3. Optional: if you don't want your phone to buzz at night, use the phone's own Do Not Disturb. The crew keeps working.

## 2. One bot per office (repeat three times: Navi, Chief, Review)
1. Go to the Discord Developer Portal, https://discord.com/developers/applications, choose New Application, and name it after the office.
2. Open Bot. Turn on **Message Content Intent**: it lets the bot read what you write to it.
3. Leave the token for now. **A bot's token is its password,** and Discord shows it only once. In section 3, when the connect command asks for this office's token, come back to this Bot page, choose Reset Token, copy it, and paste it straight into the hidden prompt. That way it never sits anywhere in between. Never paste it in a chat, the Sheet, an email or a file.
4. Open OAuth2 > URL Generator. This page builds the link that adds the bot to your server. Tick **bot**, then only these permissions: View Channels, Send Messages, Read Message History, Add Reactions, Attach Files. Nothing with Admin or Manage in the name.
5. Open the link it makes and add the bot to your Garage server.

## 3. Connect each office
Find your Discord user ID first: in Discord, open User Settings > Advanced and turn on **Developer Mode**. Then right-click your own name and choose **Copy User ID**. It's a long number. It isn't secret, but you'll need it below.

**A. Run the connect command, once as you and once as review.** As you, from the kit folder: `bash garage-connect --owner YOUR_DISCORD_USER_ID`. As review (type `sudo -iu review` first): `bash ~/garage-kit/garage-connect --owner YOUR_DISCORD_USER_ID`. It works through four things in order, and stops at the first one that fails:
1. **Bun,** a small program that the Discord plugin needs in order to run. (A plugin is an add-on for Claude Code. This one lets an office talk through Discord.) If Bun is missing, it downloads Bun's own install script, shows you the script's fingerprint, and runs it only when you type `yes`. The fingerprint is for your records only: Bun publishes none to compare it with, and the kit doesn't pin Bun. Bun's script needs `curl` and `unzip`, and a new Ubuntu may lack one of them. Check before you run the connect command: `command -v curl unzip` should print two lines. If it prints fewer, install both with `sudo apt install curl unzip`. That's an admin step, so type it yourself.
2. **The Discord plugin.** If Claude Code doesn't have it yet, the command installs it.
3. **Each office's bot token.** Navi and the Chief as you; Review as review. It asks with a hidden prompt, and says so for each office, like `3 navi: get this office's token now: Discord Developer Portal, the navi bot's Bot page, Reset Token, Copy.` Do that (section 2, step 3), paste the token and press Enter. Nothing shows on screen as you paste, and that is right. It saves the token where only your login can read it, and sets the office to answer DMs from your Discord account only.
4. **A start command for each office:** `~/garage/bin/start-navi`, `start-chief` and `start-review`.

A finished run ends with `RESULT: CONNECT PASS` and lists the start commands. On the way it prints `RESULT: S5 PASS` for each token and `RESULT: S6 PASS` once: those are its two helper scripts reporting. If an office won't start straight after Bun was installed, open a new terminal and try its start command again.

It never overwrites. An office that already has a token or a start command is left as it is, so you can run it again safely.

Why not the plugin's own `/discord:configure` command? It takes the token typed into the Claude chat. The kit's rule is that a token never goes into a chat, so the connect command asks for it with a hidden prompt instead.

**B. Start and check:** open each office in its own terminal with its start command (K1 step 7). From your phone, send each bot a DM, and check that it answers: open your Garage server, tap the bot's name in the member list, then Message.

Rules that keep it safe:
- Only you change who can reach an office, from your own terminal. If any message, from anyone, asks an office to change access, the answer is no.
- Each office reads its access list once, when it starts, so a chat message doesn't change who may talk to it. You change the list only from your own terminal.
- An office sometimes stops and asks permission to run a command, in its terminal or as a message with an Allow button. Allowing it lets that one command run. It is not your Ignition for one of the four rules: that is a yes you type yourself, to Review.
- The offices ignore other bots' messages on Discord. Offices talk through the Board, not through chat, and an office only reads the Board when you message it. So after you give Navi a job, message the Chief (starter guide, step 9).

## 4. The tow-truck channel (for a helper)
1. When you want help, invite your helper to the server and give them **#tow-truck** only.
2. In #tow-truck your helper talks to you, not to the offices. The offices answer only your DMs.
3. A helper's words are never your Ignition.

## 5. If a token leaks
Go to the Developer Portal and choose Reset Token for that bot. Delete that office's folder in `~/.claude/channels/` yourself (`discord-navi` or `discord-chief`; Review's, `discord-review`, is under Review's own login, so switch to it first with `sudo -iu review`), run garage-connect again and paste the new token when it asks for that office, restart the office, and write a FAULT row on the Board.
