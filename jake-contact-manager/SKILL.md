---
name: jake-contact-manager
description: "Contact Manager"
---

---
name: contact-manager
description: >
  Automatic contact extraction and Google Sheets management for Jake Shelley's Network spreadsheet.
  ALWAYS trigger this skill when Jake pastes a Missive URL (mail.missiveapp.com), provides contact info manually,
  mentions adding/removing/moving a contact, or references his contacts sheet. This includes any URL containing
  "missiveapp.com/#" or "missiveapp.com/conversations", any message like "add this person to my contacts",
  "move them to [company]", "delete [name] from my sheet", or "here's a new contact". Even casual phrasing
  like "got a new one" followed by a name/email should trigger this skill. When in doubt, trigger — Noah expects
  this to run automatically without being asked.
---

# Contact Manager for Jake Shelley's Network Contacts

When Jake posts a Missive URL or provides contact info, execute the full workflow below without asking clarifying questions. Act immediately and autonomously.

## Google Sheet Reference

- **Spreadsheet ID**: `1-X1el1TtXUmwWADT4QhBY-qzRvzgKnaw090MDdlBC04`
- **Columns**: A=Location, B=Type, C=Company, D=Name, E=Email, F=Position/Title, G=Phone number
- **Tabs**: MASTER, KPOP, WRITERS
- **Organization**: Contacts are grouped by Location → Type → Company

### Type Categories (use these exact strings)
- Managers
- Publishers
- Record Label
- Sync
- Sync Supervisors
- PRO's
- Distributors
- Booking Agents
- Streaming Services
- Attorney's
- Photographers
- Other

## Workflow: Missive URL Received

Execute these steps in order. Do not ask for confirmation — just do it.

### Step 1: Fetch the Conversation
Use `missive_get_messages` with the conversation ID from the URL (the UUID after `/conversations/`).

### Step 2: Extract Contact Info
From the email thread, identify all people who are NOT Jake Shelley. Extract:
- Name (from email signatures, "From" fields)
- Email address (check signatures, headers; if not visible in Missive output, use Chrome to open the Missive URL and read the full headers)
- Phone number (from signatures)
- Company (from signatures, email domains, or context)
- Position/Title (from signatures)

If the Missive output doesn't show email addresses, open the Missive URL in Chrome using the browser tools, then use `read_page` to extract full email addresses from the conversation view.

### Step 3: Research Online
For each contact, search the web to determine:
- Their current company and role
- Their geographic location (city)
- Any additional context about what they do in the music industry

This determines which sheet tab (North America vs Europe vs Asia etc.) and which Type category they belong to.

### Step 4: Check for Duplicates (and Detect Company Moves)
Before adding, search the Google Sheet to see if the contact already exists. Use the Google Visualization API query from the sheet tab in Chrome:
```
fetch('https://docs.google.com/spreadsheets/d/1QZWuba-OsetvUcCpkUWFyK63kMLRRtkIsdPJ5YakjKA/gviz/tq?tqx=out:json&sheet=SHEET_NAME&range=A1:G2000')
```
**IMPORTANT**: The North America tab has 1100+ rows across many Type sections. Query column B separately with `range=B1:B1200` to find all Type section boundaries first, then use targeted ranges (e.g., `A687:G920`) for specific sections rather than assuming all data fits in the first 500 rows.

Search by name AND email AND company. Three possible outcomes:
1. **No match found**: Proceed to add the new contact normally.
2. **Exact match (same name + same company)**: Tell Noah the contact already exists. Do not add a duplicate.
3. **Name match but different company or email domain**: The person has likely switched companies. **Automatically handle this as a company move** — don't skip them as a duplicate and don't ask Noah what to do:
   - Delete the old row (right-click the row number → "Delete row")
   - Then add the contact fresh in the correct new location (correct Type section, grouped with the new company)
   - Tell Noah the contact was moved from [old company] to [new company], including old and new email if it changed

### Step 5: Determine Placement
Based on research:
1. **Tab**: Match location to the correct regional tab (US/Canada → North America, UK → Europe, etc.)
2. **Type**: Match their role to the closest Type category listed above
3. **Location value**: Use the city abbreviation matching nearby entries (e.g., "LA", "NY", "Nashville", "London")
4. **Company grouping**: If the company already has contacts in the sheet, the new contact MUST go adjacent to them — not at the end of the section. Search for the company name first.

### Step 6: Add the Contact via Chrome

**Do NOT use Composio GOOGLESHEETS append** — it adds rows to the bottom of the sheet, which breaks the Location → Type → Company grouping that Noah maintains. Instead, use Claude in Chrome to insert rows at the correct position in the sheet.

The sheet should already be open in Chrome from Step 4. Here's the proven technique:

1. **Find the insertion point**: Use Cmd+F to search for the company name or nearby entries. If the company already exists, insert adjacent to those rows. If it's a new company, find the end of the relevant Type section.
2. **Insert a row**: Right-click the row number at the insertion point → click "Insert 1 row below". For multiple contacts from the same company, insert all needed rows first before filling any in.
3. **Navigate to the new row**: Click the Name Box (top-left corner, shows current cell reference like "A1102"), type the target cell (e.g., "A1104"), press Enter.
4. **Enter data cell by cell** using alternating `type` and `key Tab` commands:
   - `type` "LA" → `key Tab`
   - `type` "Other" → `key Tab`
   - `type` "Company Name" → `key Tab`
   - `type` "Person Name" → `key Tab`
   - `type` "email@example.com" → `key Tab`
   - `type` "Position" → `key Return`
5. For the next row, navigate via Name Box again and repeat.

**CRITICAL**: Never embed tab characters (`\t`) in a single `type` command (e.g., `"LA\tOther\tCompany"`) — this puts ALL the data into a single cell as one string instead of spreading across columns. Always use separate `type` calls with `key Tab` between them.

Row numbers shift every time contacts are added, so never rely on memorized row numbers. Always use Cmd+F search or the gviz query to find current positions.

### Step 7: Confirm
Tell Noah what was added, including name, company, type, and which tab it was added to.

## Workflow: Manual Contact Info

If Noah provides contact info directly (name, email, company, etc.), skip Step 1-2 and go straight to Step 3 (research), then continue through Steps 4-7.

## Workflow: Move a Contact

If Noah says someone switched jobs or needs to be moved:
1. Search the sheet for the existing entry
2. Note the current row data
3. Delete or update the existing row
4. Add the new entry in the correct location

## Workflow: Delete a Contact

If Noah asks to remove someone:
1. Search the sheet for the entry
2. Confirm which entry will be removed
3. Remove it

## Important Notes
- Never ask "who should I add?" — figure it out from the email thread context
- Noah's own contact info (shelley@honuamusic.com, 607-351-4600) should never be added
- If multiple new contacts appear in a thread, add all of them
- Email addresses are critical — always try to get them
- When in doubt about Type, use "Other"
- When in doubt about Location, search online for the company headquarters
- Always group contacts from the same company together in adjacent rows
- The North America tab has 1100+ rows — row numbers shift as contacts are added, so always search for current positions rather than relying on remembered row numbers
- Read MEMORY.md first — it contains the full sheet structure, column layout, type categories, location sections, and the data entry technique so you don't need to re-learn it each session
- Common domain mappings: @umusic.com = Universal Music, @manatt.com = Manatt law firm (Attorney's type), @limebluemusic.com = Lime Blue Music