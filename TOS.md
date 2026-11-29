# Privacy Policy

This policy explains what data the Simplex Discord bot ("the Bot") collects, why, where it is kept and how to get it removed. The Bot is run by Michael Parker ("we", "us"), who is the data controller.

Last Updated: 29/11/2026

## What we collect

The Bot only stores what a feature needs. Most features store **server settings** (server, channel and role IDs, and messages that server admins write). The features below also store data about **individual users**:

| Feature | What is stored | When |
|---|---|---|
| Leveling | Your user ID, server ID, XP and level | When you send messages in a server with leveling on |
| Counting | Your user ID, server ID, successful and failed counts | When you take part in a counting channel |
| Birthdays | Your user ID and birthday (day and month only, no year) | Only if you set it with `/birthday set`. Members of any server you share with the Bot can look it up with `/birthday find`, and it is announced in servers with birthday announcements on |
| Bot blacklist | User IDs blocked from using the Bot | Only if we block an account for abuse |

We also store server settings such as custom prefixes, welcome/goodbye messages, log channels, auto roles, reaction roles, RSS and Mastodon feeds, and question-of-the-day settings. We keep a count of how often each command is used, without recording who used it.

Some older data from retired features is still held. This includes usernames saved alongside leveling records by a previous version of the leveling system. It is covered by this policy and can be removed on request.

## What we process but do not store

- **Message content.** The Bot reads messages to respond to commands, run counting channels and award XP. Message text is not saved to our databases.
- **Server logs.** If a server's admins turn on logging, the Bot posts edited and deleted messages and member changes (such as roles and nicknames) in a channel chosen by those admins. Those posts live in that server's Discord channel, under that server's control, not in our databases. Admins can exclude specific users or roles from logging.
- **Avatars and names.** These are used to draw welcome/goodbye cards and image filters. The images are made on the fly and not kept.
- **Direct messages to the Bot.** If you DM the Bot, your message, username, user ID and any attachments are forwarded to a private channel that only the developers can see, so we can reply to support requests. Don't DM the Bot anything you don't want the developers to read.

Like most software, the Bot writes operational logs (for example error messages that may include a username or server ID). These are not saved to a file, are used only for fixing problems, and are lost when the Bot restarts.

## Third parties

We do not sell or share your data. The Bot sends limited data to these services to make features work:

- **Discord**: the platform the Bot runs on. See the [Discord Privacy Policy](https://discord.com/privacy).
- **Hetzner Online GmbH (Germany)**: hosts the server and databases.
- **top.gg**: receives your user ID to check whether you have voted, when you set a birthday.
- **some-random-api.com**: receives the link to an avatar when someone uses `/filter`.
- **RSS feeds and Mastodon instances** that server admins set up: the Bot fetches public posts from them. No user data is sent.
- **the-trivia-api.com**: question of the day questions are fetched from here. No user data is sent.

We may disclose data if required by law.

## Why we use it (legal basis)

We process this data under our **legitimate interest** in providing the features that you or your server's admins turned on. For birthdays, you provide the data yourself by choosing to set it.

## How long we keep it

- **Your data** is kept until you delete it with `/privacy delete_my_data` or ask us to remove it.
- **When you leave a server**, your XP there is deleted if that server's admins turned on `/leveling wipe_toggle`. Otherwise it is kept in case you come back.
- **When the Bot is removed from a server**, that server's settings and member data are deleted automatically **30 days** later, unless the Bot is added back first.
- **Blacklisted user IDs** are kept for as long as the block is needed to prevent abuse.

## Security

Data is stored in SQLite databases and JSON files on a server that only the developers can access. We take reasonable steps to protect it, but no system is completely secure. If a breach affects your data, we will tell affected users and server owners through Discord, and the UK ICO where the law requires it.

## Your rights

Under UK GDPR you can ask us to:

- give you a copy of the data we hold about you,
- correct it,
- delete it,
- stop or restrict processing it, or
- object to processing it.

You can do most of this yourself:

- `/privacy my_data` sends you a copy of the data the Bot holds about you.
- `/privacy delete_my_data` deletes it from every server.

For anything else, open a ticket in the [support server](https://discord.gg/d2gjWqFsTP) or email `Simplexbot@protonmail.com`, and include your Discord user ID. We may ask you to prove the account is yours, and only a server's owner can ask us to delete that server's data. We will respond within 30 days.

If you are unhappy with how we handle your data, you can complain to the UK [Information Commissioner's Office](https://ico.org.uk/make-a-complaint/).

## Children

You must meet Discord's minimum age (13, or older where your country requires it) to use the Bot. We do not knowingly store data from anyone below that age, and will delete it if we find out.

## Changes

We will update this policy when the Bot's features change. The date at the top shows the last update. Continued use of the Bot after a change means you accept the updated policy.

## Contact

Questions about this policy: `Simplexbot@protonmail.com` or the [support server](https://discord.gg/d2gjWqFsTP).

# Terms of Service

These Terms of Service ("Terms") cover your use of the Simplex Discord bot ("the Bot"), run by Michael Parker ("we", "us"). Simplex is not made by, affiliated with or endorsed by Discord Inc.

Last Updated: 29/11/2026

## 1. Accepting these Terms

By adding the Bot to a server, or by using any of its commands or features, you agree to these Terms and to the Privacy Policy above. If you don't agree, don't use the Bot. If you are a server admin, remove the Bot from your server.

If you add the Bot to a server, you confirm you have permission to do so, and you are responsible for making these Terms available to your members, for example by linking them in a rules or info channel.

## 2. Who can use the Bot

You must meet Discord's minimum age (13, or older where your country requires it) and follow [Discord's Terms of Service](https://discord.com/terms) and [Community Guidelines](https://discord.com/guidelines).

## 3. What the Bot does

The Bot provides moderation, server management, leveling, welcome messages, logging and other community features. It is free. Donations are voluntary, and they don't buy any extra rights, features or guarantees.

## 4. Server admins' responsibilities

Server admins are responsible for how the Bot is set up and used in their server. This includes:

- the permissions they give it,
- the messages, feeds and content they configure (such as welcome messages, RSS and Mastodon feeds), and
- features that post about members, such as logging edited and deleted messages, birthday announcements and leaderboards. Admins should tell their members when these are turned on.

## 5. Things you must not do

Don't use the Bot to:

- break the law or Discord's rules,
- spam, harass, threaten or mass-mention people,
- share malicious, illegal or age-restricted content,
- abuse, overload or try to break the Bot, or get around a block, or
- collect other people's data without their consent.

## 6. Blocking and ending access

We can block any user or server that breaks these Terms, or that we reasonably believe is abusing the Bot, with or without warning. We can also change, pause or shut down the Bot, or any feature, at any time.

## 7. No guarantees

The Bot is provided "as is" and "as available". We don't promise it will always work, be error-free, or keep any particular feature. Back up anything important yourself, because settings, levels and other data can be lost.

## 8. Limitation of liability

To the extent the law allows, we are not liable for any loss or damage caused by using or being unable to use the Bot, including lost data, lost profits or indirect loss. That includes anything other users do with it. Because the Bot is free, if we are found liable anyway, our total liability is limited to £10.

Nothing in these Terms limits liability that cannot be limited by law, such as liability for death or personal injury caused by negligence, or for fraud. Nothing affects your statutory rights as a consumer.

## 9. Changes to these Terms

We may update these Terms. For significant changes we will give at least 7 days' notice in the [support server](https://discord.gg/d2gjWqFsTP). Using the Bot after a change takes effect means you accept the new Terms. If you don't, stop using the Bot or remove it from your server.

## 10. Governing law

These Terms are governed by the laws of England and Wales. If you live elsewhere in the UK or in another country, you keep any protections your local law gives you.

## 11. Contact

Questions about these Terms: `Simplexbot@protonmail.com` or the [support server](https://discord.gg/d2gjWqFsTP).
