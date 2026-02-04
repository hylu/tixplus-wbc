"""Extract cookies and headers from api*.txt files."""
import re
import sys


def extract_from_curl_command(file_path):
    """Extract cookies and headers from a curl command file."""
    print(f"Reading {file_path}...")
    
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Extract cookie line (after -b flag or -H 'cookie:' or -H 'Cookie:')
    cookie_match = re.search(r"-b\s+'([^']+)'", content)
    if not cookie_match:
        cookie_match = re.search(r'-b\s+"([^"]+)"', content)
    if not cookie_match:
        cookie_match = re.search(r"-H\s+'[Cc]ookie:\s*([^']+)'", content)
    if not cookie_match:
        cookie_match = re.search(r'-H\s+"[Cc]ookie:\s*([^"]+)"', content)
    
    # Extract x-xsrf-token header (case insensitive)
    xsrf_match = re.search(r"-H\s+'[Xx]-[Xx][Ss][Rr][Ff]-[Tt][Oo][Kk][Ee][Nn]:\s*([^']+)'", content)
    if not xsrf_match:
        xsrf_match = re.search(r'-H\s+"[Xx]-[Xx][Ss][Rr][Ff]-[Tt][Oo][Kk][Ee][Nn]:\s*([^"]+)"', content)
    
    # Extract x-inertia-version header (case insensitive)
    inertia_match = re.search(r"-H\s+'[Xx]-[Ii][Nn][Ee][Rr][Tt][Ii][Aa]-[Vv][Ee][Rr][Ss][Ii][Oo][Nn]:\s*([^']+)'", content)
    if not inertia_match:
        inertia_match = re.search(r'-H\s+"[Xx]-[Ii][Nn][Ee][Rr][Tt][Ii][Aa]-[Vv][Ee][Rr][Ss][Ii][Oo][Nn]:\s*([^"]+)"', content)
    
    cookie = cookie_match.group(1) if cookie_match else None
    xsrf_token = xsrf_match.group(1) if xsrf_match else None
    inertia_version = inertia_match.group(1) if inertia_match else None
    
    return cookie, xsrf_token, inertia_version


def main():
    """Extract cookies from all api files and show them."""
    print("=" * 80)
    print("Cookie Extractor for TixPlus API")
    print("=" * 80)
    print()
    
    # Try api_refresh.txt first (as mentioned in README), then fall back to api1-6.txt
    api_files = ["api_refresh.txt"] + [f"api{i}.txt" for i in range(1, 7)]
    
    found = False
    for api_file in api_files:
        try:
            cookie, xsrf_token, inertia_version = extract_from_curl_command(api_file)
            
            if cookie and xsrf_token:
                found = True
                print(f"✓ Found cookies in {api_file}")
                if inertia_version:
                    print(f"✓ Found x-inertia-version: {inertia_version}")
                else:
                    print("⚠️  Warning: x-inertia-version not found (using default)")
                print()
                print("=" * 80)
                print("Add these to your config.yaml under 'headers:'")
                print("=" * 80)
                print()
                print("headers:")
                print("  accept: \"text/html, application/xhtml+xml\"")
                print("  accept-language: \"zh-TW,zh;q=0.9,en-US;q=0.8,en;q=0.7\"")
                print("  content-type: \"application/json\"")
                print("  user-agent: \"Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/144.0.0.0 Safari/537.36\"")
                print("  referer: \"https://tradead.tixplus.jp/wbc2026\"")
                print(f"  x-xsrf-token: \"{xsrf_token}\"")
                print(f"  cookie: \"{cookie}\"")
                print("  x-inertia: \"true\"")
                if inertia_version:
                    print(f"  x-inertia-version: \"{inertia_version}\"")
                print("  x-requested-with: \"XMLHttpRequest\"")
                print()
                print("=" * 80)
                print()
                
                # Check if XSRF tokens match
                if f"XSRF-TOKEN={xsrf_token}" in cookie:
                    print("✓ XSRF tokens match - this is good!")
                else:
                    # Try to find XSRF-TOKEN in cookie
                    xsrf_in_cookie = re.search(r'XSRF-TOKEN=([^;]+)', cookie)
                    if xsrf_in_cookie:
                        cookie_xsrf = xsrf_in_cookie.group(1)
                        # URL decode for comparison
                        import urllib.parse
                        cookie_xsrf_decoded = urllib.parse.unquote(cookie_xsrf)
                        
                        if cookie_xsrf_decoded == xsrf_token or cookie_xsrf == xsrf_token:
                            print("✓ XSRF tokens match (after URL decoding) - this is good!")
                        else:
                            print("⚠️  WARNING: XSRF token in cookie doesn't match x-xsrf-token header")
                            print(f"   Cookie XSRF: {cookie_xsrf[:50]}...")
                            print(f"   Header XSRF: {xsrf_token[:50]}...")
                    else:
                        print("⚠️  WARNING: No XSRF-TOKEN found in cookie string")
                
                print()
                print("⚠️  IMPORTANT NOTES:")
                print("   1. These cookies might be EXPIRED (they're from when you created the api files)")
                print("   2. If they don't work, you'll need to get fresh cookies from your browser")
                print("   3. See AUTHENTICATION.md for instructions on getting fresh cookies")
                print()
                
                # Save to a file for easy copying
                output_file = "extracted_config.yaml"
                with open(output_file, 'w', encoding='utf-8') as f:
                    f.write("# Extracted headers from api files\n")
                    f.write("# Copy these to your config.yaml under 'headers:'\n\n")
                    f.write("headers:\n")
                    f.write("  accept: \"text/html, application/xhtml+xml\"\n")
                    f.write("  accept-language: \"zh-TW,zh;q=0.9,en-US;q=0.8,en;q=0.7\"\n")
                    f.write("  content-type: \"application/json\"\n")
                    f.write("  user-agent: \"Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/144.0.0.0 Safari/537.36\"\n")
                    f.write("  referer: \"https://tradead.tixplus.jp/wbc2026\"\n")
                    f.write(f"  x-xsrf-token: \"{xsrf_token}\"\n")
                    f.write(f"  cookie: \"{cookie}\"\n")
                    f.write("  x-inertia: \"true\"\n")
                    if inertia_version:
                        f.write(f"  x-inertia-version: \"{inertia_version}\"\n")
                    f.write("  x-requested-with: \"XMLHttpRequest\"\n")
                
                print(f"✓ Configuration saved to: {output_file}")
                print("  You can copy the headers section from this file to your config.yaml")
                print()
                
                break
                
        except FileNotFoundError:
            continue
        except Exception as e:
            print(f"Error reading {api_file}: {e}")
            continue
    
    if not found:
        print("❌ Could not find cookies in any api*.txt files")
        print()
        print("Please make sure:")
        print("  1. api_refresh.txt (or api1.txt through api6.txt) exists in the current directory")
        print("  2. The file contains a curl command with cookie headers")
        print("  3. The curl command includes x-xsrf-token header")
        print()
        print("How to create api_refresh.txt:")
        print("  1. Open Chrome DevTools (F12) on https://tradead.tixplus.jp/wbc2026")
        print("  2. Network tab → Refresh page → Click any /listings/ request")
        print("  3. Right-click → Copy → Copy as cURL (bash)")
        print("  4. Save the copied curl command to api_refresh.txt")
        print()
        print("See docs/AUTHENTICATION.md for detailed instructions")
        return 1
    
    return 0


if __name__ == "__main__":
    sys.exit(main())
