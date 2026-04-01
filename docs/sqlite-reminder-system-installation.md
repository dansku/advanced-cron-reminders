---
type: documentation
name: SQLite Reminder System - Installation Guide
category: setup
status: active
priority: high
tags: [setup, installation, sqlite, reminders, openclaw]
created: 2026-04-01
updated: 2026-04-01
---

# 🚀 **SQLite Reminder System - Installation Guide**

This guide provides complete step-by-step instructions for implementing the SQLite Reminder System from scratch.

## 📋 **Prerequisites**

### **Required Software**
- **Python 3.7+** with sqlite3 (built-in)
- **SQLite 3** command-line tool
- **OpenClaw** (or alternative messaging system)

### **System Requirements**
- Linux/macOS/Windows with Python support
- 50MB disk space (grows with reminder data)
- Cron or task scheduler access

### **Check Prerequisites**
```bash
# Verify Python version
python3 --version

# Check SQLite availability
sqlite3 --version

# Verify OpenClaw (if using)
openclaw --version
```

## 📁 **Step 1: Directory Setup**

### **Create Directory Structure**
```bash
# Create main system directory
mkdir -p ~/clawd/system
cd ~/clawd/system

# Create CLI installation directory
mkdir -p ~/.local/bin

# Make CLI directory executable (if needed)
chmod +x ~/.local/bin
```

### **Download Template Files**
Copy these files from the documentation package:
- `sqlite-reminder-system-setup.sql` → `~/clawd/system/schema.sql`
- `reminder_engine_template.py` → `~/clawd/system/reminder_engine.py`
- `remind_cli_template.py` → `~/.local/bin/remind`

```bash
# Make scripts executable
chmod +x ~/clawd/system/reminder_engine.py
chmod +x ~/.local/bin/remind
```

## 🗄️ **Step 2: Database Initialization**

### **Create Database**
```bash
cd ~/clawd/system

# Initialize database with schema
sqlite3 system.db < schema.sql

# Verify tables were created
sqlite3 system.db ".tables"
# Should show: reminders, notifications, people, debug_logs, etc.

# Check sample data
sqlite3 system.db "SELECT * FROM reminders;"
```

### **Database Permissions**
```bash
# Set proper permissions
chmod 644 system.db
chown $USER:$USER system.db
```

## ⚙️ **Step 3: Configure Reminder Engine**

### **Edit reminder_engine.py**
Open `~/clawd/system/reminder_engine.py` and customize:

```python
# 1. Update database path (if different)
db_path = Path.home() / 'clawd' / 'system' / 'system.db'

# 2. Configure messaging in send_notification() method
def send_notification(self, notification_text, priority='normal'):
    try:
        # OPTION A: OpenClaw integration
        cmd = [
            'openclaw', 'message', 'send',
            '--channel', 'telegram',  # your channel
            '--message', notification_text
        ]
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        return result.returncode == 0
        
        # OPTION B: Direct API call (example for Discord webhook)
        # import requests
        # webhook_url = "YOUR_DISCORD_WEBHOOK_URL"
        # data = {"content": notification_text}
        # response = requests.post(webhook_url, json=data)
        # return response.status_code == 200
        
        # OPTION C: Email notification
        # import smtplib
        # from email.mime.text import MIMEText
        # # Configure your email settings
        # return send_email(notification_text)
        
    except Exception as e:
        self.log_debug('ERROR', 'messenger', f"Exception: {e}")
        return False
```

### **Test Reminder Engine**
```bash
# Test manual execution
cd ~/clawd/system
python3 reminder_engine.py

# Should output:
# ✅ Reminder processing complete: 1 sent, 0 failed
```

## 💻 **Step 4: Configure CLI Tool**

### **Edit remind CLI**
Open `~/.local/bin/remind` and verify:

```python
# Update database path if needed
db_path = Path.home() / 'clawd' / 'system' / 'system.db'
```

### **Add to PATH** (if needed)
```bash
# Add to your shell profile (~/.bashrc, ~/.zshrc, etc.)
echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.bashrc
source ~/.bashrc

# Verify CLI is accessible
remind --help
```

### **Test CLI Commands**
```bash
# Check system status
remind status

# Add a test reminder
remind add "Test reminder" +1d --priority normal

# List reminders
remind list

# Mark as done
remind done 1
```

## 🔄 **Step 5: Cron Integration**

### **Option A: OpenClaw Cron** (Recommended)
```bash
# Add SQLite reminder engine to OpenClaw cron
openclaw cron add \
  --name "SQLite Reminder Engine" \
  --cron "*/15 * * * *" \
  --message "python3 ~/clawd/system/reminder_engine.py" \
  --session isolated \
  --no-deliver \
  --description "Process SQLite reminders every 15 minutes"

# Verify cron job
openclaw cron list | grep -i sqlite
```

