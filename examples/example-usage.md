# 📝 **SQLite Reminder System - Usage Examples**

## 🎯 **Common Reminder Patterns**

### **Personal Tasks**
```bash
# Simple task with advance warning
remind add "Call doctor for annual checkup" +2w --priority high --advance-days 3

# Urgent deadline with multiple alerts  
remind add "Submit tax documents" 2026-04-15 --priority critical --advance-days 14 --description "Federal tax deadline - gather all documents"

# Recurring maintenance (manual recreation)
remind add "Change air filter" +3m --priority normal --advance-days 7 --description "HVAC maintenance every 3 months"
```

### **Birthday & Relationship Management**
```bash
# Birthday with advance warning
remind add "Mom's birthday" 2026-05-15 --type birthday --person "Mom" --advance-days 7 --description "Buy flowers and card"

# Anniversary with multiple alerts
remind add "Wedding anniversary" 2026-10-12 --type personal --person "Sarah" --advance-days 14 --priority high --description "Make dinner reservations"

# Keep in touch reminders
remind add "Check in with John" +1m --type followup --person "John Smith" --priority normal --description "Haven't talked in a while"
```

### **Work & Professional**
```bash
# Project deadlines
remind add "Finish quarterly report" 2026-04-30 --priority critical --advance-days 10 --description "Q1 financial summary for board meeting"

# Meeting preparation  
remind add "Prepare presentation slides" +1w --priority high --advance-days 2 --description "Client pitch meeting materials"

# Professional development
remind add "Renew certification" 2026-12-01 --priority normal --advance-days 30 --description "Project management certification expires"
```

### **Health & Medical**
```bash
# Medical appointments
remind add "Annual physical exam" +6m --priority high --advance-days 14 --description "Schedule with Dr. Smith"

# Medication refills
remind add "Refill prescription" +1m --priority high --advance-days 3 --description "Blood pressure medication"

# Health screening
remind add "Dental cleaning" +6m --priority normal --advance-days 7 --description "6-month checkup and cleaning"
```

### **Financial & Administrative**
```bash
# Bill payments
remind add "Credit card payment due" +1m --priority high --advance-days 5 --description "Avoid late fees"

# Insurance renewals
remind add "Auto insurance renewal" 2026-08-15 --priority normal --advance-days 21 --description "Shop for better rates"

# Tax planning
remind add "Gather tax documents" 2027-01-15 --priority high --advance-days 14 --description "Prepare for tax season"
```

## 🔄 **Management Workflow Examples**

### **Daily Review Routine**
```bash
# Morning routine - check what's coming up
remind status
remind list

# Process completed tasks
remind done 5    # Mark task #5 as complete
remind done 8    # Mark task #8 as complete

# Add new reminders as they come up
remind add "Follow up on email" +2d --priority normal
```

### **Weekly Planning Session**
```bash
# Review all active reminders
remind list --all

# Check system health
remind status

# Clean up completed tasks (they're marked done, not deleted)
# Add upcoming week's priorities
remind add "Prepare weekly report" +5d --priority normal --advance-days 1
```

### **Monthly Maintenance**
```bash
# Database cleanup (if needed)
sqlite3 ~/clawd/system/system.db "DELETE FROM notifications WHERE delivery_status = 'delivered' AND notification_date < date('now', '-30 days');"

# Backup database
cp ~/clawd/system/system.db ~/backups/reminders-backup-$(date +%Y%m%d).db

# Review failed notifications
sqlite3 ~/clawd/system/system.db "SELECT * FROM notifications WHERE delivery_status = 'failed';"
```

## 🎯 **Priority Level Guidelines**

### **Critical (🔴)** - Immediate Consequences
```bash
# Legal deadlines
remind add "Court appearance" 2026-04-20 --priority critical --advance-days 7

# Medical emergencies
remind add "Take medication" +12h --priority critical --advance-days 0

# Financial deadlines
remind add "IRS payment due" 2026-04-15 --priority critical --advance-days 10
```

### **High (🟡)** - Important, Don't Miss  
```bash
# Important meetings
remind add "Board meeting presentation" 2026-04-25 --priority high --advance-days 5

# Relationship important events
remind add "Dad's birthday" 2026-06-10 --priority high --advance-days 7

# Career opportunities
remind add "Job interview" 2026-04-18 --priority high --advance-days 2
```

### **Normal (🔵)** - Standard Tasks
```bash
# Regular appointments
remind add "Haircut appointment" +3w --priority normal --advance-days 1

# Routine maintenance
remind add "Car oil change" +3m --priority normal --advance-days 7

# Social events
remind add "Book club meeting" +1w --priority normal --advance-days 1
```

### **Low (⚪)** - Nice to Have
```bash
# Optional activities
remind add "Try new restaurant" +1w --priority low --advance-days 0

# Long-term goals
remind add "Update resume" +1m --priority low --advance-days 3

# Leisure activities
remind add "Call old friend" +2w --priority low --advance-days 0
```

## 📊 **Advanced Usage Patterns**

### **Project Management**
```bash
# Break down large projects into phases
remind add "Project kickoff meeting" +1w --priority high --advance-days 2 --description "Phase 1: Planning"
remind add "First milestone deadline" +3w --priority high --advance-days 5 --description "Phase 1: Complete planning docs"  
remind add "Mid-project review" +6w --priority normal --advance-days 3 --description "Phase 2: Progress assessment"
remind add "Final delivery" +10w --priority critical --advance-days 14 --description "Phase 3: Complete project"
```

### **Seasonal Reminders**
```bash
# Home maintenance by season
remind add "Winterize garden" 2026-10-15 --priority normal --advance-days 14 --description "Prepare plants for winter"
remind add "Spring garden prep" 2027-03-15 --priority normal --advance-days 7 --description "Plan and order seeds"

# Holiday preparation
remind add "Start holiday shopping" 2026-11-01 --priority normal --advance-days 7 --description "Avoid December rush"
remind add "Book holiday travel" 2026-09-01 --priority high --advance-days 14 --description "Better prices and availability"
```

### **Learning & Development**
```bash
# Course deadlines
remind add "Submit final project" 2026-05-15 --priority high --advance-days 14 --description "Online course completion"

# Skill practice
remind add "Practice Spanish" +1w --priority normal --advance-days 0 --description "30 minutes daily practice"

# Professional goals
remind add "Update LinkedIn profile" +1m --priority low --advance-days 3 --description "Add recent accomplishments"
```

## 🔍 **Troubleshooting Examples**

### **Check Failed Notifications**
```bash
# See what failed to deliver
sqlite3 ~/clawd/system/system.db "SELECT n.*, r.title FROM notifications n JOIN reminders r ON n.reminder_id = r.id WHERE n.delivery_status = 'failed';"

# Manually retry failed notification
python3 ~/clawd/system/reminder_engine.py
```

### **Debug Reminder Engine**
```bash
# Check recent logs
sqlite3 ~/clawd/system/system.db "SELECT * FROM debug_logs ORDER BY timestamp DESC LIMIT 10;"

# Verify cron job is running
openclaw cron list | grep -i sqlite

# Test messaging system
openclaw message send --channel telegram --message "Test notification system"
```

### **Database Maintenance**
```bash
# Check database integrity
sqlite3 ~/clawd/system/system.db "PRAGMA integrity_check;"

# Optimize database performance
sqlite3 ~/clawd/system/system.db "VACUUM;"

# View database statistics
sqlite3 ~/clawd/system/system.db ".stats on" ".schema"
```

These examples demonstrate the flexibility and power of the SQLite reminder system for managing complex notification needs beyond simple cron jobs! 🎯