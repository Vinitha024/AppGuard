import os
import re
import requests
from bs4 import BeautifulSoup
from google_play_scraper import app as play_scraper_app

try:
    from pyaxmlparser import APK
except ImportError:
    APK = None

# Permission Mapping
PERMISSION_MAP = {
    # RED - DANGEROUS
    "RECORD_AUDIO": {"category": "Red", "label": "Microphone", "desc": "Can record audio at any time.", "risk": 15},
    "READ_CONTACTS": {"category": "Red", "label": "Contacts", "desc": "Can read your contact list.", "risk": 15},
    "WRITE_CONTACTS": {"category": "Red", "label": "Contacts", "desc": "Can modify your contacts.", "risk": 10},
    "GET_ACCOUNTS": {"category": "Red", "label": "Contacts", "desc": "Can access device accounts.", "risk": 10},
    "READ_CALL_LOG": {"category": "Red", "label": "Call logs", "desc": "Can read call history.", "risk": 15},
    "WRITE_CALL_LOG": {"category": "Red", "label": "Call logs", "desc": "Can modify call history.", "risk": 10},
    "READ_SMS": {"category": "Red", "label": "SMS", "desc": "Can read text messages.", "risk": 15},
    "RECEIVE_SMS": {"category": "Red", "label": "SMS", "desc": "Can monitor incoming text messages.", "risk": 15},
    "SEND_SMS": {"category": "Red", "label": "SMS", "desc": "Can send text messages, costing you money.", "risk": 15},
    "ACCESS_FINE_LOCATION": {"category": "Red", "label": "Fine location", "desc": "Can track your exact GPS location.", "risk": 20},
    "ACCESS_COARSE_LOCATION": {"category": "Red", "label": "Location", "desc": "Can track your approximate location.", "risk": 10},
    "CAMERA": {"category": "Red", "label": "Camera", "desc": "Can take photos and record video.", "risk": 20},
    "SYSTEM_ALERT_WINDOW": {"category": "Red", "label": "Overlay", "desc": "Can draw over other apps (often used by malware).", "risk": 20},

    # YELLOW - MODERATE
    "BLUETOOTH": {"category": "Yellow", "label": "Bluetooth", "desc": "Can connect to paired bluetooth devices.", "risk": 5},
    "BLUETOOTH_ADMIN": {"category": "Yellow", "label": "Bluetooth", "desc": "Can discover and pair bluetooth devices.", "risk": 5},
    "BLUETOOTH_CONNECT": {"category": "Yellow", "label": "Bluetooth", "desc": "Can connect to bluetooth devices.", "risk": 5},
    "BLUETOOTH_SCAN": {"category": "Yellow", "label": "Bluetooth", "desc": "Can scan for bluetooth devices.", "risk": 5},
    "ACCESS_NETWORK_STATE": {"category": "Yellow", "label": "Network state", "desc": "Can view network connections.", "risk": 2},
    "ACCESS_WIFI_STATE": {"category": "Yellow", "label": "Network state", "desc": "Can view Wi-Fi connections.", "risk": 2},
    "READ_EXTERNAL_STORAGE": {"category": "Yellow", "label": "Storage", "desc": "Can read files on the device.", "risk": 8},
    "WRITE_EXTERNAL_STORAGE": {"category": "Yellow", "label": "Storage", "desc": "Can modify or delete files.", "risk": 8},
    "MANAGE_EXTERNAL_STORAGE": {"category": "Yellow", "label": "Storage", "desc": "Has full access to all files on the device.", "risk": 10},

    # GREEN - SAFE
    "INTERNET": {"category": "Green", "label": "Basic internet", "desc": "Can access the internet.", "risk": 0},
    "VIBRATE": {"category": "Green", "label": "Vibration", "desc": "Can control the vibrator.", "risk": 0},
    "WAKE_LOCK": {"category": "Green", "label": "Wake Lock", "desc": "Prevents phone from sleeping.", "risk": 0},
    "RECEIVE_BOOT_COMPLETED": {"category": "Green", "label": "Startup", "desc": "Runs at startup.", "risk": 1},
}

