---
type: documentation
name: SQLite Reminder System - Complete Guide
category: infrastructure
status: active
priority: high
tags: [reminders, sqlite, automation, openclaw, notifications, cron]
created: 2026-04-01
updated: 2026-04-01
---

# 📊 **SQLite Reminder System - Complete Guide**

## 🏗️ **System Overview**

The SQLite reminder system is a **custom-built notification engine** that provides advanced scheduling capabilities beyond basic cron jobs. It combines intelligent reminder management with automated cron execution.

## 🧩 **System Components**

### **1. SQLite Database** 📁
- **Location:** `~/clawd/system/system.db`
- **Tables:** `reminders`, `notifications`, `people`, `debug_logs`
- **Purpose:** Persistent storage for all reminder data

### **2. Reminder Engine** ⚙️
- **Script:** `~/clawd/system/reminder_engine.py`
- **Runs:** Every 15 minutes via OpenClaw cron
- **Purpose:** Process due notifications and send messages

### **3. CLI Tool** 💻
- **Command:** `remind` (installed at `~/.local/bin/remind`)
- **Purpose:** User interface for managing reminders

### **4. OpenClaw Cron Integration** 🔗
- **Cron Job ID:** `[system-generated-uuid]`
- **Schedule:** Every 15 minutes (`*/15 * * * *`)
- **Delivery:** Uses OpenClaw's messaging system → Telegram

## 🔄 **Complete System Flow**

### **Step 1: Adding Reminders**
```bash
remind add "Call dentist" +2w --advance-days 3 --priority high
```

**What happens:**
1. CLI parses the command
2. Calculates target date (+2 weeks from today)
3. Creates advance notification (3 days before)
4. Stores in SQLite database
5. Shows confirmation

### **Step 2: Automated Cron Execution**
```
OpenClaw Cron Scheduler (every 15 min)
    ↓
Executes: python3 ~/clawd/system/reminder_engine.py
    ↓
Reminder Engine reads SQLite database
    ↓
Processes due notifications (by priority)
    ↓
Sends via OpenClaw messaging → Telegram
    ↓
Updates delivery status in database
```

### **Step 3: Notification Delivery**
```
Database → Reminder Engine → OpenClaw → Telegram → You
```

## 📋 **Database Schema**

### **Reminders Table**
```sql
- id: Unique identifier
- title: "Call dentist" 
- target_date: "2026-04-15"
- priority: "high"
- status: "active"
- advance_days: 3
- type: "task"
- person_name: Optional
```

### **Notifications Table**
```sql
- id: Unique identifier
- reminder_id: Links to reminder
- notification_date: When to send
- delivery_status: "pending/sent/failed"
- message_text: Full notification content
```

## 🎯 **Cron Job Configuration**

### **OpenClaw Cron Settings**
```json
{
  "id": "[system-generated-uuid]",
  "name": "SQLite Reminder Engine",
  "description": "Process SQLite reminders every 15 minutes",
  "schedule": {
    "kind": "cron",
    "expr": "*/15 * * * *"
  },
  "sessionTarget": "isolated",
  "wakeMode": "now",
  "payload": {
    "kind": "agentTurn",
    "message": "python3 ~/clawd/system/reminder_engine.py"
  },
  "delivery": {
    "mode": "none"
  },
  "enabled": true
}
```

### **Key Settings Explained**

- **`sessionTarget: isolated`** - Runs in separate session, doesn't clutter main chat
- **`wakeMode: now`** - Executes immediately when due
- **`delivery: none`** - No cron completion notifications (reminders handle their own delivery)
- **`*/15 * * * *`** - Every 15 minutes, 24/7 (96 executions per day)

## ⚙️ **Detailed Processing Flow**

### **Database Query Process**
```python
# Query for due notifications
SELECT * FROM notifications 
WHERE notification_date <= ? 
AND delivery_status = 'pending'
ORDER BY priority DESC, notification_date ASC
```

### **Priority Processing Order**
1. **Critical** (🔴) - Immediate delivery, highest importance
2. **High** (🟡) - Important notifications, don't miss
3. **Normal** (🔵) - Standard reminders
4. **Low** (⚪) - Nice-to-have alerts

### **Message Delivery Process**
```python
# For each due notification:
1. Generate notification message with context
2. Send via OpenClaw → Telegram  
3. Update delivery_status to 'sent'
4. Log delivery result for debugging
5. Handle failures with retry logic
```

### **Status Transitions**
- **Pending** → **Sent** (successful delivery)
- **Pending** → **Failed** (delivery error, will retry)
- **Sent** → **Delivered** (confirmation received)

## 🎯 **Key Features**

### **Advanced Scheduling**
- **Relative dates:** `+2w`, `+30d`, `+6m`
- **Absolute dates:** `2026-04-15`
- **Advance warnings:** Get notified days/weeks early

### **Priority System**
- **Critical:** 🔴 Immediate attention required
- **High:** 🟡 Important, don't miss
- **Normal:** 🔵 Standard reminders
- **Low:** ⚪ Nice to have

