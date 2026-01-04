#
#
#
#
#

import zendriver as zd

from fastapi.responses import Response
from fastapi import FastAPI, Header, HTTPException, Request

import settings

app = FastAPI()


@app.get("/proxy")
async def proxy(url: str, x_simple_proxy_token: str = Header(None)):
    # First, we check if we must require an authorization token
    if settings.AUTHENTICATION_TOKEN:
        # If we do, we check if the provided token matches the expected one
        if not x_simple_proxy_token or x_simple_proxy_token != settings.AUTHENTICATION_TOKEN:
            raise HTTPException(status_code=401, detail="Unauthorized")

    async with await zd.start(headless=True) as browser:
        page = await browser.get(url)
        await page.wait_for_ready_state("complete")
        content = await page.get_content()

    return Response(content=content, media_type="text/html")
