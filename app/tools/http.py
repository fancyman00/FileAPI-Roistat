import aiohttp


async def make_request(url: str, method: str, **kwargs) -> tuple:
    async with aiohttp.ClientSession(trust_env=True) as session:
        async with session.request(method, url, **kwargs) as response:
            try:
                response_json = await response.json()
            except aiohttp.ContentTypeError:
                response_json = None
            return response, response_json


async def post_request(url: str, **kwargs) -> tuple:
    return await make_request(url, 'POST', **kwargs)


async def get_request(url: str, **kwargs) -> tuple:
    return await make_request(url, 'GET', **kwargs)


async def get_and_download_request(url: str, **kwargs) -> tuple:
    async with aiohttp.ClientSession() as session:
        async with session.get(url, **kwargs) as response:
            try:
                response_content = await response.read()
            except aiohttp.ClientError:
                response_content = None
            return response, response_content