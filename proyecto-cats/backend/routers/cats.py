import asyncio
import httpx
from fastapi import APIRouter, Depends, HTTPException, Query, status

from backend import models, schemas
from backend.security import get_current_user

router = APIRouter(prefix="/cats", tags=["Gatos HTTP (http.cat)"])

HTTP_CAT_BASE = "https://http.cat"

# Catálogo de códigos HTTP soportados por http.cat para listado y búsqueda por texto
HTTP_CAT_CODES: dict[int, str] = {
    100: "Continue",
    101: "Switching Protocols",
    102: "Processing",
    103: "Early Hints",
    200: "OK",
    201: "Created",
    202: "Accepted",
    203: "Non-Authoritative Information",
    204: "No Content",
    205: "Reset Content",
    206: "Partial Content",
    207: "Multi-Status",
    208: "Already Reported",
    214: "Transformation Applied",
    226: "IM Used",
    300: "Multiple Choices",
    301: "Moved Permanently",
    302: "Found",
    303: "See Other",
    304: "Not Modified",
    305: "Use Proxy",
    307: "Temporary Redirect",
    308: "Permanent Redirect",
    400: "Bad Request",
    401: "Unauthorized",
    402: "Payment Required",
    403: "Forbidden",
    404: "Not Found",
    405: "Method Not Allowed",
    406: "Not Acceptable",
    407: "Proxy Authentication Required",
    408: "Request Timeout",
    409: "Conflict",
    410: "Gone",
    411: "Length Required",
    412: "Precondition Failed",
    413: "Payload Too Large",
    414: "Request-URI Too Long",
    415: "Unsupported Media Type",
    416: "Request Range Not Satisfiable",
    417: "Expectation Failed",
    418: "I'm a teapot",
    420: "Enhance Your Calm",
    421: "Misdirected Request",
    422: "Unprocessable Entity",
    423: "Locked",
    424: "Failed Dependency",
    425: "Too Early",
    426: "Upgrade Required",
    428: "Precondition Required",
    429: "Too Many Requests",
    431: "Request Header Fields Too Large",
    444: "No Response",
    450: "Blocked by Windows Parental Controls",
    451: "Unavailable For Legal Reasons",
    495: "SSL Certificate Error",
    496: "SSL Certificate Required",
    497: "HTTP Request Sent to HTTPS Port",
    498: "Token expired/invalid",
    499: "Client Closed Request",
    500: "Internal Server Error",
    501: "Not Implemented",
    502: "Bad Gateway",
    503: "Service Unavailable",
    504: "Gateway Timeout",
    505: "HTTP Version Not Supported",
    506: "Variant Also Negotiates",
    507: "Insufficient Storage",
    508: "Loop Detected",
    509: "Bandwidth Limit Exceeded",
    510: "Not Extended",
    511: "Network Authentication Required",
    599: "Network Connect Timeout Error",
}

_cat_cache: dict[int, schemas.HttpCatResponse] = {}


def _category_label(code: int) -> str:
    return f"{code // 100}xx"


async def _fetch_http_cat(
    client: httpx.AsyncClient,
    code: int,
) -> schemas.HttpCatResponse | None:
    """Consulta https://http.cat/{code}.json y normaliza la respuesta con caché."""
    if code in _cat_cache:
        return _cat_cache[code]

    response = await client.get(f"{HTTP_CAT_BASE}/{code}.json")

    if response.status_code == status.HTTP_404_NOT_FOUND:
        return None

    if response.status_code != status.HTTP_200_OK:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"http.cat respondió con estado {response.status_code}",
        )

    data = response.json()
    item = schemas.HttpCatResponse(
        status=int(data.get("status", code)),
        name=str(data.get("name") or HTTP_CAT_CODES.get(code, f"HTTP {code}")),
        description=str(data.get("description") or ""),
        image_url=str(data.get("image") or f"{HTTP_CAT_BASE}/{code}"),
        detail_url=str(data.get("url") or f"{HTTP_CAT_BASE}/status/{code}"),
        category=_category_label(code),
    )
    _cat_cache[code] = item
    return item


async def _fetch_many_codes(codes: list[int]) -> list[schemas.HttpCatResponse]:
    """Obtiene varios códigos HTTP en paralelo manejando errores externos."""
    if not codes:
        return []

    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            results = await asyncio.gather(*(_fetch_http_cat(client, c) for c in codes))
    except httpx.TimeoutException:
        raise HTTPException(
            status_code=status.HTTP_504_GATEWAY_TIMEOUT,
            detail="Tiempo de espera agotado al consultar http.cat",
        )
    except httpx.HTTPError:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="No se pudo establecer conexión con http.cat",
        )

    return [item for item in results if item is not None]


@router.get("/http", response_model=list[schemas.HttpCatResponse])
async def list_http_cats(
    limit: int = Query(12, ge=1, le=50),
    page: int = Query(0, ge=0),
    category: str | None = Query(None, pattern="^[1-5]xx$"),
    _: models.User = Depends(get_current_user),
):
    """Lista códigos HTTP desde http.cat con paginación y filtro opcional por categoría."""
    codes = list(HTTP_CAT_CODES.keys())
    if category:
        prefix = int(category[0])
        codes = [code for code in codes if code // 100 == prefix]

    start = page * limit
    selected_codes = codes[start : start + limit]
    return await _fetch_many_codes(selected_codes)


@router.get("/search", response_model=list[schemas.HttpCatResponse])
async def search_http_cats(
    q: str = Query(..., min_length=1, max_length=60, description="Código HTTP, categoría (4xx) o nombre"),
    limit: int = Query(12, ge=1, le=30),
    _: models.User = Depends(get_current_user),
):
    """Busca en tiempo real por código HTTP exacto, prefijo, categoría o nombre en http.cat."""
    termino = q.strip()
    if not termino:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="El término de búsqueda no puede estar vacío",
        )

    if termino.isdigit():
        if len(termino) == 3:
            code = int(termino)
            if code < 100 or code > 599:
                raise HTTPException(
                    status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                    detail="El código HTTP debe estar entre 100 y 599",
                )
            return await _fetch_many_codes([code])

        matched_codes = [
            code for code in HTTP_CAT_CODES if str(code).startswith(termino)
        ]
        return await _fetch_many_codes(matched_codes[:limit])

    lower_term = termino.lower()
    if lower_term in {"1xx", "2xx", "3xx", "4xx", "5xx"}:
        prefix = int(lower_term[0])
        matched_codes = [code for code in HTTP_CAT_CODES if code // 100 == prefix]
        return await _fetch_many_codes(matched_codes[:limit])

    matched_codes = [
        code
        for code, name in HTTP_CAT_CODES.items()
        if lower_term in name.lower() or lower_term in str(code)
    ]
    return await _fetch_many_codes(matched_codes[:limit])
