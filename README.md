# ROBERT® around the world: the office TV map

A world map of every ROBERT and ARUS unit in the field, with the fiscal-year goals, shown on the office TV.

- **Live page:** https://life-science-robotics.github.io/robert-tv/
- **Data:** locked with a password. The page is public, but without the password it shows only a password box.
- **Updates:** the data is updated once a week from the inventory list. Page changes go live when they are pushed to `main`.

---

## 1. How it works

```
Life Science Robotics ApS Inventory List.xlsx   (Dropbox, the source)
        │  weekly, Monday 08:40 (Claude scheduled task) or by hand
        ▼
ROBERT TV map data.xlsx                         (Dropbox, next to the inventory list)
        │  tools/lock_data.py  or  tools/Lock ROBERT TV data.html   + the password
        ▼
robert-data.locked.json                         (this repository)
        │  tools/push.bat, Monday 09:30 (Windows Task Scheduler), or GitHub Desktop
        ▼
GitHub Pages  ──►  the LG TV's web browser (re-reads the data and checks for a new page every hour)
```

## 2. What is in this repository, and what is not

| Path | What it is |
|---|---|
| `index.html` | The TV page. All settings are at the top of the script (`SETTINGS`). |
| `map/` | Map libraries (d3, topojson), the world map, and `keep-awake.mp4`/`.webm`: a tiny silent video that keeps the TV from starting its screensaver. Don't edit. |
| `robert-data.locked.json` | The installation data, **locked**. Made by the lock tools. Never edit by hand. |
| `tools/lock_data.py` | Locks the Excel file into `robert-data.locked.json` and adds the map positions. |
| `tools/Lock ROBERT TV data.html` | The same as `lock_data.py`, as a page you open in Chrome or Edge (no Python needed). |
| `tools/places.txt` | Countries and towns with map positions, used by both lock tools. Add a line `Town|CC|lat|lon` if a town is missing. |
| `tools/find_changes.py` | Compares the inventory list with the TV Excel file (used by the weekly task). |
| `tools/push.bat` | Commits and pushes **only** `robert-data.locked.json`. Used by Windows Task Scheduler. |
| `tools/weekly-task-prompt.md` | The instructions for the weekly Claude scheduled task. |
| `tools/keep_tv_awake.py` | Keeps the TV on the map: every few minutes it reopens the map if needed, or nudges the pointer so the screensaver never starts. |
| `tools/install_keep_awake_task.bat` | Creates the Windows task that runs `keep_tv_awake.py` every 10 minutes, Mon–Fri 07:00–17:00. |

**Never in this repository** (it is public). `.gitignore` blocks most of these, but check anyway:
- `ROBERT TV map data.xlsx` and the inventory list: customer names and locations.
- The password, or `key.txt`.

## 3. The Excel file: ROBERT TV map data.xlsx

Location: `LSR Dropbox\LSR Quality Management System\2.Purchasing\Inventory\ROBERT TV map data.xlsx`

**Sheet `Units`:** one row per unit.

| Column | Example | Notes |
|---|---|---|
| Serial | 26016 | Same as in the inventory list. ARUS serials start with R. |
| Customer | Aalborg Universitetshospital | Shown on the TV. |
| City | Aalborg | Puts the dot on the map. Must be in `tools/places.txt`. |
| Country | Denmark | English name. |
| Type | Sale | `Sale`, `Rental`, `Loan` (on the map), `In stock`, `On order` (dashed ring, "coming"). |
| Product | ROBERT | `ROBERT` or `ARUS`. |
| Delivered | 15-12-2026 | Counts towards the goal of that fiscal year (Sale and Rental only). |

Yellow cells mean something is missing and needs to be filled in.

**Sheet `Birthdays`:** Name | Birthday (`dd-mm`, no year) | Show on TV (`Yes`/`No`). On the day, the TV shows a red banner and a "Tillykke med fødselsdagen" scene with Danish flags. Weekend birthdays are shown on the Friday before and the Monday after. The names are locked with the rest of the data, so they never show on the public page. Ask colleagues before adding them, and only add day and month.

**Sheet `Goals`:** one row per fiscal year (1 October – 30 September) with the ROBERT and ARUS goals. Fill in next year's goals before 1 October.

## 4. Updating the data

### A. Automatic (weekly)

