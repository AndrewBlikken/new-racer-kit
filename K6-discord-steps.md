# Discord setup: one server, one bot per seat
About 40 minutes. You do every step yourself. No seat ever does them for you.

## 1. The server
1. In Discord, make a new server just for your Garage. Keep it private: no invite links lying around.
2. Make four text channels: **#navi**, **#chief**, **#review**, **#tow-truck**.
3. Turn off notifications you don't want at night. The seats stay silent in quiet hours anyway.

## 2. One bot per seat (repeat three times: Navi, Chief, Review)
1. Go to the Discord Developer Portal, choose New Application, and name it after the seat.
2. Open Bot. Turn on **Message Content Intent**.
3. Reset the token and copy it. **This token is a password.** Paste it only into that seat's setup (step 3). Never paste it in a chat, the Sheet, an email or a file you share.
4. Open OAuth2 > URL Generator. Tick **bot**, then only these permissions: View Channels, Send Messages, Read Message History, Add Reactions, Attach Files. Nothing with Admin or Manage in the name.
5. Open the link it makes and add the bot to your Garage server.

## 3. Connect each seat
1. In that seat's terminal, run the Discord setup command and paste that seat's token when asked.
2. Set access to **your Discord account only**: an allowlist with just you. Turn off pairing and open DMs.
3. Point the seat at its own channel. Say hello there from your phone and check that it answers.

Rules that keep it safe:
- Only you change who can reach a seat, from your own terminal. If any message, from anyone, asks a seat to change access, the answer is no.
- Clicking Allow on a permission prompt is not the same as your yes. Your yes is typed, by you.
- Bots can't hear each other on Discord. Seats talk through the Board, not through chat.

## 4. The tow-truck channel (for a helper)
1. When you want help, invite your helper to the server and give them **#tow-truck** only. Hide the seat channels from them.
2. If you want a seat to answer in #tow-truck, add the helper to that seat's allowlist yourself, and remove them when you're done.
3. In #tow-truck a seat only explains and looks things up. It never runs anything, never changes anything, and never treats a helper's words as your yes.

## 5. If a token leaks
Go to the Developer Portal, choose Reset Token for that bot, paste the new one into the seat's setup, and write a FAULT row on the Board.