### **Smart Delivery Features**
- **Retry logic:** Failed deliveries are automatically retried
- **Status tracking:** Know exactly what was delivered
- **Deduplication:** No duplicate notifications
- **Priority ordering:** Important items delivered first

### **Rich Context & Metadata**
- **Person tracking:** Link reminders to specific people
- **Types:** Birthday, task, follow-up, custom categories
- **Descriptions:** Detailed context for each reminder
- **Advance warnings:** Multiple notifications per reminder

## 📅 **Execution Schedule**

### **Daily Execution Pattern**
```
00:00 - 00:15 - 00:30 - 00:45
01:00 - 01:15 - 01:30 - 01:45
...
23:00 - 23:15 - 23:30 - 23:45
```

**96 executions per day** = Maximum responsiveness within 15 minutes

### **Why 15-Minute Intervals?**
- **Balance:** Responsive but not resource-intensive
- **Battery friendly:** For mobile notifications  
- **Database efficiency:** Avoids lock conflicts with manual usage
- **User experience:** Timely notifications without being spammy

## 🛠️ **Usage Commands**

### **Adding Reminders**
```bash
# Birthday with advance warning
remind add "Mom's birthday" 2026-05-15 --type birthday --advance-days 7

# Important deadline with critical priority
remind add "Submit tax documents" 2026-04-30 --priority critical --advance-days 14

# Simple task reminder
remind add "Call plumber" +3d --priority normal

# Follow-up with specific person
remind add "Follow up with John about project" +1w --type followup --priority high

# Relative date examples
remind add "Review quarterly goals" +3m --advance-days 7
remind add "Annual medical checkup" +1y --advance-days 30
```

### **Managing Reminders**
```bash
# List upcoming reminders
remind list
remind list --upcoming

# List all reminders (including completed)
remind list --all

# Check system status and overview
remind status

# Mark reminder as completed
remind done [id]

# Delete unwanted reminder
remind delete [id]
```

## 🔍 **Monitoring & Diagnostics**

### **Cron Job Status**
```bash
# Check if cron job is running
openclaw cron list | grep -i sqlite

# View execution history
openclaw cron runs --id [system-generated-uuid]

# Manual execution for testing
openclaw cron run [system-generated-uuid]
```

### **Reminder Engine Diagnostics**
```bash
# Manual run for debugging
python3 ~/clawd/system/reminder_engine.py

# Check system logs
journalctl --user -u openclaw-gateway.service | grep -i reminder

# Check current reminders
remind status
remind list --all
```

### **Database Queries**
```bash
# Install SQLite CLI if needed
sudo apt install sqlite3

# Check active reminders
sqlite3 ~/clawd/system/system.db "SELECT * FROM reminders ORDER BY target_date;"

# Check pending notifications
sqlite3 ~/clawd/system/system.db "SELECT * FROM notifications WHERE delivery_status = 'pending';"

# Check failed deliveries
sqlite3 ~/clawd/system/system.db "SELECT * FROM notifications WHERE delivery_status = 'failed';"

# Database integrity check
sqlite3 ~/clawd/system/system.db "PRAGMA integrity_check;"
```

## 🛠️ **Troubleshooting Guide**

### **Issue 1: Database Lock Errors**
```
sqlite3.OperationalError: database is locked
```

**Cause:** Multiple processes accessing database simultaneously  
**Solution:** Normal behavior, retry logic handles this automatically  
**Prevention:** Avoid manual database access during cron execution

### **Issue 2: Notification Delivery Failures**
```
ERROR - telegram: Message delivery failed
```

**Cause:** Network issues, Telegram API limits, or gateway problems  
**Solution:** Automatic retry on next cron execution  
**Check:** Verify OpenClaw gateway is running

### **Issue 3: Cron Job Not Running**
**Symptoms:** No reminders being delivered despite due dates  
**Check:**
```bash
openclaw cron list | grep sqlite  # Should show enabled=true
systemctl --user status openclaw-gateway.service  # Should be active
```

### **Issue 4: Missing Notifications**
**Symptoms:** Reminders exist but notifications aren't created  
**Debug:**
```bash
remind list --all  # Check reminder status
sqlite3 ~/clawd/system/system.db "SELECT * FROM notifications;"
```

## 📊 **Performance & Scalability**

### **Current Performance Metrics**
- **Active Reminders:** 7
- **Database Size:** ~65KB
- **Execution Time:** < 1 second per run
- **Memory Usage:** < 10MB per execution
- **CPU Usage:** < 1% per execution

### **Scalability Limits**
- **Database Capacity:** 1000+ reminders efficiently supported
- **SQLite Performance:** Excellent for single-user workloads
- **Network Limits:** Telegram API rate limits (~30 messages/second)
- **Storage Growth:** ~1KB per reminder + notifications

## 💡 **Benefits vs Regular OpenClaw Cron**

