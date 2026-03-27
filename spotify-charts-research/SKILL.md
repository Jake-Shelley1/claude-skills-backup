---
name: spotify-charts-research
description: >
  Weekly K-Pop chart research for music industry professionals. Scrapes K-Pop ON!, All New K-Pop, Top 50 South Korea, and Top 50 Japan Spotify playlists via web research, finds songwriter/producer credits, identifies behind-the-scenes talent (excluding performing artists), deduplicates against a running Google Sheets contacts list, researches Instagram/Twitter/publisher/management info for new names, updates the Google Sheet, and emails a summary.

  Trigger when asked to: "run the spotify charts scrape", "do the weekly chart research", "find new writers/producers on the charts", "update the charts sheet", or any weekly music industry talent scouting from streaming charts.

  CONFIGURED FOR: Honua Music Group (shelley@honuamusic.com). To adapt for your own setup, change the Google Sheet ID, Composio connection ID, and email address in the Configuration section below.
---

# Spotify Charts — Weekly Writer/Producer Research

## Configuration
These are the only values that need changing when someone else sets up this skill:

```
SHEET_ID:        1-BxaN2_FjBFI1RRaPFzpVVscrE7rC_qBYD7hstesnh0
COMPOSIO_CONN:   ac_rDMcgqCpoa4Q   (Google Sheets connection, shelley@honuamusic.com)
EMAIL_TO:        shelley@honuamusic.com
GMAIL_ACCOUNT:   u/0  (mail.google.com/mail/u/0/ = shelley@honuamusic.com)
```

---

## Playlists
This skill tracks four K-Pop/Asian charts:

| # | Playlist Name | Spotify URL |
|---|---|---|
| 1 | K-Pop ON! | https://open.spotify.com/playlist/37i9dQZF1DX9tPFwDMOaN1 |
| 2 | All New K-Pop | https://open.spotify.com/playlist/37i9dQZF1DXe5W6diBL5N4 |
| 3 | Top 50 - South Korea | https://open.spotify.com/playlist/37i9dQZEVXbNxXF4SkHj9F |
| 4 | Top 50 - Japan | https://open.spotify.com/playlist/37i9dQZEVXbKXQ4mDTEBXq |

---

## Step 1 — Get today's date
Run `date +"%B %-d, %Y"` in bash. Use this in the email subject and any notes.

---

## Step 2 — Compile chart data via web research

Direct Spotify access and chart-tracking sites (kworb.net, charts.spotify.com, tophit.com, popnable.com) are blocked. Use WebSearch instead.

Search for each playlist:
- `"K-Pop ON" Spotify playlist songs [current month year]`
- `"All New K-Pop" Spotify playlist songs [current month year]`
- `"Top 50 South Korea" Spotify chart [current month year]`
- `"Top 50 Japan" Spotify chart [current month year]`
- `Gaon chart top 50 [current month year]` — useful fill-in for South Korea chart gaps
- `Oricon chart top 50 [current month year]` — useful fill-in for Japan chart gaps
- Recent K-Pop music news articles about streaming dominance this week

Compile 50 songs per playlist (200 rows total). For each: Playlist, Position (1–50), Song Title, Artists.

If a playlist can't be fully reconstructed from search results, fill what you can and mark uncertain positions as "approximate". Don't leave rows blank — an incomplete chart is more useful than a short one.

---

## Step 3 — Get writing/production credits for each unique song

Deduplicate across the 4 playlists first (same song may appear in multiple), then look up credits once per unique song.

Search: `"[Song Title]" "[Artist]" songwriter producer credits`

Good sources: Genius, AllMusic, ASCAP/BMI databases, music press coverage of new releases.

Record for each song: Writers (semicolon-separated list), Producers (semicolon-separated list). Use "N/A" if not findable after 2 searches.

---

## Step 4 — Load previously seen names from Google Sheets (deduplication)

Read all names already in the Contacts tab — these are people identified in prior weeks and should NOT be re-added or re-researched.

```
Tool: GOOGLESHEETS_VALUES_GET   (via Composio, connection ac_rDMcgqCpoa4Q)
spreadsheetId: 1-BxaN2_FjBFI1RRaPFzpVVscrE7rC_qBYD7hstesnh0
range: Contacts!A:A
```

Extract all values from column A, skip the header row ("Name"). Store as your "already seen" set.

If this call fails (connection issue, empty sheet on first ever run), treat everyone as new and note it in the email.

---

## Step 5 — Identify NEW behind-the-scenes talent

From all writers and producers collected across all songs:

**Exclude performers:** If someone appears as the main charting artist on any song in the dataset, they are a performer — exclude them even if they also wrote the song.
- A K-Pop idol writes their own songs → EXCLUDE (they're the artist)
- A songwriter writes for a K-Pop group but doesn't chart themselves → INCLUDE
- BTS members → EXCLUDE. Pdogg (their producer) → INCLUDE.

**Exclude anyone already in the Contacts tab** (loaded in Step 4).

Everyone remaining = NEW behind-the-scenes talent to research this week.

---

## Step 6 — Research contact info for new names only

For each new person, search:
- `[Name] producer songwriter Instagram`
- `[Name] music publisher`
- `[Name] management email contact`
- `[Name] Twitter music`

Fill in: Name, Role, Instagram (with @), Twitter/X (with @), Management/Email, Publisher. Use "N/A" for anything not findable.

---

## Step 7 — Update Songs & Credits tab (clear + rewrite each week)

This tab is a fresh snapshot of the current week's charts. Clear and rewrite it every run.

**7a — Clear:**
```
Tool: GOOGLESHEETS_CLEAR_VALUES
spreadsheetId: 1-BxaN2_FjBFI1RRaPFzpVVscrE7rC_qBYD7hstesnh0
range: Songs & Credits
```

**7b — Write all 200 rows + header:**
```
Tool: GOOGLESHEETS_SPREADSHEETS_VALUES_APPEND
spreadsheetId: 1-BxaN2_FjBFI1RRaPFzpVVscrE7rC_qBYD7hstesnh0
range: 'Songs & Credits'!A:F
valueInputOption: USER_ENTERED
values: [
  ["Playlist", "Position", "Song Title", "Artists", "Writers", "Producers"],
  ... 200 data rows ...
]
```

All 200 rows in one call. Writers and Producers use semicolons within cells (e.g. "Pdogg; RM; SUGA").

---

## Step 8 — Append NEW contacts to Contacts tab (never clear this tab)

The Contacts tab is a cumulative historical record — it grows every week. **Never clear it.** Only append the people who are new this week.

If 0 new people this week, skip this step. That's normal once the charts stabilize.

```
Tool: GOOGLESHEETS_SPREADSHEETS_VALUES_APPEND
spreadsheetId: 1-BxaN2_FjBFI1RRaPFzpVVscrE7rC_qBYD7hstesnh0
range: Contacts!A:F
valueInputOption: USER_ENTERED
values: [
  [name, role, instagram, twitter, management_email, publisher],
  ... new rows only, no header row ...
]
```

Columns: Name | Role | Instagram | Twitter/X | Management/Email | Publisher

---

## Step 9 — Send summary email via Gmail

**Do NOT use missive_send_email** — it returns 404 and is broken for sending.

Use the Chrome MCP to compose and send through Gmail directly.

### 9a — Get a Chrome tab
```
tabs_context_mcp (createIfEmpty: true)
```
Note a tab ID for use in subsequent calls.

### 9b — Navigate to Gmail inbox first
```
navigate(url: "https://mail.google.com/mail/u/0/", tabId: [TAB_ID])
```
Verify the page title contains "honuamusic.com" — this confirms you're in the right account.

### 9c — Open compose window
Navigate to the compose URL with subject pre-filled (URL-encode the date):
```
https://mail.google.com/mail/u/0/?view=cm&fs=1&to=shelley%40honuamusic.com&su=Weekly+Spotify+Charts+%E2%80%94+Writers+%26+Producers+([URL-ENCODED DATE])
```
Example date encoding: `March+24%2C+2026`

### 9d — Confirm compose is open
Use `get_page_text` — should show a compose interface with subject and body fields. If it shows the inbox instead, navigate to the compose URL again.

### 9e — Fill in the email body
```javascript
// javascript_tool
const bodyEl = document.querySelector('[aria-label="Message Body"]');
if (bodyEl) {
  bodyEl.focus();
  document.execCommand('selectAll', false, null);
  document.execCommand('insertText', false, `Hi,

Your weekly Spotify K-Pop chart scrape is done.

[N] new behind-the-scenes writers/producers identified this week.

Google Sheet: https://docs.google.com/spreadsheets/d/1-BxaN2_FjBFI1RRaPFzpVVscrE7rC_qBYD7hstesnh0/edit

— Claude`);
}
```

### 9f — Send
Find and click the Send button:
```javascript
// javascript_tool
const allBtns = [...document.querySelectorAll('div[role="button"]')];
const sendBtn = allBtns.find(b => {
  const label = b.getAttribute('aria-label') || '';
  const tooltip = b.getAttribute('data-tooltip') || '';
  return (label === 'Send' || tooltip === 'Send') && !label.includes('feedback');
});
if (sendBtn) {
  sendBtn.dispatchEvent(new MouseEvent('mousedown', {bubbles: true, cancelable: true}));
  sendBtn.dispatchEvent(new MouseEvent('mouseup', {bubbles: true, cancelable: true}));
  sendBtn.dispatchEvent(new MouseEvent('click', {bubbles: true, cancelable: true}));
}
```

Wait ~2 seconds, then call `get_page_text` to confirm the compose window is gone. If it's still open, use the `find` tool to locate the Send button and try again.

---

## Error handling

| Problem | Response |
|---|---|
| Chart data gaps | Fill what's findable, note "(position approximate)" |
| Credits not found | Use "N/A" after 2 searches |
| Contacts tab read fails | Treat everyone as new, note it in email |
| Email send fails | Note in output — don't let it block the sheet update |
| 0 new contacts | Normal after early weeks — send email anyway noting charts are stable |

---

## What NOT to do
- Don't use `missive_send_email` (broken — returns 404)
- Don't clear the Contacts tab (cumulative historical record)
- Don't add performers (artists who appear as the main act on charting songs)
- Don't skip the deduplication check even if it seems like everyone should be new
- Don't add a header row when appending to Contacts (the header is already there from week 1)
