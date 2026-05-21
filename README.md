# 🛡️ AppGuard - Advanced Privacy Analyzer

AppGuard is a premium, locally-hosted web application designed for security researchers and privacy-conscious users. It performs deep analysis of Android application permissions and scrutinizes privacy policies to provide a comprehensive **Privacy Risk Score**.

AppGuard goes beyond simple permission listing by visually categorizing threats and parsing complex legal policies into 5 plain-English bullet points.

## ✨ Features

- **Dual Input Modes**: Search for any app on the Google Play Store (e.g., "WhatsApp") or directly upload an `.apk` file for offline analysis.
- **Permission Forensics**: Extracts Android permissions and categorizes them by threat level:
  - 🔴 **Red (Dangerous)**: Microphones, Contacts, SMS, Fine Location.
  - 🟡 **Yellow (Moderate)**: Storage, Bluetooth, Network state.
  - 🟢 **Green (Safe)**: Basic Internet, Vibration.
- **Privacy Policy Intelligence**: Automatically fetches privacy policies from the Play Store and uses keyword heuristics to detect data selling, third-party sharing, and vague legal language.
- **Visual Risk Meter**: A sleek, animated Risk Score meter (0-100) providing a clear verdict ("Safe to install", "Exercise Caution", "Think twice!").
- **PDF Report Generation**: Downloadable, formatted PDF reports containing the full breakdown of your analysis for offline record-keeping.
- **Premium Glassmorphic UI**: A beautiful, modern dark theme featuring micro-animations, radar-sweep loading states, and dynamic FontAwesome iconography.

## 💻 Tech Stack

- **Backend**: Python 3, Flask, Werkzeug
- **Analysis Plugins**: `google-play-scraper` (Store data), `pyaxmlparser` (APK parsing), `BeautifulSoup4` (HTML scraping)
- **PDF Engine**: `reportlab`
- **Frontend**: Vanilla HTML/CSS/JS with FontAwesome & Google Fonts (Plus Jakarta Sans).

## 🚀 Installation

Ensure you have Python 3.8+ installed on your system.

1. **Clone the repository** (or download the source code):
   ```bash
   git clone https://github.com/YourUsername/AppGuard.git
   cd AppGuard
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```
   *(We recommend using a virtual environment like `venv` before installing).*

3. **Start the application**:
   ```bash
   python app.py
   ```

4. **Open your browser** and navigate to:
   ```text
   http://127.0.0.1:5000/
   ```

## 📸 Usage

1. Open the dashboard.
2. Under the **"Search App"** tab, enter the name of a popular application (like `WhatsApp` or its package ID `com.whatsapp`).
3. Click **"Analyze Privacy Risk"**.
4. Alternatively, switch to the **"Upload APK"** tab and drop an `.apk` file directly into the browser.
5. Wait for the radar scanner to complete its analysis.
6. Review the Score, Policy intelligence, and Permission breakdown. Click "Download Report" to save a PDF copy!

## 🔒 Privacy Disclaimer
AppGuard processes files locally on your machine. Uploaded APKs are parsed in temporary memory and are deleted immediately after the scan completes. No data is sent to third-party tracking servers.

---
*Built with ❤️ for privacy and security.*