def analyze_permissions(permissions_list):
    results = []
    score = 100
    seen_labels = set()

    for perm in permissions_list:
        # Normalize permission name (e.g., android.permission.CAMERA -> CAMERA)
        perm_name = perm.split('.')[-1].upper()
        
        info = PERMISSION_MAP.get(perm_name)
        if not info:
            # Default to green if unknown, or maybe grey
            info = {"category": "Green", "label": perm_name.capitalize(), "desc": "App-specific or standard permission.", "risk": 0}

        if info["label"] not in seen_labels:
            results.append({
                "name": perm_name,
                "category": info["category"],
                "label": info["label"],
                "desc": info["desc"]
            })
            seen_labels.add(info["label"])
            score -= info["risk"]

    score = max(0, min(100, score))
    
    verdict = "Safe to install"
    if score < 50:
        verdict = "Think twice! High Risk"
    elif score < 80:
        verdict = "Exercise Caution"

    # Sort results: Red -> Yellow -> Green
    cat_order = {"Red": 0, "Yellow": 1, "Green": 2}
    results.sort(key=lambda x: cat_order.get(x["category"], 3))

    return {"score": score, "permissions": results, "verdict": verdict}


def fetch_policy_summary(url):
    if not url:
        return {"summary": ["No privacy policy URL provided by the developer."], "sells_data": False, "vague": True}

    try:
        headers = {'User-Agent': 'Mozilla/5.0'}
        response = requests.get(url, headers=headers, timeout=10)
        text = BeautifulSoup(response.text, 'html.parser').get_text(separator=' ', strip=True)
        
        text_lower = text.lower()
        
        sells_data = False
        vague = False
        bullets = []

        # Heuristic 1: Data selling
        if re.search(r'\bsell\b|\bselling\b|\bsold\b.*third part', text_lower):
            bullets.append("WARNING: Policy mentions selling data to third parties.")
            sells_data = True
        elif re.search(r'\bshare\b.*\bthird part', text_lower):
            bullets.append("Policy states they share data with third parties (could be for advertising or analytics).")
        else:
            bullets.append("Policy does not explicitly state they sell your data.")

        # Heuristic 2: Data collection
        if "collect" in text_lower:
            bullets.append("The app actively collects personal data or usage metrics.")
            
        # Heuristic 3: Deletion rights
        if re.search(r'\bdelete\b|\bremove\b|\berase\b', text_lower) and "account" in text_lower:
            bullets.append("You likely have the right to request deletion of your data/account.")
        else:
            bullets.append("No clear mention of how to delete your data.")

        # Heuristic 4: Vague/Outdated
        if len(text_lower) < 500:
            bullets.append("Policy is extremely short and vague.")
            vague = True
        if "2023" not in text_lower and "2024" not in text_lower and "2025" not in text_lower and "2026" not in text_lower:
            bullets.append("Policy might be outdated (no recent year mentioned).")
            vague = True

        # Heuristic 5: Tracking
        if "cookie" in text_lower or "tracking" in text_lower:
            bullets.append("App uses tracking technologies or cookies.")

        # Ensure exactly 5 bullets
        while len(bullets) < 5:
            bullets.append("Standard privacy terms apply.")
            
        return {
            "summary": bullets[:5],
            "sells_data": sells_data,
            "vague": vague,
            "url": url
        }
    except Exception as e:
        return {
            "summary": [f"Could not fetch or parse the privacy policy (Error: {str(e)}).", "We cannot determine if data is sold.", "The policy is effectively unreadable.", "Proceed with caution.", "Always verify policies manually."],
            "sells_data": False,
            "vague": True,
            "url": url
        }