### **Option B: System Cron**
```bash
# Edit crontab
crontab -e

# Add this line:
*/15 * * * * /usr/bin/python3 $HOME/clawd/system/reminder_engine.py >/dev/null 2>&1

# Verify cron job
crontab -l | grep reminder
```

### **Option C: Systemd Timer** (Linux)
```bash
# Create service file
cat > ~/.config/systemd/user/reminder-engine.service << EOF
[Unit]
Description=SQLite Reminder Engine
After=network.target

[Service]
Type=oneshot
ExecStart=/usr/bin/python3 %h/clawd/system/reminder_engine.py
WorkingDirectory=%h/clawd/system
EOF

# Create timer file
cat > ~/.config/systemd/user/reminder-engine.timer << EOF
[Unit]
Description=Run SQLite Reminder Engine every 15 minutes
Requires=reminder-engine.service

[Timer]
OnCalendar=*:0/15
Persistent=true

[Install]
WantedBy=timers.target
EOF

# Enable and start timer
systemctl --user daemon-reload
systemctl --user enable reminder-engine.timer
systemctl --user start reminder-engine.timer

# Check status
systemctl --user status reminder-engine.timer
```

## 🔧 **Step 6: Configuration & Customization**

### **Messaging Configuration**

**For OpenClaw Integration:**
```bash
# Ensure OpenClaw is configured for your messaging platform
openclaw config get channels

# Test messaging
openclaw message send --channel telegram --message "Test reminder system"
```

**For Custom Integrations:**
Edit the `send_notification()` method in `reminder_engine.py`:

```python
# Discord Webhook Example
import requests

def send_notification(self, notification_text, priority='normal'):
    webhook_url = "https://discord.com/api/webhooks/YOUR/WEBHOOK"
    data = {
        "content": notification_text,
        "username": "Reminder Bot"
    }
    response = requests.post(webhook_url, json=data)
    return response.status_code == 200

# Slack Webhook Example
def send_notification(self, notification_text, priority='normal'):
    webhook_url = "https://hooks.slack.com/services/YOUR/SLACK/WEBHOOK"
    data = {"text": notification_text}
    response = requests.post(webhook_url, json=data)
    return response.status_code == 200

# Email Example (requires additional setup)
def send_notification(self, notification_text, priority='normal'):
    import smtplib
    from email.mime.text import MIMEText
    
    msg = MIMEText(notification_text)
    msg['Subject'] = f'Reminder ({priority})'
    msg['From'] = 'your-email@example.com'
    msg['To'] = 'recipient@example.com'
    
    smtp = smtplib.SMTP('smtp.gmail.com', 587)
    smtp.starttls()
    smtp.login('your-email@example.com', 'your-password')
    smtp.send_message(msg)
    smtp.quit()
    return True
```

### **Priority Customization**
Edit priority handling in both files:

```python
# Custom priority levels
self.priority_order = {
    'urgent': 5,      # New highest priority
    'critical': 4,
    'high': 3,
    'normal': 2,
    'low': 1,
    'someday': 0      # New lowest priority
}

# Custom priority emojis
priority_emojis = {
    'urgent': '🚨',
    'critical': '🔴',
    'high': '🟡',
    'normal': '🔵',
    'low': '⚪',
    'someday': '⚫'
}
```

## ✅ **Step 7: Testing & Verification**

### **Complete System Test**
```bash
# 1. Add test reminders with different priorities
remind add "Critical test" +1d --priority critical --advance-days 1
remind add "Normal test" +2d --priority normal
remind add "Birthday test" +3d --type birthday --person "Test Person"

# 2. Check they were created
remind list

# 3. Verify notifications in database
sqlite3 ~/clawd/system/system.db "SELECT * FROM notifications WHERE delivery_status = 'pending';"

# 4. Run engine manually to test delivery
python3 ~/clawd/system/reminder_engine.py

# 5. Check delivery status
sqlite3 ~/clawd/system/system.db "SELECT delivery_status, COUNT(*) FROM notifications GROUP BY delivery_status;"

# 6. View system status
remind status
```

### **Verify Cron Execution**
```bash
# For OpenClaw cron
openclaw cron runs | grep -i reminder

# For system cron
grep reminder /var/log/cron  # or check your system's cron log

# For systemd timer
systemctl --user status reminder-engine.timer
journalctl --user -u reminder-engine.service
```

## 📚 **Step 8: Usage Examples**

