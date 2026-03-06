#
#
#
#
#

import zendriver as zd
import ipaddress

from fastapi.responses import Response
from fastapi import FastAPI, Header, HTTPException, Request

import settings

app = FastAPI()


def is_ip_allowed(client_ip: str) -> bool:
    """Check if the client IP is in the whitelist."""
    if not settings.WHITELIST_IPS:
        return True  # No whitelist means all IPs are allowed

    client_addr = ipaddress.ip_address(client_ip)
    whitelist = [item.strip() for item in settings.WHITELIST_IPS.split(",")]

    for allowed in whitelist:
        # Try to parse as a network (CIDR notation or single IP)
        if "/" in allowed:
            network = ipaddress.ip_network(allowed, strict=False)
            if client_addr in network:
                return True
        else:
            # Single IP address
            if client_addr == ipaddress.ip_address(allowed):
                return True

    return False


@app.middleware("http")
async def whitelist_middleware(request: Request, call_next):
    """Middleware to check IP whitelist."""
    client_ip = request.client.host

    if not is_ip_allowed(client_ip):
        return Response(
            status_code=401,
            content="Access forbidden: IP not whitelisted",
        )

    response = await call_next(request)
    return response


@app.middleware("http")
async def authentication_middleware(request: Request, call_next):
    """Middleware to check authentication token."""
    if settings.AUTHENTICATION_TOKEN:
        token = request.headers.get("x-simple-proxy-token")
        if not token or token != settings.AUTHENTICATION_TOKEN:
            return Response(status_code=401, content="Access forbidden: Unauthorized")

    response = await call_next(request)
    return response


@app.get("/proxy")
async def proxy(url: str):
    async with await zd.start(headless=True) as browser:
        page = await browser.get(url)
        await page.wait_for_ready_state("complete")
        content = await page.get_content()

    return Response(content=content, media_type="text/html")
