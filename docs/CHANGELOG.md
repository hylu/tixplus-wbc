# Changelog

All notable changes to the WBC 2026 Ticket Monitor project.

## [2026-02-04] - Latest Updates

### Added

#### Heartbeat Feature
- **Periodic "I'm alive" messages**: Monitor now sends heartbeat messages to confirm it's running
- **Configurable interval**: Default 1800 seconds (30 minutes), adjustable in `config.yaml`
- **Uptime tracking**: Each heartbeat shows how long the monitor has been running
- **Enable/disable option**: Can be turned off if not needed
- **Documentation**: Added `HEARTBEAT_FEATURE.md` with comprehensive guide

**Configuration**:
```yaml
heartbeat:
  enabled: true
  interval: 1800  # 30 minutes
```

**Heartbeat Message Format**:
```
💚 Heartbeat: Monitor is running (uptime: 30 min)
🕐 2026-02-04 13:42:08
```

### Fixed

#### Game Name Display in Notifications
- **Issue**: Notifications were showing "Unknown Game (Unknown Date)" and "Unknown Venue"
- **Root Cause**: Parser was looking for concert info in wrong location in API response
- **Solution**: Updated parser to extract concert information from `props.concert` at top level
- **Result**: Notifications now correctly display game names, dates, and venues

**Before**:
```
🎫 Unknown Game (Unknown Date)
Venue: Unknown Venue
```

**After**:
```
🎫 オーストラリア - チャイニーズ・タイペイ (2026-03-05)
Venue: 東京ドーム
```

**Files Modified**:
- `src/parser.py` - Updated `parse_response()` and `_parse_listing()` methods

**Documentation**:
- Added `PARSER_FIX_SUMMARY.md` with detailed explanation

## Previous Features

### Telegram Support
- Added Telegram Bot API support as primary notification method
- Telegram setup guide in `TELEGRAM_SETUP.md`
- Comparison document `TELEGRAM_VS_DISCORD.md`
- Test script `verify_telegram.py` for troubleshooting

### Authentication System
- Cookie-based authentication for TixPlus API
- Automatic cookie extraction utility (`extract_cookies.py`)
- Comprehensive authentication guides:
  - `AUTHENTICATION.md`
  - `get_cookies_guide.md`
  - `FINAL_COOKIE_GUIDE.md`

### Core Features
- Concurrent API monitoring (6 endpoints)
- Smart duplicate detection with state management
- Retry logic with exponential backoff
- Detailed logging with rotation
- AWS Lambda deployment support
- Discord webhook notifications (legacy support)

## Technical Details

### Dependencies
- Python 3.9+
- aiohttp - Async HTTP client
- PyYAML - Configuration management
- python-dateutil - Date/time utilities
- tenacity - Retry logic

### Architecture
- Modular design with separate components:
  - `api_client.py` - HTTP requests
  - `parser.py` - Response parsing
  - `notifier.py` - Telegram/Discord notifications
  - `state_manager.py` - Duplicate tracking
  - `logger.py` - Logging setup
  - `config.py` - Configuration management
  - `main.py` - Main orchestrator

### Performance
- Concurrent API fetching for efficiency
- Minimal memory footprint with state cleanup
- Configurable polling intervals
- Async/await for non-blocking operations

## Future Enhancements

Potential features for future releases:
- Web dashboard for monitoring status
- Email notification support
- Database backend for state management
- Multi-region deployment
- Advanced filtering options
- Price alert thresholds
- Historical data tracking

## Support

For issues, questions, or contributions:
- Check documentation in the project root
- Review troubleshooting sections in README.md
- Examine log files in `logs/` directory

## License

This project is for personal use. See project documentation for details.
