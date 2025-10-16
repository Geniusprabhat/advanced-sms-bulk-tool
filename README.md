# 🚀 Advanced SMS Bulk Tool v2.0

A comprehensive GUI-based SMS bulk sending tool supporting 8+ popular SMS providers including Twilio, ClickSend, Octopush, TextMagic, MessageBird, Nexmo/Vonage, Plivo, and more with advanced features like scheduling, templates, analytics, and modern UI themes.

## ✨ Features

### 🎨 **Modern UI & Themes**
- **5 Beautiful Themes**: Dark, Light, Neon, Professional, Gradient
- **Tabbed Interface**: Organized sections for better navigation
- **Modern Design**: Clean, professional interface with smooth animations
- **Responsive Layout**: Adapts to different screen sizes

### 📱 **SMS Functionality**
- **8+ SMS Provider Support**: Full integration with popular SMS APIs
  - **Twilio** - Popular cloud communications platform
  - **ClickSend** - Global SMS service with competitive rates
  - **Octopush** - French SMS provider with global reach
  - **TextMagic** - Reliable SMS service with good API
  - **MessageBird** - Cloud communications platform
  - **Nexmo/Vonage** - Vonage communications platform
  - **Plivo** - Cloud communications platform
  - **Bird.com** - European SMS provider with good delivery rates
- **Bulk SMS Sending**: Send SMS to unlimited recipients at once
- **SMS Scheduling**: Schedule messages for future delivery
- **Test SMS**: Send test messages before bulk sending
- **Real-time Status Tracking**: Monitor SMS delivery status in real-time

### 👥 **Contact Management**
- **Database Integration**: SQLite database for reliable data storage
- **Advanced Contact Management**: Add, edit, delete, and organize contacts
- **Contact Groups**: Organize contacts by categories
- **Search & Filter**: Find contacts quickly with search and filter options
- **CSV Import/Export**: Import and export contact lists
- **Duplicate Detection**: Automatic duplicate phone number detection

### 📝 **Template System**
- **Message Templates**: Create reusable message templates
- **Template Categories**: Organize templates by type (Marketing, Notification, etc.)
- **Template Management**: Save, edit, delete, and use templates
- **Quick Template Access**: Use templates with one click

### ⏰ **Scheduling & Automation**
- **SMS Scheduling**: Schedule messages for future delivery
- **Automatic Sending**: Background task automatically sends scheduled messages
- **Schedule Management**: View and manage all scheduled messages
- **Time Zone Support**: Schedule messages in different time zones

### 📊 **Analytics & Reporting**
- **Real-time Analytics**: Live statistics and performance metrics
- **Interactive Charts**: Beautiful charts showing delivery rates, costs, and performance
- **Provider Comparison**: Compare performance across different providers
- **Export Reports**: Export analytics data to PDF
- **Cost Analysis**: Track costs per provider and message

### 🔧 **Advanced Features**
- **Credential Management**: Secure storage of API credentials
- **Provider Comparison**: Compare features and requirements of all providers
- **Activity Logging**: Complete activity log for all operations
- **Progress Tracking**: Visual progress bar for bulk operations
- **Error Handling**: Comprehensive error handling and user feedback
- **Background Tasks**: Automatic scheduled message processing

## 🚀 Installation

### Prerequisites
- Python 3.7 or higher
- Windows, macOS, or Linux

