# Contributing to SQLite Reminder System

Thank you for your interest in contributing to the SQLite Reminder System! 🎉

## 🤝 **How to Contribute**

### **Bug Reports**
- Use GitHub Issues to report bugs
- Include your operating system and Python version
- Provide steps to reproduce the issue
- Include error messages and log output

### **Feature Requests**
- Search existing issues first
- Describe the use case and benefits
- Consider implementation complexity
- Be open to discussion and feedback

### **Code Contributions**
1. **Fork** the repository
2. **Create** a feature branch (`git checkout -b feature/amazing-feature`)
3. **Test** your changes thoroughly
4. **Commit** with clear, descriptive messages
5. **Push** to your branch
6. **Open** a Pull Request

## 🧪 **Testing Guidelines**

### **Before Submitting PRs:**
- Test the database setup script
- Verify CLI commands work correctly
- Test notification delivery (mock or real)
- Check error handling and edge cases
- Run on multiple Python versions if possible

### **Test Data:**
- Use test databases, not production data
- Include sample data for testing features
- Test with various date formats and edge cases

## 📝 **Code Standards**

### **Python Style:**
- Follow PEP 8 guidelines
- Use meaningful variable names
- Add docstrings for functions and classes
- Include type hints where helpful
- Keep functions focused and small

### **SQL Style:**
- Use uppercase for SQL keywords
- Consistent indentation and formatting
- Include comments for complex queries
- Use meaningful table and column names

### **Documentation:**
- Update README if adding features
- Add examples for new functionality
- Keep installation guide current
- Include troubleshooting for common issues

## 🎯 **Priority Areas for Contributions**

### **High Priority:**
- Additional messaging platform integrations
- Recurring reminder support
- Web interface for management
- Mobile app companion
- Performance optimizations

### **Medium Priority:**
- Reminder templates and categories
- Import/export functionality
- Advanced scheduling options
- Calendar integrations
- Reminder dependency chains

### **Nice to Have:**
- Location-based reminders
- Voice interface integration
- Analytics and reporting
- Multi-user support
- Reminder sharing features

## 🔧 **Development Setup**

### **Prerequisites:**
- Python 3.7+
- SQLite 3
- Git

### **Local Development:**
```bash
# Clone your fork
git clone https://github.com/your-username/sqlite-reminder-system.git
cd sqlite-reminder-system

# Set up test database
sqlite3 test.db < sql/sqlite-reminder-system-setup.sql

# Test CLI
python3 src/remind_cli_template.py --help

# Test engine
python3 src/reminder_engine_template.py
```

### **Testing Changes:**
- Create test reminders with various priorities
- Test edge cases (past dates, invalid formats)
- Verify notification delivery works
- Check database integrity after operations

## 📋 **Pull Request Checklist**

- [ ] Code follows project style guidelines
- [ ] Changes have been tested locally
- [ ] Documentation updated if needed
- [ ] No sensitive data in commits
- [ ] Commit messages are clear and descriptive
- [ ] PR description explains the changes

## 🏷️ **Issue Labels**

- **bug** - Something isn't working
- **enhancement** - New feature or improvement
- **documentation** - Documentation needs update
- **good first issue** - Good for newcomers
- **help wanted** - Extra attention needed
- **question** - Further information requested

## 💬 **Questions?**

- Open an issue for general questions
- Check existing documentation first
- Be patient and respectful
- Provide context and details

## 🎉 **Recognition**

Contributors will be recognized in:
- README contributors section
- Release notes for significant contributions
- Special thanks for major features

---

**Happy coding! Let's build something amazing together!** 🚀