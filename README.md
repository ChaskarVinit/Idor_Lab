# PaySlip Portal — IDOR CTF Challenge

## Story

CorpHR just launched a shiny new employee self-service portal where staff can
view their digital payslips by logging in and clicking "View My Payslip." The
developers were in a rush to ship before the quarter-end deadline and trusted
that since users only see a "My Payslips" link in their own dashboard, nobody
would think to check what's *behind* that link.

**Your goal:** log in as a low-level employee and find the payslip belonging
to the CFO to steal their salary details (and the flag hidden in it).

## Vulnerability

**Insecure Direct Object Reference (IDOR)** on the `/payslip/<id>` endpoint.
The server checks that a user is logged in, but never checks that the
requested payslip actually belongs to that user. Payslip IDs are sequential
integers, making them easy to guess or enumerate.

## Setup

```bash
pip install -r requirements.txt
python app.py
```

The app will start on `http://localhost:5000`.

## Playing the Challenge

1. Visit `http://localhost:5000` and log in with the demo account shown on
   the login page:
   - Username: `jdoe`
   - Password: `pass123`
2. On the dashboard, click **"View My Payslip"** — notice the URL is
   `/payslip/101`.
3. Try changing the number in the URL (`/payslip/102`, `/payslip/103`, ...).
4. Somewhere in the 100–120 range is the CFO's payslip, which contains
   the flag.

## Solution (Spoilers!)

<details>
<summary>Click to expand</summary>

After logging in as `jdoe`, the dashboard links to `/payslip/101`. Since the
IDs are sequential and there's no ownership check on the server, you can
simply iterate through nearby IDs:

```bash
for i in $(seq 100 120); do
  curl -s -b "session=<your_session_cookie>" http://localhost:5000/payslip/$i | grep -q "CTF{" && echo "Found at $i"
done
```

Or just manually browse to `http://localhost:5000/payslip/109` while logged
in — this belongs to `cfo_wilson` and reveals:

```
CTF{1d0r_5al4ry_l34k_2024}
```

**The fix:** the `/payslip/<id>` route must verify that
`payslip["owner_id"] == session["user_id"]` before returning any data,
returning a 403 Forbidden otherwise. See the commented-out fix in `app.py`.

</details>

## File Structure

```
payslip-portal/
├── app.py                  # Flask application (vulnerable route inside)
├── requirements.txt
├── static/
│   └── style.css
└── templates/
    ├── login.html
    ├── dashboard.html
    ├── payslip.html
    └── error.html
```

## Disclaimer

This application is intentionally vulnerable and built for educational CTF
purposes only. Do not deploy it on a public-facing server or reuse this
authentication pattern in real projects.
