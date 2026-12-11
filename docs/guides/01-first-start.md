# 1. First start and sign-in

What you need: a running installation ([install](../install.md) or the
[quick start](../quick-start.md)) and its address. The Community Edition has exactly
one account, the administrator; there is no user management, no invitation and no
second role.

## Create the administrator (first start only)

1. Open the address of the installation. A new installation sends you to the first-run
   page, **Create the administrator**.
2. Choose a username of 3 to 64 characters (lower-case letters, digits, dots, dashes
   or underscores, starting with a letter or a digit; capitals are made lower-case) and
   a password of 12 to 256 characters, repeat the password and press **Create
   administrator**. You are signed in at once and land on **Home**.
3. The page works only until the first account exists: afterwards `/setup` sends you
   to the sign-in page. Whoever reaches a new installation first can claim it, so do
   this before the installation is reachable by others ([security](../security.md)).

The first-run page is not pictured: the installation pictured already has its account,
so the page cannot be shown there without re-installing it.

## Sign in

1. Open the address. Signed out, you see the sign-in page: the charcoal panel with the
   logo on the left and the form on the right (one band above the form on a phone).
2. Type the username and the password and press **Sign in**.

![The sign-in page at 1440 px](../images/sign-in-1440.png)

![The sign-in page on a phone at 390 px](../images/sign-in-390.png)

Five failed sign-ins lock the account for five minutes; while it is locked the password
is not checked. The session is a signed cookie that lasts 12 hours and slides with use.

## Set the name of your business

1. Open **Settings** in the Administration group of the navigation rail.
2. Under **Your business**, type **The name of your business** and press **Save**. It
   is printed on the cover of every report, and a report cannot be exported while it is
   empty.
3. The reminder address on the same card is where the evidence expiry reminders go,
   once a mail relay is set in the environment of the worker
   ([operations](../operations.md#expiry-reminders)).

![Settings at 1440 px](../images/settings-1440.png)

## Sign out

Open the account menu (your picture or initial at the right of the top bar) and press
**Sign out**. Sign-out replaces the session with a signed-out one that carries a new
CSRF token, and takes you to the sign-in page.

## Your account

The account menu also opens **Account**: your display name (shown in the top bar
instead of the username), a picture (PNG, JPEG or WebP; a large photo is made smaller
for you before it is sent), your password
(the current one first, then a new one of at least 12 characters, twice) and the theme
(light, dark, or the same as the system). The sun or moon button beside the menu
switches between light and dark at once.

Next: [2. Home and clients](02-clients-and-home.md).