def analyze_app_by_name(app_id_or_name):
    # If the user enters an app name like "WhatsApp", we'll try to find its package name
    # Using google-play-scraper search
    app_id = app_id_or_name
    
    # Simple check if it looks like a package name
    if "." not in app_id_or_name or " " in app_id_or_name:
        try:
            from google_play_scraper import search
            results = search(app_id_or_name, lang="en", country="us", n_hits=1)
            if results:
                app_id = results[0]['appId']
            else:
                return {"error": "App not found on the Play Store."}
        except Exception as e:
            return {"error": f"Error searching play store: {str(e)}"}

    try:
        details = play_scraper_app(app_id, lang='en', country='us')
        name = details.get('title', app_id)
        icon = details.get('icon', '')
        # Permissions might not be directly available in the detail fetch in some versions
        # We can extract from google_play_scraper permissions function
        from google_play_scraper import permissions
        perms = permissions(app_id, lang='en', country='us')
        
        # Scraper returns a dict of categories. Let's flatten to permission strings
        # Google Play scraper 'permissions' returns a dict where values are lists of dicts
        # e.g., {'Location': [{'permission': 'approximate location (network-based)'}, ...]}
        # Since these are english strings and not Android CONSTANTS, we will have to map them approximately
        # or use the raw names.
        
        # Actually, let's map the english text to our labels roughly
        raw_perms = []
        for cat, perm_list in perms.items():
            for p in perm_list:
                desc = p.get('permission', '').lower()
                if 'audio' in desc or 'record' in desc: raw_perms.append('RECORD_AUDIO')
                elif 'contacts' in desc: raw_perms.append('READ_CONTACTS')
                elif 'call' in desc: raw_perms.append('READ_CALL_LOG')
                elif 'sms' in desc: raw_perms.append('READ_SMS')
                elif 'precise location' in desc: raw_perms.append('ACCESS_FINE_LOCATION')
                elif 'approximate location' in desc: raw_perms.append('ACCESS_COARSE_LOCATION')
                elif 'camera' in desc or 'pictures' in desc: raw_perms.append('CAMERA')
                elif 'bluetooth' in desc: raw_perms.append('BLUETOOTH')
                elif 'network' in desc or 'wi-fi' in desc: raw_perms.append('ACCESS_NETWORK_STATE')
                elif 'storage' in desc or 'photos' in desc: raw_perms.append('READ_EXTERNAL_STORAGE')
                else: raw_perms.append('INTERNET') # default safe

        # If it couldn't fetch perms for some reason
        if not raw_perms:
            raw_perms = ['INTERNET', 'ACCESS_NETWORK_STATE']

        analysis = analyze_permissions(raw_perms)
        policy_url = details.get('privacyPolicy')
        policy_info = fetch_policy_summary(policy_url)

        return {
            "name": name,
            "icon": icon,
            "analysis": analysis,
            "policy": policy_info
        }
    except Exception as e:
        return {"error": f"Failed to fetch app details: {str(e)}"}

def analyze_apk(apk_path):
    if not APK:
        return {"error": "APK parsing library pyaxmlparser is not installed."}
    try:
        apk = APK(apk_path)
        name = apk.application
        if not name:
            name = apk.package
        permissions = apk.get_permissions()
        analysis = analyze_permissions(permissions)
        
        # For an uploaded APK, we don't automatically know the play store policy URL.
        # We could search Play store by package name to get the policy.
        policy_info = {"summary": ["Uploaded APK - Policy URL unknown.", "Cannot verify if data is sold.", "Manual verification needed."], "sells_data": False, "vague": True, "url": ""}
        
        try:
            details = play_scraper_app(apk.package, lang='en', country='us')
            policy_url = details.get('privacyPolicy')
            if policy_url:
                policy_info = fetch_policy_summary(policy_url)
        except:
            pass # Ignore if not on play store

        return {
            "name": name,
            "icon": "", # Could extract from APK but complex to serve locally without saving
            "analysis": analysis,
            "policy": policy_info
        }
    except Exception as e:
        return {"error": f"Failed to parse APK: {str(e)}"}
