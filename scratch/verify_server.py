import urllib.request

def verify_endpoint(url, search_str):
    try:
        response = urllib.request.urlopen(url)
        html = response.read().decode('utf-8')
        print(f"URL: {url} -> Status Code: {response.status}")
        if search_str in html:
            print(f"  SUCCESS: Found '{search_str}' in the page.")
        else:
            print(f"  WARNING: Did not find '{search_str}' in the page.")
    except Exception as e:
        print(f"URL: {url} -> FAILED: {e}")

verify_endpoint("http://127.0.0.1:8000/", "AI Summarizer")
verify_endpoint("http://127.0.0.1:8000/app", "AI Summarizer")
