# Clearbook (Mac app)

**Know where your money goes. Pay $0 to find out.**

Clearbook is a free expense tracker that runs entirely on your own Mac.
Connect your banks through Plaid (with your own free Plaid keys) or log
expenses by hand, and see where your money went: living costs vs one-offs,
spending and income by category, and your balance over time.

**Your data never leaves your computer.** It's stored in
`~/Library/Application Support/Clearbook`, readable only by your Mac user.

## Install

1. Download **Clearbook-mac.zip** and double-click it to unzip.
2. Drag **Clearbook** into your **Applications** folder.
3. **First time only.** Clearbook isn't from the App Store, so macOS
   blocks it once:
   - Double-click Clearbook. macOS says it can't verify it; click **Done**.
   - Open **System Settings → Privacy & Security**, scroll down, and click
     **Open Anyway** next to "Clearbook was blocked". Confirm with your
     password or Touch ID.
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

Set `CLEARBOOK_DATA_DIR` to use a different data folder (handy for trying
things out). `CLEARBOOK_LOCAL=0` switches to the multi-user website mode the
app's code also supports.
