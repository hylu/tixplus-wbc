# Heartbeat Feature

## Overview

The heartbeat feature sends periodic "I'm alive" messages to your Telegram (or Discord) to confirm that the ticket monitor is still running. This is especially useful when running the monitor continuously in the background.

## Configuration

### Enable/Disable Heartbeat

Edit `config.yaml`:

```yaml
heartbeat:
  enabled: true          # Set to false to disable heartbeat
  interval: 1800         # Send heartbeat every N seconds (default: 1800 = 30 minutes)
```

### Default Settings

- **Enabled**: `true` (heartbeat is enabled by default)
- **Interval**: `1800` seconds (30 minutes)

## How It Works

1. **Startup Message**: When the monitor starts, it sends a startup notification that includes heartbeat information
2. **Periodic Heartbeats**: Every N seconds (as configured), the monitor sends a heartbeat message
3. **Uptime Tracking**: Each heartbeat shows how long the monitor has been running since the last heartbeat

## Heartbeat Message Format

### Startup Message
```
🚀 WBC Ticket Monitor started and running!
💚 Heartbeat: every 1800s
```

### Periodic Heartbeat
```
💚 Heartbeat: Monitor is running (uptime: 30 min)
🕐 2026-02-04 13:42:08
```

## Configuration Examples

### Example 1: Every 30 Minutes (Default)
```yaml
heartbeat:
  enabled: true
  interval: 1800  # 30 minutes
```

### Example 2: Every Hour
```yaml
heartbeat:
  enabled: true
  interval: 3600  # 60 minutes
```

### Example 3: Every 10 Minutes (More Frequent)
```yaml
heartbeat:
  enabled: true
  interval: 600   # 10 minutes
```

### Example 4: Disabled
```yaml
heartbeat:
  enabled: false
  interval: 1800  # Interval is ignored when disabled
```

## Timing Calculation

With the default settings:
- **Polling interval**: 5 seconds (how often to check for tickets)
- **Heartbeat interval**: 1800 seconds (30 minutes)
- **Ratio**: 1 heartbeat every 360 ticket checks

This means:
- The monitor checks for tickets every 5 seconds
- Every 360 checks (30 minutes), it sends a heartbeat
- You'll receive a heartbeat message every 30 minutes to confirm it's running

## Benefits

1. **Monitoring Confirmation**: Know that your monitor is still running
2. **Uptime Tracking**: See how long the monitor has been running
3. **Error Detection**: If you stop receiving heartbeats, you know something went wrong
4. **Peace of Mind**: Regular confirmation that the system is working

## Use Cases

### Use Case 1: Long-Running Monitor
If you're running the monitor for hours or days, heartbeats help you confirm it's still working without checking logs.

### Use Case 2: Remote Deployment
If the monitor is running on a remote server or cloud instance, heartbeats provide remote monitoring capability.

### Use Case 3: Debugging
If the monitor crashes or stops, the absence of heartbeats will alert you to the problem.

## Troubleshooting

### Heartbeat Not Sending

1. **Check Configuration**:
   ```bash
   # Verify heartbeat is enabled
   grep -A 2 "heartbeat:" config.yaml
   ```

2. **Check Telegram/Discord Setup**:
   - Ensure your Telegram bot token and chat ID are correct
   - Verify you've started a chat with your bot (send `/start`)

3. **Check Logs**:
   ```bash
   tail -f logs/ticket_monitor.log | grep -i heartbeat
   ```

### Heartbeat Too Frequent/Infrequent

Adjust the `interval` value in `config.yaml`:
- **Too frequent**: Increase the interval (e.g., 3600 for hourly)
- **Too infrequent**: Decrease the interval (e.g., 900 for 15 minutes)

## Technical Details

### Implementation

- Heartbeat timing is tracked using `datetime` objects
- The monitor checks if it's time to send a heartbeat before each ticket check
- Heartbeats are sent asynchronously and don't block ticket checking
- Failed heartbeats are logged but don't stop the monitor

### Performance Impact

- **Minimal**: Heartbeats add negligible overhead
- **Network**: One additional HTTP request per heartbeat interval
- **Processing**: Simple timestamp comparison on each iteration

## Lambda Deployment Note

The heartbeat feature is designed for continuously running monitors (local execution). When deployed to AWS Lambda with EventBridge scheduling:
- Lambda functions run on-demand, not continuously
- Heartbeat is not applicable in this mode
- EventBridge itself provides monitoring through CloudWatch metrics

## Date Added

February 4, 2026
