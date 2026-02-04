"""Debug script to see what the API is actually returning."""
import asyncio
import aiohttp
from src.config import Config


async def debug_request():
    """Make a test request and show the response."""
    config = Config("config.yaml")
    
    # Test the first endpoint
    url = config.api_endpoints[0]['url']
    headers = config.headers
    
    print("=" * 60)
    print("DEBUG: Testing API Request")
    print("=" * 60)
    print(f"\nURL: {url}\n")
    
    print("Headers being sent:")
    for key, value in headers.items():
        if key.lower() == 'cookie':
            # Show first 100 chars of cookie for security
            print(f"  {key}: {value[:100]}..." if len(value) > 100 else f"  {key}: {value}")
        else:
            print(f"  {key}: {value[:80]}..." if len(str(value)) > 80 else f"  {key}: {value}")
    
    print("\n" + "=" * 60)
    print("Making request...")
    print("=" * 60 + "\n")
    
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(url, headers=headers) as response:
                print(f"Status Code: {response.status}")
                print(f"Content-Type: {response.headers.get('Content-Type')}")
                print(f"\nResponse Headers:")
                for key, value in response.headers.items():
                    print(f"  {key}: {value}")
                
                # Get response text
                text = await response.text()
                
                print(f"\n" + "=" * 60)
                print("Response Body (first 500 chars):")
                print("=" * 60)
                print(text[:500])
                
                if len(text) > 500:
                    print("\n... (truncated)")
                
                # Check if it's HTML
                if text.strip().startswith('<'):
                    print("\n⚠️  WARNING: Response is HTML, not JSON!")
                    print("This usually means:")
                    print("  1. Missing or invalid cookies")
                    print("  2. Session expired")
                    print("  3. Being redirected to login/error page")
                    
                    # Try to find useful info in HTML
                    if 'login' in text.lower():
                        print("\n❌ Response contains 'login' - you need to authenticate")
                    if 'error' in text.lower():
                        print("\n❌ Response contains 'error' - check the HTML above")
                    if 'csrf' in text.lower() or 'token' in text.lower():
                        print("\n❌ Response mentions CSRF/token - check your x-xsrf-token")
                else:
                    print("\n✓ Response appears to be JSON!")
                    
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
    
    print("\n" + "=" * 60)
    print("Diagnosis:")
    print("=" * 60)
    
    if 'cookie' not in headers or not headers.get('cookie'):
        print("❌ PROBLEM: No cookie header configured!")
        print("   You need to add the 'cookie' header in config.yaml")
        print("   See AUTHENTICATION.md for instructions")
    elif len(headers.get('cookie', '')) < 100:
        print("⚠️  WARNING: Cookie header seems too short")
        print("   Make sure you copied the ENTIRE cookie string")
    else:
        print("✓ Cookie header is present and looks reasonable")
        print("  But it might be expired or invalid")
        print("  Try getting fresh cookies from your browser")


if __name__ == "__main__":
    asyncio.run(debug_request())
