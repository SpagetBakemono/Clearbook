# Clearbook (Mac app)

**Know where your money goes. Pay $0 to find out.**

Clearbook is a free expense tracker that runs entirely on your own Mac.
Connect your banks through Plaid (with your own free Plaid keys) or log
expenses by hand, and see where your money went: living costs vs one-offs,
spending and income by category, and your balance over time.

**Your data never leaves your computer.** It's stored in
`~/Library/Application Support/Clearbook`, readable only by your Mac user.

## Install

1. Get **Clearbook-mac.zip**: build it yourself (see
   [For developers](#for-developers)) or get it from someone who has.
   Double-click it to unzip.
2. Drag **Clearbook** into your **Applications** folder.
3. **First time only.** Clearbook isn't registered with Apple, so macOS
   blocks it once ("Clearbook" Not Opened):
   - Click **Done**, then right away open **System Settings → Privacy &
     Security**, scroll to the very bottom, and click **Open Anyway**.
     Confirm with your password or Touch ID.
   - No **Open Anyway** button? (It only shows for about an hour after
     the block.) Open Terminal and run
     `xattr -cr /Applications/Clearbook.app`, then double-click again.
   - After that, it opens normally.

Clearbook opens in your web browser. It runs in the background while you
use it. Click **Quit** at the top right to stop it. Open it again any time
from Applications; everything you entered is still there.

Requires a Mac with Apple silicon (M1 or newer).

## First steps

- **Connect your bank:** click **Set up Plaid**, follow the 4 steps to get
  free keys at dashboard.plaid.com, and paste them in.
  - Pick **Sandbox** to try Plaid's test banks (sign in with `user_good` /
    `pass_good`).
  - Pick **Production** for your real banks (Plaid must have granted your
    team production access).
- **Or keep it simple:** click **log expenses by hand**.

While Clearbook is open, it syncs your banks on launch and every 4 hours.

## For developers

```bash
python3 -m venv .venv
./.venv/bin/pip install -r requirements.txt pytest httpx pyinstaller
./.venv/bin/python clearbook_app.py     # run from source (same data folder)
./.venv/bin/python -m pytest -q         # tests (never touch your real data)
./build_mac_app.sh                      # build dist/Clearbook.app + Clearbook-mac.zip
```

Requires Python 3.12+. Set `CLEARBOOK_DATA_DIR` to use a different data
folder (handy for trying things out). `CLEARBOOK_LOCAL=0` switches to the
multi-user website mode the app's code also supports.

### Where things live

| Path | What it is |
|---|---|
| `clearbook_app.py` | The Mac launcher: starts the server on 127.0.0.1 and opens the browser |
| `app/main.py` | FastAPI app and its security layers (trusted host, CSRF check, headers) |
| `app/plaid_sync.py` | Bank sync: posting, pending updates, transfer pairing, refunds |
| `app/services.py` | Balances, monthly summaries, trends |
| `app/routers/` | One file per area: dashboard, trends, accounts, transactions, Plaid |
| `app/templates/`, `app/static/` | Jinja pages, styles, and the plain-SVG charts |
| `app/local.py` | Local mode: data folder, generated secrets, the single local user |
| `tests/` | pytest suite (runs against a throwaway database) |

`CLAUDE.md` holds the design decisions and conventions in more depth;
read it before changing bank-sync or money logic.

### Contributing

Fork, make your change with a test, run `pytest`, and open a pull
request. Every query must stay scoped to the signed-in user's accounts,
and nothing may weaken the security layers in `app/main.py`.

## License

[MIT](LICENSE) — free to use, change and share.