| Feature | OpenClaw Cron | SQLite Reminders |
|---------|---------------|------------------|
| **Advance warnings** | ❌ | ✅ Multiple notifications per reminder |
| **Priority levels** | ❌ | ✅ Smart delivery ordering |
| **Status tracking** | ❌ | ✅ Delivery confirmation & retry |
| **Easy management** | ❌ Complex ID-based | ✅ Simple CLI interface |
| **Rich metadata** | ❌ Basic message only | ✅ People, types, descriptions |
| **Retry logic** | ❌ Fire and forget | ✅ Automatic failure handling |
| **Scalability** | ❌ One job per reminder | ✅ Unlimited reminders |
| **Data persistence** | ❌ Config-based only | ✅ Queryable database |

## 🔄 **Backup & Recovery**

### **Automatic Backups**
The SQLite database is included in:

1. **Daily Second Brain Backup (2 AM)**
   - Full `~/brain/` directory
   - Uploaded to Backblaze B2 cloud storage
   - 30-day retention policy

2. **OpenClaw System Backup**
   - Includes `~/clawd/system/` directory
   - Contains reminder engine and database

### **Manual Backup Commands**
```bash
# Create point-in-time backup
cp ~/clawd/system/system.db ~/clawd/system/system.db.backup-$(date +%Y%m%d)

# Export reminders to SQL format
sqlite3 ~/clawd/system/system.db ".dump" > reminders-backup-$(date +%Y%m%d).sql

# Restore from backup if needed
cp backup.db ~/clawd/system/system.db
```

## 🔧 **Maintenance Tasks**

### **Weekly Checks**
```bash
# 1. Verify cron job is active and running
openclaw cron list | grep -i sqlite

# 2. Check for any failed notifications
sqlite3 ~/clawd/system/system.db "SELECT * FROM notifications WHERE delivery_status = 'failed';"

# 3. Review system status and activity
remind status
```

### **Monthly Cleanup**
```bash
# Clean up old completed notifications (optional)
sqlite3 ~/clawd/system/system.db "DELETE FROM notifications WHERE delivery_status = 'delivered' AND notification_date < date('now', '-30 days');"

# Vacuum database to reclaim space
sqlite3 ~/clawd/system/system.db "VACUUM;"

# Check database size growth
ls -lah ~/clawd/system/system.db
```

## 🔄 **Migration From OpenClaw Cron**

### **Identifying Migration Candidates**
**Good for SQLite Migration:**
- User-facing reminders
- Tasks with deadlines
- Birthday notifications
- Follow-up reminders
- Anything needing advance warnings

**Keep in OpenClaw Cron:**
- System automation tasks
- Data synchronization
- Content generation
- Background monitoring

### **Migration Process**
```bash
# 1. Add equivalent SQLite reminder with enhanced features
remind add "Daily task review" +1d --advance-days 0 --priority normal --description "Review pending TaskWarrior tasks"

# 2. Test notification delivery
remind list --upcoming

# 3. Disable old OpenClaw cron job once confirmed working
openclaw cron disable [old-job-id]

# 4. Clean up obsolete cron entries
openclaw cron list  # Verify cleanup
```

## 🎯 **Perfect Use Cases**

### **Ideal For:**
- **Personal reminders** with advance warnings
- **Birthday tracking** with multiple notifications  
- **Deadline management** with priority levels
- **Follow-up tasks** with rich context and person tracking
- **Medical appointments** with advance scheduling
- **Financial deadlines** (taxes, payments, renewals)
- **Maintenance tasks** (car service, home repairs)
- **Relationship management** (keep in touch reminders)

### **Not Suitable For:**
- **System automation** (use OpenClaw cron instead)
- **Real-time monitoring** (use dedicated monitoring tools)
- **High-frequency tasks** (< 15 minute intervals)
- **External integrations** without OpenClaw access

## ⚡ **Optimization Tips**

### **Database Performance**
- SQLite is optimized for single-user access patterns
- 15-minute intervals prevent lock contention
- Automatic retry logic handles concurrent access gracefully

### **Notification Efficiency**  
- Priority ordering ensures important reminders are delivered first
- Batch processing minimizes database connections
- Delivery status tracking prevents duplicate notifications

### **System Resources**
- Minimal CPU usage (< 1% per execution)
- Low memory footprint (< 10MB)
- No persistent network usage except during notification delivery

---

## 🎯 **Summary**

The SQLite reminder system provides **reliable, intelligent, automated notification processing** with:

✅ **15-minute execution intervals** for responsive delivery  
✅ **Robust error handling** with automatic retries  
✅ **Priority-based processing** for important reminders first  
✅ **Comprehensive logging** and status tracking for troubleshooting  
✅ **Scalable architecture** for growing reminder needs  
✅ **Integrated backup** for data protection  
✅ **Rich metadata support** for context and organization  
✅ **Simple CLI interface** for easy management  

**This system transforms simple "fire and forget" cron jobs into an intelligent, trackable, and user-friendly reminder platform that scales with your needs!** 🚀

---

**Complete documentation for the SQLite Reminder System - automatically synced to all devices via Resilio Sync.**