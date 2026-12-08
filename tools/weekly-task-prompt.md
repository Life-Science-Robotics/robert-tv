# Weekly update: instructions for the Claude scheduled task

Schedule: every Monday at 08:40 (Europe/Copenhagen). The task needs the computer, with these folders connected:
- `C:\Users\<user>\LSR Dropbox\LSR Quality Management System\2.Purchasing\Inventory`
- `C:\RobertTV`

Paste everything below the line as the task's instructions, and change the paths if yours differ.

---

Weekly update of the ROBERT TV world map (Life Science Robotics). Work on this computer's files through the remote-devices tools. Be brief; send a short summary, not narration.

FILES (on this computer)
- Source, read only, never change it: C:\Users\mikke\LSR Dropbox\LSR Quality Management System\2.Purchasing\Inventory\Life Science Robotics ApS Inventory List.xlsx (sheets "ROB Inventory list" and "RAU Inventory list").
- TV data sheet to update: C:\Users\mikke\LSR Dropbox\LSR Quality Management System\2.Purchasing\Inventory\ROBERT TV map data.xlsx. Sheet "Units" has columns Serial | Customer | City | Country | Type | Product | Delivered (Type is one of Sale, Rental, Loan, In stock, On order; Product is ROBERT or ARUS; Delivered is a date, dd-mm-yyyy). Sheet "Goals" must never be changed.
- Tools in C:\RobertTV\robert-tv\tools: find_changes.py, lock_data.py, places.txt. Password file: C:\RobertTV\key.txt. Locked output: C:\RobertTV\robert-tv\robert-data.locked.json.

STEPS
1. Stage the inventory list, ROBERT TV map data.xlsx, find_changes.py, lock_data.py, places.txt and key.txt into the workspace. Note each file's mtimeMs. Install openpyxl and cryptography with pip if missing.
2. Run: python find_changes.py "<inventory list>" "<ROBERT TV map data.xlsx>". It prints JSON with "new" (serials not on the TV sheet), "delivered" (TV rows that are "On order" but now at a customer in the inventory) and "changed" (other differences; report only).
3. If "new" and "delivered" are both empty: change nothing, do not lock or write any file, and send the summary (step 8).
4. For each "new" unit, append one row to the Units sheet, matching the existing rows' formatting (Arial, dark text, thin bottom border, date format dd-mm-yyyy):
   - Serial; Customer = the inventory customer text; Product = ROBERT, or ARUS for serials starting with R.
   - Type = the "type" field (C becomes Sale, D becomes Rental, A/AT/Q become In stock, P/R become On order). If the customer text clearly says demo, use Rental and say so in the summary.
   - Delivered = the "since" date only when Type is Sale or Rental; otherwise leave it empty.
   - City and Country: take them from an existing row with the same customer, or when the customer name clearly names a place (for example "Klinik X, Hamburg" means Hamburg, Germany). Write the English country name as used in the sheet. If the place is not clear, leave City and/or Country empty and fill those cells yellow (FFF2B3). Never guess.
   - If you filled in a city, check that places.txt has a line "City|CC|lat|lon" for it with the country's two-letter code. If it is missing and you are certain of the town's coordinates, append such a line to places.txt and commit places.txt back to C:\RobertTV\robert-tv\tools\places.txt; otherwise leave the city as is and list it under "needs attention".
5. For each "delivered" unit: on its existing row, set Type to the inventory type (Sale or Rental) and Delivered to the "since" date. Change nothing else on any existing row. Never change the "changed" units.
6. Save the workbook with openpyxl (keep all sheets and data validation). Before writing it back, check the device file's mtimeMs is unchanged since step 1; if it changed (someone edited it), stage it again and redo steps 2-6 once. Commit it back to the same Dropbox path with expectedMtimeMs. If the write is refused because the file is open in Excel, stop, lock nothing, and say so in the summary.
7. Run: python lock_data.py "<updated ROBERT TV map data.xlsx>" key.txt robert-data.locked.json (with places.txt in the same folder as lock_data.py). Commit robert-data.locked.json to C:\RobertTV\robert-tv\robert-data.locked.json. Then delete the staged copy of key.txt from the workspace. Never print, log or put the password in any message or file. Do not run git; a Windows task (tools\push.bat) pushes to GitHub at 09:30.
8. Send one short message with SendUserMessage:
   - "Added": serial, customer, city/country, type.
   - "Marked delivered": serial, customer, type.
   - "Needs attention": rows left yellow, cities not found in places.txt, anything lock_data.py listed as "Not on the map".
   - "Differences not changed": the number of "changed" units.
   - If nothing changed: "No new units in the inventory list this week."

RULES
- Only the inventory list is the source of new units. Do not use other files.
- Never delete rows, never edit the Goals sheet, never change the inventory list.
- If a step fails (a file missing, the computer unreachable, a script error), stop and report the error in the message instead of working around it.