1. **Monday 08:40:** a Claude scheduled task (on Mathias's account and computer) does the following:
   - reads the inventory list,
   - adds new serials to the TV Excel file and marks "On order" units as delivered,
   - locks the result into `robert-data.locked.json` in this repository folder,
   - sends a short summary of what changed.

   It never changes existing rows; differences are only reported. The full instructions are in `tools/weekly-task-prompt.md`.
2. **Monday 09:30:** Windows Task Scheduler runs `tools/push.bat`, which pushes the locked file.
3. **The PC must be on** with the Claude desktop app open. If it was off, the push runs when the PC starts (if "Run task as soon as possible after a scheduled start is missed" is ticked). The Claude part waits until the next Monday.

### B. By hand (any time, no Claude needed)

1. Update `ROBERT TV map data.xlsx` and close Excel.
2. Open `tools/Lock ROBERT TV data.html` in Chrome or Edge.
3. Drop in the Excel file, type the password twice, and click **Save**.
4. Check the message: it lists any unit whose town it can't find.
5. Move the downloaded `robert-data.locked.json` into this repository folder, replacing the old one.
6. Push it: double-click `tools/push.bat`, or use GitHub Desktop (commit "Data update", then **Push origin**).
7. The TV shows it within an hour. To see it at once, reload the page on the TV.

Python alternative: `python tools/lock_data.py "path\to\ROBERT TV map data.xlsx" C:\RobertTV\key.txt robert-data.locked.json` (needs `pip install openpyxl cryptography`).

## 5. Changing the page (design, texts, timings)

1. Clone this repository with GitHub Desktop (File → Clone repository → `Life-Science-Robotics/robert-tv`).
2. Open the folder in **VS Code** (File → Open Folder) and install the **Live Server** extension (by Ritwick Dey).
3. Right-click `index.html` → **Open with Live Server**. The page opens at `http://127.0.0.1:5500/` and reloads on every save. Type the password once; the browser remembers it.
   - Double-clicking `index.html` does **not** work: browsers block the page from reading its files that way.
   - Visual Studio works too: File → Open → Folder. But VS Code with Live Server is the quickest preview.
4. Make your change. Common ones:
   - **Timings:** the `SETTINGS` block at the top of the script.
   - **Colours:** `:root{...}` at the top of the CSS.
   - **Text sizes:** each section has its own small `<style>` block above its HTML.
5. **Keys for testing:**
   - **1–5:** play a scene (replay, top countries, clocks, distance, goal)
   - **n:** preview "New this week"
   - **d:** play a welcome
   - **→:** next stop on the tour
   - **f:** full screen
6. When you're happy, push it: in GitHub Desktop, write a summary, click **Commit to main**, then **Push origin**.
7. GitHub Pages updates within 1–2 minutes. The TV notices that the page changed and reloads by itself within an hour.

Test at 1920×1080 (browser zoom 100%, or press F11 in Chrome). The page is a fixed 1920×1080 stage that scales to any screen.

## Special days

The page works out Danish special days by itself; the code is in `index.html` under "special days". Some days are shown on the Friday before when they fall on a weekend. On such days a banner sits at the top of the map all day, and every other scene slot (every 10 minutes) becomes a full-screen greeting with an effect. Turn it off with `EVENT_SCENE=false` in `SETTINGS`. Each greeting has a short English line under the Danish text. Text panels are kept clear: effects pass behind text, and map labels are hidden where a banner or the card would cover them.

| When | Text | Effect |
|---|---|---|
| Employee birthdays (sheet `Birthdays`) | Tillykke med fødselsdagen | Danish flags, confetti |
| The week after half of a yearly goal is reached (ROBERT or ARUS, sales and rentals) | Halvvejs til årets mål | Confetti |
| Friday from 12:00 | God weekend! | Confetti |
| Monday before 11:00 | God mandag! (week number) | None |
| Last weekday of the month | Det er lønningsdag | Confetti |
| 1 Oct (first weekday) / 30 Sep | New fiscal year with the goals / thanks for the year | Fireworks / confetti |
| 24 Nov | 1 måned til jul | Snow |
| 1–22 Dec | X dage til jul (Christmas countdown) | Snow |
| Friday before each Sunday of Advent | X. søndag i advent | Snow |
| 23 Dec / 27–30 Dec / 31 Dec / first week of January | Glædelig jul / X dage til nytår / Godt nytår | Snow / fireworks |
| Fastelavn, Easter, Ascension Day, Whitsun (worked out from the date of Easter) | Fastelavn på søndag, God påske, God lang weekend, God pinse | Confetti |
| 14 Feb, 5 Jun, 23 Jun, 31 Oct, 10 Nov, first Friday of November | Valentinsdag, Grundlovsdag, Sankt Hans, Halloween, Mortensaften, J-dag | Hearts, flags, sparks, confetti, snow |

**Demo keys:**
- **e** shows the next kind of special day.
- **x** goes back to today.

## 6. Setting it up on a new computer (taking over)

1. Install **GitHub Desktop** and **Git for Windows** (git-scm.com). Clone this repository to `C:\RobertTV\robert-tv`.
2. Create `C:\RobertTV\key.txt` containing only the password. It lives outside the repository and outside Dropbox, and must never be committed.
3. Install **Python 3** and run `pip install openpyxl cryptography`. This is only needed for `lock_data.py` and `find_changes.py`; the lock page needs nothing.
4. **Windows Task Scheduler:** open Create Basic Task and set it up as follows:
   - name: `ROBERT TV push`
   - trigger: weekly, Monday 09:30
   - action: start a program, `C:\RobertTV\robert-tv\tools\push.bat`
   - under Properties → Settings, tick **Run task as soon as possible after a scheduled start is missed**
   - if Windows shows a security warning for `push.bat`: right-click → Properties → tick **Unblock**
5. **Weekly update:**
   - *With Claude:* in the Claude desktop app, create a scheduled task (Monday 08:40) that may use this computer. Connect the Dropbox `Inventory` folder and `C:\RobertTV`, and paste the text from `tools/weekly-task-prompt.md` as its instructions. Change the paths if yours differ.
   - *Without Claude:* update the Excel file by hand (section 3) and lock it (section 4B) whenever there is a new sale or rental.

## 7. The TV (LG, webOS)

1. Connect it by Ethernet or Wi-Fi and open **Web Browser**.
2. Go to https://life-science-robotics.github.io/robert-tv/ and **bookmark** it.
3. Type the password once with the remote. The TV remembers it.
4. Turn on the browser's **full screen** mode from its menu.
5. Turn off **Auto Power Off**: Settings → General → Eco / Energy saving. Otherwise the TV switches itself off after a few hours.
6. After a power cut or restart, open the bookmark again. The LG browser can't start the page by itself.
7. The page asks the TV to stay awake (wake lock and a tiny silent video), but this LG ignores that. So a PC keeps it awake instead (below).

### Keeping the TV awake (stops the screensaver)

`tools/keep_tv_awake.py` runs on a PC on the office network every 10 minutes during office hours. It uses LG's network remote control: if the map isn't on screen it opens it again, and otherwise it moves the pointer one pixel and back.

- **TV:** LG 32LQ63006LA (webOS 7.1), on Wi-Fi `LSR_Kontor`, IP **10.0.21.78**, Wi-Fi MAC `C4:E5:32:FB:2C:A8`. If the IP changes, update `TV_IP` at the top of the script. Ask IT to reserve the address for that MAC.
- **On the TV:** turn on **LG Connect Apps** / **Mobile TV On** (Settings → General → Devices).

**One-time setup on the PC:**
1. Install **Python 3.12** (python.org, "Install for current user", no admin needed), then run `py -3.12 -m pip install bscpylgtv`. The LG library needs Python 3.8 or newer.
2. `py -3.12 C:\RobertTV\robert-tv\tools\keep_tv_awake.py --pair`, then press **Accept** on the TV within 30 seconds. The pairing key is saved as `C:\RobertTV\lg-tv-key.sqlite`, outside the repository.
3. `py -3.12 C:\RobertTV\robert-tv\tools\keep_tv_awake.py --show`: the map should open on the TV.
4. Double-click `tools\install_keep_awake_task.bat` to create the Windows task **ROBERT TV keep awake**.

**Good to know:**
- The PC must be on and on the office network during office hours.
- Problems are written to `C:\RobertTV\keep_tv_awake.log`.

## 8. Changing the password

1. Lock the data with the new password, by hand (section 4B) or by changing `C:\RobertTV\key.txt` and running `lock_data.py`. Then push.
2. The TV asks for the new password the next time it loads the data. Type it once with the remote.
3. Use at least 12 characters (a short sentence works well), and not a password used anywhere else.

## 9. Troubleshooting

| What you see | Why | What to do |
|---|---|---|
| "No data found" | `robert-data.locked.json` is missing or has a different name. | Lock and push the data again (4B). |
| "Wrong password" | The data was locked with another password. | Type the password used in the lock tool or in `key.txt`. |
| "Could not load the map" | The page was opened by double-clicking. | Use Live Server or the live address. |
| A unit is missing from the map | It has no city, a misspelled city, or a type of In stock. | Fix the Excel row. If the town is unknown, add a line to `tools/places.txt`, then lock and push again. |
| The TV still shows old data | It reads the data once an hour. | Wait, or reload the page on the TV. |
| push.bat says "No change to push" | The locked file is the same as last week. | Nothing to do. |
| push.bat asks for a GitHub login | Git for Windows isn't signed in. | Sign in once in the window that opens. |
| The TV goes into its screensaver | The keep-awake task isn't running, or can't reach the TV. | Check that the PC is on. Read `C:\RobertTV\keep_tv_awake.log`. Run `keep_tv_awake.py --show` by hand. If it says the TV can't be reached, check the TV's IP and that LG Connect Apps is on. |
| The log says the TV has forgotten this PC, or `401 not registered` | An LG software update wiped the TV's list of paired devices. | Run `py -3.12 C:\RobertTV\robert-tv\tools\keep_tv_awake.py --pair` and press Accept on the TV within 30 seconds. The script pairs without LG's old test certificate, which newer LG updates block (`403 ... blacklisted certificate`). |
| Weekly summary didn't arrive | The PC was off, or the Claude app was closed at 08:40. | Run the update by hand (4B), or ask Claude to run the scheduled task now. |
