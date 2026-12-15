"""Keep the office LG TV on the ROBERT map: stop its screensaver and bring the map back.

Run by Windows Task Scheduler every 10 minutes during office hours (see README, "The TV").
Each run connects to the TV over the office network (LG's own remote-control protocol,
the one the LG ThinQ app uses), then:
  - if the TV's web browser is not the app on screen, it opens the map page again;
  - otherwise it nudges the pointer one pixel and back, which the TV counts as activity
    and which keeps the screensaver away. Nothing is clicked.

First time only: run   python keep_tv_awake.py --pair
and press Accept on the TV within 30 seconds. Do the same again if the log says the TV
has forgotten this PC (LG software updates can wipe the list of paired devices). The TV's answer is saved in a key file
(outside the repository) so later runs need no Accept.

Needs:  Python 3.8 or newer (3.12 recommended) and:  py -3.12 -m pip install bscpylgtv
Usage:  python keep_tv_awake.py --pair     first-time pairing (press Accept on the TV)
        python keep_tv_awake.py            one nudge (what Task Scheduler runs)
        python keep_tv_awake.py --show     open the map on the TV now
"""
import argparse, asyncio, copy, datetime, os, sys

# ===== SETTINGS =====
TV_IP = "10.0.21.78"                                          # the TV's address (Settings > Network > Wi-Fi > Advanced)
MAP_URL = "https://life-science-robotics.github.io/robert-tv/"
BROWSER_APP = "com.webos.app.browser"                         # the LG web browser
HERE = os.path.dirname(os.path.abspath(__file__))
OUTSIDE_REPO = os.path.dirname(os.path.dirname(HERE))         # C:\RobertTV when the repo is C:\RobertTV\robert-tv
KEY_FILE = os.path.join(OUTSIDE_REPO, "lg-tv-key.sqlite")     # pairing key from the TV, never in the repository
LOG_FILE = os.path.join(OUTSIDE_REPO, "keep_tv_awake.log")
# ====================


def log(msg):
    line = f"{datetime.datetime.now():%Y-%m-%d %H:%M:%S}  {msg}"
    print(line)
    try:
        if os.path.exists(LOG_FILE) and os.path.getsize(LOG_FILE) > 200_000:
            os.replace(LOG_FILE, LOG_FILE + ".old")
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(line + "\n")
    except OSError:
        pass


async def run(args):
    try:
        from bscpylgtv import WebOsClient
    except ImportError:
        log("bscpylgtv is not installed. Run: pip install bscpylgtv")
        return 2
    ip = args.ip or TV_IP
    client = await WebOsClient.create(ip, key_file_path=KEY_FILE, states=[], timeout_connect=5)
    # Pair without LG's old test certificate. LG updates from late 2026 block it
    # ("403 Pairing rejected: blacklisted certificate detected"). Showing the app on screen,
    # opening a web page and moving the pointer all still work without it.
    manifest = copy.deepcopy(client.manifest)
    manifest.pop("signatures", None)
    manifest.pop("signed", None)
    manifest["deviceName"] = "ROBERT TV map"
    client.manifest = manifest
    if args.pair:
        client.client_key = None          # always ask the TV for a fresh key
    if not client.is_registered() and not args.pair:
        log("Not paired with the TV yet. Run: python keep_tv_awake.py --pair  (and press Accept on the TV)")
        return 3
    try:
        if args.pair:
            log(f"Connecting to {ip}. Press Accept on the TV now (30 seconds)...")
        await asyncio.wait_for(client.connect(), timeout=40 if args.pair else 15)
    except Exception as ex:
        if args.pair and "PairException" in type(ex).__name__:
            log(f"The TV did not accept the pairing: {ex}. Press Accept on the TV within 30 seconds and try again.")
        else:
            log(f"Could not reach the TV at {ip}: {type(ex).__name__} {ex}. Is it on, on the office network, and is 'LG Connect Apps' on?")
        return 4
    try:
        if args.pair:
            log("Paired. Later runs connect without asking.")
        app = await client.get_current_app()
        if args.show or app != BROWSER_APP:
            await client.open_url(MAP_URL)
            log(f"Opened the map (the TV was showing: {app or 'nothing'}).")
        else:
            await client.move(1, 0)
            await asyncio.sleep(0.3)
            await client.move(-1, 0)
            if args.verbose:
                log("Nudged (map is on screen).")
        await asyncio.sleep(0.5)
        return 0
    except Exception as ex:
        if "not registered" in str(ex):
            log("The TV has forgotten this PC (usually after an LG software update). "
                "Pair again: py -3.12 C:\\RobertTV\\robert-tv\\tools\\keep_tv_awake.py --pair  and press Accept on the TV.")
        else:
            log(f"Connected, but the command failed: {type(ex).__name__} {ex}")
        return 5
    finally:
        try:
            await client.disconnect()
        except Exception:
            pass


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Keep the office LG TV on the ROBERT map.")
    p.add_argument("--pair", action="store_true", help="first-time pairing; press Accept on the TV")
    p.add_argument("--show", action="store_true", help="open the map on the TV now")
    p.add_argument("--ip", help=f"TV address (default {TV_IP})")
    p.add_argument("--verbose", action="store_true", help="also log ordinary nudges")
    sys.exit(asyncio.run(run(p.parse_args())))
