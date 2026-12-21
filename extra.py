import ssl, socket, whois, requests, datetime, os
from urllib.parse import urlparse
GOOGLE_API_KEY = os.environ.get("GOOGLE_API_KEY", "")
def check_ssl_age(url):
    try:
        domain = urlparse(url).netloc.replace("www.","")
        ctx = ssl.create_default_context()
        with socket.create_connection((domain, 443), timeout=5) as sock:
            with ctx.wrap_socket(sock, server_hostname=domain) as ssock:
                cert = ssock.getpeercert()
                exp = datetime.datetime.strptime(cert['notAfter'], '%b %d %H:%M:%S %Y %Z')
                ssl_days = (exp - datetime.datetime.now()).days
                ssl_ok = ssl_days > 0
        w = whois.whois(domain)
        created = w.creation_date
        if isinstance(created, list):
            created = created[0]
        age_days = (datetime.datetime.now() - created).days if created else -1
        return ssl_ok, ssl_days, age_days, domain
    except Exception:
        return None, 0, -1, url
def check_google_safe(url):
    try:
        r = requests.post("https://safebrowsing.googleapis.com/v4/threatMatches:find?key=" + GOOGLE_API_KEY, json={"client": {"clientId": "baron-sky", "clientVersion": "1.0"}, "threatInfo": {"threatTypes": ["MALWARE","SOCIAL_ENGINEERING","UNWANTED_SOFTWARE"], "platformTypes": ["ANY_PLATFORM"], "threatEntryTypes": ["URL"], "threatEntries": [{"url": url}]}}, timeout=5)
        data = r.json()
        if "matches" in data:
            return "خطر! Google لقى: " + data['matches'][0]['threatType']
        return "نضيف عند Google"
    except Exception:
        return "Google ما رد"
