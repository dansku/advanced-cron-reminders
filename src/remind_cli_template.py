#!/usr/bin/env python3
"""
SQLite Reminder CLI Template
Command-line interface for managing reminders

Usage: 
    python3 remind_cli_template.py add "Task" +1w --priority high
    python3 remind_cli_template.py list
    python3 remind_cli_template.py status
"""

import sqlite3
import argparse
from datetime import datetime, date, timedelta
import sys
from pathlib import Path

class RemindCLI:
    def __init__(self, db_path):
        """Initialize CLI with database path."""
        self.db_path = db_path
        self.valid_priorities = ['critical', 'high', 'normal', 'low']
        self.valid_types = ['birthday', 'task', 'followup', 'custom']
    
    def parse_date(self, date_str):
        """Parse relative or absolute date strings."""
        if date_str.startswith('+'):
            # Relative date: +1w, +30d, +6m, +1y
            amount = int(date_str[1:-1])
            unit = date_str[-1].lower()
            
            today = date.today()
            if unit == 'd':
                return today + timedelta(days=amount)
            elif unit == 'w':
                return today + timedelta(weeks=amount)
            elif unit == 'm':
                return today + timedelta(days=amount * 30)  # Approximate
            elif unit == 'y':
                return today + timedelta(days=amount * 365)  # Approximate
            else:
                raise ValueError(f"Unknown time unit: {unit}")
        else:
            # Absolute date: 2026-04-15
            return datetime.strptime(date_str, '%Y-%m-%d').date()
    
    def add_reminder(self, args):
        """Add a new reminder."""
        try:
            target_date = self.parse_date(args.date)
        except ValueError as e:
            print(f"❌ Invalid date format: {e}")
            return
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Insert reminder
        cursor.execute("""
            INSERT INTO reminders (title, target_date, priority, advance_days, type, person_name, description)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            args.title,
            target_date,
            args.priority,
            args.advance_days,
            args.type,
            args.person,
            args.description
        ))
        
        reminder_id = cursor.lastrowid
        
        # Create notifications
        notifications_created = 0
        
        # Advance notification (if requested)
        if args.advance_days > 0:
            advance_date = target_date - timedelta(days=args.advance_days)
            advance_message = f"Advance reminder: {args.title} (due in {args.advance_days} days)"
            
            cursor.execute("""
                INSERT INTO notifications (reminder_id, notification_date, message_text)
                VALUES (?, ?, ?)
            """, (reminder_id, advance_date, advance_message))
            notifications_created += 1
        
        # Main notification (on target date)
        main_message = f"Reminder: {args.title}"
        cursor.execute("""
            INSERT INTO notifications (reminder_id, notification_date, message_text)
            VALUES (?, ?, ?)
        """, (reminder_id, target_date, main_message))
        notifications_created += 1
        
        conn.commit()
        conn.close()
        
        # Success message
        priority_emoji = {'critical': '🔴', 'high': '🟡', 'normal': '🔵', 'low': '⚪'}
        type_emoji = {'birthday': '🎂', 'task': '📋', 'followup': '📞', 'custom': '📝'}
        
        print(f"✅ Added reminder #{reminder_id}")
        print(f"📅 Target: {target_date}")
        if args.advance_days > 0:
            print(f"🔔 Advance warning: {args.advance_days} days")
        print(f"📨 Notifications: {notifications_created}")
        
        # Warning for soon reminders
        days_until = (target_date - date.today()).days
        if days_until <= 1:
            print("⚠️ This reminder will trigger soon - ensure your reminder engine is running!")
    
    def list_reminders(self, args):
        """List reminders."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Build query based on options
        if args.all:
            where_clause = ""
            params = []
        else:
            where_clause = "WHERE status = 'active'"
            params = []
        
        cursor.execute(f"""
            SELECT id, title, target_date, priority, type, person_name, description, status
            FROM reminders 
            {where_clause}
            ORDER BY target_date ASC
        """, params)
        
        reminders = cursor.fetchall()
        conn.close()
        
        if not reminders:
            print("📭 No reminders found")
            return
        
        print(f"📋 {'Active' if not args.all else 'All'} Reminders ({len(reminders)}):")
        print("-" * 60)
        
        today = date.today()
        
        for r in reminders:
            r_id, title, target_date, priority, r_type, person_name, description, status = r
            target_date = datetime.strptime(target_date, '%Y-%m-%d').date()
            
            # Calculate days until/past
            days_diff = (target_date - today).days
            if days_diff > 0:
                days_str = f"(+{days_diff} days)"
            elif days_diff == 0:
                days_str = "(TODAY)"
            else:
                days_str = f"({-days_diff} days ago)"
            
            # Emojis
            status_emoji = '🟢' if status == 'active' else '⚫'
            priority_emoji = {'critical': '🔴', 'high': '🟡', 'normal': '🔵', 'low': '⚪'}
            
            print(f"{status_emoji} #{r_id} {priority_emoji.get(priority, '⚪')} {title}")
            print(f"   📅 {target_date} {days_str}")
            if person_name:
                print(f"   👤 {person_name}")
            if description:
                print(f"   📝 {description}")
            print()
    
    def show_status(self):
        """Show system status and overview."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Count reminders by status
        cursor.execute("SELECT status, COUNT(*) FROM reminders GROUP BY status")
        status_counts = dict(cursor.fetchall())
        
        # Count notifications by status
        cursor.execute("SELECT delivery_status, COUNT(*) FROM notifications GROUP BY delivery_status")
        notif_counts = dict(cursor.fetchall())
        
        # Upcoming reminders (next 7 days)
        cursor.execute("""
            SELECT COUNT(*) FROM reminders 
            WHERE target_date BETWEEN date('now') AND date('now', '+7 days')
            AND status = 'active'
        """)
        upcoming = cursor.fetchone()[0]
        
        # Overdue reminders
        cursor.execute("""
            SELECT COUNT(*) FROM reminders 
            WHERE target_date < date('now') 
            AND status = 'active'
        """)
        overdue = cursor.fetchone()[0]
        
        conn.close()
        
        print("📊 **SQLite Reminder System Status**")
        print("=" * 40)
        print(f"📋 Active reminders: {status_counts.get('active', 0)}")
        print(f"✅ Completed: {status_counts.get('completed', 0)}")
        print(f"🗓️ Upcoming (7 days): {upcoming}")
        print(f"⚠️ Overdue: {overdue}")
        print()
        print("📨 **Notification Queue**")
        print(f"⏳ Pending: {notif_counts.get('pending', 0)}")
        print(f"✅ Sent: {notif_counts.get('sent', 0)}")
        print(f"❌ Failed: {notif_counts.get('failed', 0)}")
        print()
        
        if overdue > 0:
            print("⚠️ **Warning:** You have overdue reminders!")
        
        # Database info
        db_size = Path(self.db_path).stat().st_size / 1024  # KB
        print(f"💾 Database size: {db_size:.1f} KB")
    
    def mark_done(self, reminder_id):
        """Mark a reminder as completed."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("UPDATE reminders SET status = 'completed' WHERE id = ?", (reminder_id,))
        
        if cursor.rowcount > 0:
            print(f"✅ Marked reminder #{reminder_id} as completed")
        else:
            print(f"❌ Reminder #{reminder_id} not found")
        
        conn.commit()
        conn.close()
    
    def delete_reminder(self, reminder_id):
        """Delete a reminder and its notifications."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Delete notifications first (foreign key constraint)
        cursor.execute("DELETE FROM notifications WHERE reminder_id = ?", (reminder_id,))
        notif_deleted = cursor.rowcount
        
        # Delete reminder
        cursor.execute("DELETE FROM reminders WHERE id = ?", (reminder_id,))
        
        if cursor.rowcount > 0:
            print(f"🗑️ Deleted reminder #{reminder_id} and {notif_deleted} notifications")
        else:
            print(f"❌ Reminder #{reminder_id} not found")
        
        conn.commit()
        conn.close()

def main():
    """Main CLI function."""
    # Database path - customize for your setup
    db_path = Path.home() / 'clawd' / 'system' / 'system.db'
    
    # Check if database exists
    if not db_path.exists():
        print(f"❌ Database not found at {db_path}")
        print("Run the setup SQL script first to initialize the database.")
        return
    
    cli = RemindCLI(str(db_path))
    
    # Argument parser
    parser = argparse.ArgumentParser(description='SQLite Reminder System CLI')
    subparsers = parser.add_subparsers(dest='command', help='Commands')
    
    # Add command
    add_parser = subparsers.add_parser('add', help='Add a new reminder')
    add_parser.add_argument('title', help='Reminder title')
    add_parser.add_argument('date', help='Target date (+1w, +30d, 2026-04-15)')
    add_parser.add_argument('--priority', choices=['critical', 'high', 'normal', 'low'], 
                           default='normal', help='Priority level')
    add_parser.add_argument('--advance-days', type=int, default=0,
                           help='Days before target date to send advance warning')
    add_parser.add_argument('--type', choices=['birthday', 'task', 'followup', 'custom'],
                           default='task', help='Reminder type')
    add_parser.add_argument('--person', help='Person associated with this reminder')
    add_parser.add_argument('--description', help='Detailed description')
    
    # List command
    list_parser = subparsers.add_parser('list', help='List reminders')
    list_parser.add_argument('--all', action='store_true', help='Show all reminders (including completed)')
    
    # Status command
    subparsers.add_parser('status', help='Show system status')
    
    # Done command
    done_parser = subparsers.add_parser('done', help='Mark reminder as completed')
    done_parser.add_argument('id', type=int, help='Reminder ID')
    
    # Delete command
    delete_parser = subparsers.add_parser('delete', help='Delete reminder')
    delete_parser.add_argument('id', type=int, help='Reminder ID')
    
    # Parse arguments
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return
    
    # Execute commands
    try:
        if args.command == 'add':
            cli.add_reminder(args)
        elif args.command == 'list':
            cli.list_reminders(args)
        elif args.command == 'status':
            cli.show_status()
        elif args.command == 'done':
            cli.mark_done(args.id)
        elif args.command == 'delete':
            cli.delete_reminder(args.id)
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == '__main__':
    main()