### **Common Reminder Types**
```bash
# Personal tasks
remind add "Call doctor for checkup" +1w --priority high --advance-days 2

# Birthdays with advance warnings
remind add "Mom's birthday" 2026-05-15 --type birthday --person "Mom" --advance-days 7

# Work deadlines
remind add "Submit quarterly report" 2026-04-30 --priority critical --advance-days 14 --description "Q1 financial report due to finance team"

# Maintenance reminders
remind add "Car oil change" +3m --priority normal --advance-days 7 --description "Every 3 months or 5000 miles"

# Follow-ups
remind add "Follow up with John about project status" +1w --type followup --person "John" --priority high
```

### **Management Commands**
```bash
# List upcoming reminders
remind list

# Show system overview
remind status

# Complete a task
remind done 5

# Remove unwanted reminder
remind delete 3

# View all reminders (including completed)
remind list --all
```

## 🛡️ **Step 9: Backup Setup**

### **Database Backup Script**
```bash
#!/bin/bash
# backup-reminders.sh

BACKUP_DIR="$HOME/backups/reminders"
DB_PATH="$HOME/clawd/system/system.db"
DATE=$(date +%Y%m%d-%H%M%S)

mkdir -p "$BACKUP_DIR"
cp "$DB_PATH" "$BACKUP_DIR/reminders-backup-$DATE.db"

# Keep only last 30 backups
ls -t "$BACKUP_DIR"/reminders-backup-*.db | tail -n +31 | xargs rm -f

echo "Backup created: reminders-backup-$DATE.db"
```

### **Add to Cron**
```bash
# Daily backup at 2 AM
echo "0 2 * * * $HOME/backup-reminders.sh" >> /tmp/cron-backup
crontab /tmp/cron-backup
```

## 🔍 **Troubleshooting**

### **Common Issues**

**1. Database Permission Errors**
```bash
chmod 644 ~/clawd/system/system.db
chown $USER:$USER ~/clawd/system/system.db
```

**2. CLI Command Not Found**
```bash
# Check PATH
echo $PATH | grep -o "$HOME/.local/bin"

# Add to PATH if missing
echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.bashrc
```

**3. Notification Delivery Failures**
```bash
# Check logs
sqlite3 ~/clawd/system/system.db "SELECT * FROM debug_logs ORDER BY timestamp DESC LIMIT 10;"

# Test messaging system independently
openclaw message send --channel telegram --message "Test"
```

**4. Cron Job Not Running**
```bash
# OpenClaw: Check gateway status
systemctl --user status openclaw-gateway.service

# System cron: Check service
systemctl status cron  # or crond on some systems

# Systemd timer: Check timer status
systemctl --user list-timers | grep reminder
```

## 📊 **Monitoring & Maintenance**

### **Weekly Health Check**
```bash
#!/bin/bash
# reminder-health-check.sh

echo "🔍 SQLite Reminder System Health Check"
echo "======================================"

# System status
remind status

# Recent logs
echo -e "\n📝 Recent Activity:"
sqlite3 ~/clawd/system/system.db "SELECT timestamp, level, component, message FROM debug_logs WHERE timestamp > datetime('now', '-7 days') ORDER BY timestamp DESC LIMIT 10;"

# Failed notifications
echo -e "\n❌ Failed Notifications:"
sqlite3 ~/clawd/system/system.db "SELECT COUNT(*) FROM notifications WHERE delivery_status = 'failed';"

# Database size
echo -e "\n💾 Database Size:"
ls -lah ~/clawd/system/system.db
```

## 🎯 **Next Steps**

### **Enhancements You Can Add**

1. **Web Interface**: Create a simple web UI for managing reminders
2. **Mobile App**: Build a companion app for on-the-go management
3. **Advanced Scheduling**: Add support for recurring reminders
4. **Categories**: Implement reminder categories and filtering
5. **Templates**: Pre-defined reminder templates for common tasks
6. **Integrations**: Connect with calendar systems, task managers, etc.
7. **Analytics**: Track completion rates and reminder effectiveness

### **Advanced Features**
```python
# Recurring reminders (extend CLI)
remind add "Weekly team meeting" +1w --recurring weekly --count 52

# Location-based reminders
remind add "Buy groceries" +1d --location "Near Supermarket"

# Dependency chains
remind add "Send invoice" +1d --depends-on 15  # Wait for reminder #15 to complete
```

---

## ✅ **Installation Complete!**

You now have a fully functional SQLite Reminder System with:

🎯 **Core Features:**
- Intelligent priority-based notifications
- Advance warning system
- Comprehensive CLI interface
- Automated cron execution
- Delivery status tracking

🔧 **Customizable:**
- Multiple messaging platforms
- Priority levels and types
- Notification timing
- Database schema

🛡️ **Reliable:**
- Error handling and retry logic
- Comprehensive logging
- Backup procedures
- Health monitoring

**Start adding reminders and never miss important tasks again!** 🚀

---

**Need help?** Check the troubleshooting section or review the main documentation for detailed usage examples.