### Quick Start
1. **Clone or Download** the project files
2. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```
3. **Run the Application**:
   ```bash
   python main.py
   ```

### Dependencies
- `requests>=2.28.0` - HTTP requests for API calls
- `matplotlib>=3.5.0` - Charts and analytics
- `pandas>=1.3.0` - Data processing
- `tkinter` - GUI framework (included with Python)

## Setup

1. Get your API credentials for any of the supported providers:

   **Twilio:**
   - Sign up at [Twilio](https://www.twilio.com/)
   - Get your Account SID and Auth Token from console

   **ClickSend:**
   - Sign up at [ClickSend](https://www.clicksend.com/)
   - Get your username and API key from dashboard

   **Octopush:**
   - Sign up at [Octopush](https://www.octopush.com/)
   - Get your user login and API key

   **TextMagic:**
   - Sign up at [TextMagic](https://www.textmagic.com/)
   - Get your username and API key

   **MessageBird:**
   - Sign up at [MessageBird](https://www.messagebird.com/)
   - Get your API key

   **Nexmo/Vonage:**
   - Sign up at [Vonage](https://www.vonage.com/)
   - Get your API key and API secret

   **Plivo:**
   - Sign up at [Plivo](https://www.plivo.com/)
   - Get your Auth ID and Auth Token

   **Bird.com:**
   - Sign up at [Bird.com](https://bird.com/)
   - Get your API key

2. Run the application:
   ```bash
   python main.py
   ```

## 📖 Usage Guide

### 🎨 **Getting Started**
1. **Launch the Application**: Run `python main.py`
2. **Choose Your Theme**: Select from 5 beautiful themes in the top toolbar
3. **Navigate Tabs**: Use the tabbed interface to access different features

### 📱 **SMS Sending**
1. **Configure Provider**:
   - Go to the "📱 SMS" tab
   - Select your SMS provider from the dropdown
   - Enter required credentials:
     - **Twilio**: Account SID + Auth Token
     - **ClickSend**: Username + API Key
     - **Octopush**: User Login + API Key
     - **TextMagic**: Username + API Key
     - **MessageBird**: API Key only
     - **Nexmo/Vonage**: API Key + API Secret
     - **Plivo**: Auth ID + Auth Token
     - **Bird.com**: API Key only
   - Click "Test Connection" to verify credentials
   - Save credentials for future use

2. **Compose & Send**:
   - Enter sender name (optional)
   - Type your message
   - Add recipients using:
     - Direct input (one per line)
     - CSV import
     - Saved contacts
     - Templates
   - Send test SMS or bulk SMS
   - Schedule for future delivery

### 👥 **Contact Management**
1. **Add Contacts**:
   - Go to "👥 Contacts" tab
   - Enter name, phone, and group
   - Click "Add Contact"
   - Contacts are saved to database automatically

2. **Manage Contacts**:
   - Search and filter contacts
   - Import/export CSV files
   - Organize by groups
   - Delete selected contacts

### 📝 **Template Management**
1. **Create Templates**:
   - Go to "📝 Templates" tab
   - Enter template name and content
   - Choose category (Marketing, Notification, etc.)
   - Save template

2. **Use Templates**:
   - Select template from list
   - Click "Use Template" to load into message
   - Edit or delete templates as needed

### ⏰ **Scheduling**
1. **Schedule SMS**:
   - Compose your message
   - Set date and time
   - Click "Schedule SMS"
   - View scheduled messages in "⏰ Scheduling" tab

2. **Manage Schedules**:
   - View all scheduled messages
   - Check status (pending, sent, failed)
   - Automatic sending at scheduled times

### 📊 **Analytics**
1. **View Analytics**:
   - Go to "📊 Analytics" tab
   - See real-time statistics
   - View interactive charts
   - Export reports to PDF

2. **Dashboard**:
   - Overview of all statistics
   - Quick access to key metrics
   - Visual performance indicators

### ⚙️ **Settings**
1. **General Settings**:
   - Change themes
   - Enable/disable notifications
   - Auto-save preferences

2. **Provider Settings**:
   - Set default provider
   - Configure rate limits
   - Manage credentials

### 📁 **CSV Format**
Your CSV file should have columns like:
```csv
name,phone,group
John Doe,+1234567890,Work
Jane Smith,+0987654321,Personal
```

Or just phone numbers:
```csv
phone
+1234567890
+0987654321
```

## Features in Detail

### Bulk SMS Sending
- Send to unlimited recipients
- Progress tracking with visual progress bar
- Automatic retry on failures
- Cost tracking per message

### Status Tracking
- Real-time delivery status updates
- Detailed history with timestamps
- Success/failure statistics
- Cost per message tracking

### Contact Management
- Add/edit/delete contacts
- Import from CSV
- Export contact lists
- Search and filter contacts

### Activity Logging
- Complete log of all operations
- Timestamp for each action
- Error logging and debugging info
- Export logs for analysis

## 📁 File Structure

```
clicksend/
├── main.py                    # Main application file
├── sms_providers.py          # SMS provider implementations
├── requirements.txt          # Python dependencies
├── README.md                # This documentation
├── sms_tool.db              # SQLite database (created automatically)
├── contacts.json            # Legacy contacts file (migrated to database)
├── provider_credentials.json # Saved API credentials
├── install.bat              # Windows installation script
└── run.bat                  # Windows run script
```

### Database Schema
The application uses SQLite database with the following tables:
- **contacts**: Store contact information
- **templates**: Store message templates
- **scheduled_messages**: Store scheduled SMS messages
- **analytics**: Store analytics data

## Provider Limits & Pricing

### Twilio
- Pay-per-message pricing
- Rate limits: 1 SMS per second by default
- Global coverage with competitive rates

### ClickSend
- Free accounts: Limited messages per month
- Paid accounts: 1,000+ to unlimited messages per month
- Global coverage with competitive rates

### Octopush
- Pay-per-message pricing
- Good rates for European destinations
- Global coverage available

### TextMagic
- Pay-per-message pricing
- Good rates for international SMS
- Reliable delivery rates

### MessageBird
- Pay-per-message pricing
- Global coverage
- Good API performance

### Nexmo/Vonage
- Pay-per-message pricing
- Global coverage
- Enterprise-grade reliability

### Plivo
- Pay-per-message pricing
- Global coverage
- Good developer experience

### Bird.com
- Rate limits based on your account type
- Good European coverage
- Competitive rates

**Note**: All providers have different rate limits and pricing. Check your specific provider's documentation for exact limits. The tool handles API errors gracefully for all providers.

## 🔧 Troubleshooting

### Common Issues

1. **Connection Failed**: 
   - Verify your credentials for the selected provider
   - Check if your account has sufficient credits
   - Ensure your API keys are correct and active
   - Test connection before sending messages

2. **SMS Not Delivered**: 
   - Check phone number format (include country code)
   - Verify the destination country is supported by your provider
   - Check if your sender ID is approved (if required)
   - Review delivery status in analytics

3. **Database Errors**: 
   - Ensure you have write permissions in the application directory
   - Check if `sms_tool.db` file is not corrupted
   - Restart the application if database locks occur

4. **CSV Import Error**: 
   - Ensure CSV has proper format with phone column
   - Check for empty rows or invalid phone numbers
   - Use UTF-8 encoding for CSV files

5. **Theme Issues**: 
   - Restart the application if theme doesn't apply correctly
   - Check if all required fonts are installed

6. **Scheduling Issues**: 
   - Ensure system time is correct
   - Check if application is running for scheduled messages
   - Verify date/time format (YYYY-MM-DD HH:MM)

7. **Rate Limiting**: 
   - Some providers have rate limits
   - Try sending smaller batches
   - Check your provider's rate limit documentation
   - Use the rate limiting feature in settings

### Error Messages

- Check the console output for detailed error information
- Verify your account has sufficient credits for your chosen provider
- Ensure phone numbers are in international format (+countrycode)
- Check provider-specific error codes in their documentation
- Use the Help dialog (❓ Help button) for quick assistance

### Performance Tips

- Use contact groups for better organization
- Create templates for frequently used messages
- Schedule messages during off-peak hours
- Monitor analytics to optimize delivery rates
- Keep the application updated

## 🆘 Support

### Application Support
- **Built-in Help**: Use the ❓ Help button in the application
- **Documentation**: This README file contains comprehensive guides
- **Error Logs**: Check console output for detailed error information

### Provider Support
For API issues, refer to provider documentation:
- **Twilio**: [API Documentation](https://www.twilio.com/docs/sms) | [Support](https://support.twilio.com/)
- **ClickSend**: [API Documentation](https://developers.clicksend.com/) | [Support](https://www.clicksend.com/support)
- **Octopush**: [API Documentation](https://www.octopush.com/api-documentation) | [Support](https://www.octopush.com/support)
- **TextMagic**: [API Documentation](https://www.textmagic.com/docs/api/) | [Support](https://www.textmagic.com/support)
- **MessageBird**: [API Documentation](https://developers.messagebird.com/) | [Support](https://support.messagebird.com/)
- **Nexmo/Vonage**: [API Documentation](https://developer.vonage.com/messaging/sms/overview) | [Support](https://support.vonage.com/)
- **Plivo**: [API Documentation](https://www.plivo.com/docs/sms/) | [Support](https://support.plivo.com/)
- **Bird.com**: [API Documentation](https://bird.com/docs) | [Support](https://bird.com/support)

### Getting Help
1. **Check the Help Dialog**: Click the ❓ Help button in the application
2. **Review Documentation**: Read this README thoroughly
3. **Check Console Output**: Look for error messages in the terminal
4. **Verify Credentials**: Ensure your API credentials are correct
5. **Test Connection**: Use the "Test Connection" button before sending

## 📄 License

This tool is provided as-is for educational and commercial use.

## 🎉 What's New in v2.0

### ✨ Major Updates
- **5 Beautiful Themes**: Dark, Light, Neon, Professional, Gradient
- **Modern Tabbed Interface**: Organized sections for better navigation
- **Database Integration**: SQLite database for reliable data storage
- **SMS Scheduling**: Schedule messages for future delivery
- **Template System**: Create and manage message templates
- **Advanced Analytics**: Interactive charts and reports
- **Enhanced Contact Management**: Groups, search, and filtering
- **Background Tasks**: Automatic scheduled message processing
- **Export Features**: Export contacts and analytics reports
- **Improved Error Handling**: Better user feedback and error messages

### 🔧 Technical Improvements
- **Object-Oriented Design**: Better code organization
- **Threading**: Non-blocking operations
- **Error Handling**: Comprehensive error management
- **Data Persistence**: Reliable data storage
- **Performance**: Optimized for better speed
- **Compatibility**: Works on Windows, macOS, and Linux

---

**Developed by Genius** 🚀

*Advanced SMS Bulk Tool v2.0 - Professional SMS Management Solution*
