# Parser Fix Summary

## Issue
Notifications were showing "Unknown Game (Unknown Date)" and "Unknown Venue" instead of the actual game names and venue information.

### Example of the Problem:
```
🎉 Available Tickets Found!
Found 5 available ticket listing(s)

🎫 Unknown Game (Unknown Date)
Venue: Unknown Venue

• 指定席Ｂ１塁
  1 tickets - ¥3,000
```

## Root Cause
The parser was incorrectly trying to extract concert information from each individual listing object. However, in the TixPlus API response structure:

- Concert information (name, date, venue) is at the **top level**: `props.concert`
- Individual listings are at: `props.listings.data[]`
- Each listing only contains a `concert_id`, **not** the full concert object

## Solution
Updated `src/parser.py` to:

1. Extract concert information from `props.concert` at the top level of the response
2. Pass this information to each listing during parsing
3. Use the top-level concert data for all tickets from that response

### Changes Made:
- Modified `parse_response()` method to extract concert info before processing listings
- Updated `_parse_listing()` method signature to accept concert info as parameters
- Concert name, date, and venue are now correctly propagated to all tickets

## Result
Notifications now correctly display:

```
🎉 *Available Tickets Found!*
Found 3 available ticket listing(s)

🎫 *オーストラリア - チャイニーズ・タイペイ (2026-03-05)*
Venue: 東京ドーム

• *指定席Ａ１塁*
  2 tickets - ¥9,000
  [View Listing](https://tradead.tixplus.jp/wbc2026/buy/bidding/listings/1514)
```

## Testing
Tested with real API response data from `api1.txt` and confirmed:
- ✓ Game names are correctly extracted
- ✓ Dates are correctly extracted
- ✓ Venue names are correctly extracted
- ✓ Notifications display the correct information

## Files Modified
- `src/parser.py` - Updated parsing logic to extract concert info from correct location

## Date Fixed
February 4, 2026
