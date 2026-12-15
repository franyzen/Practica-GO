import asyncio
import os
import httpx
from fastapi import APIRouter, Depends, HTTPException, Query, status

from backend import models, schemas
from backend.security import get_current_user

router = APIRouter(prefix="/cats", tags=["Gatos (The Cat API)"])

THE_CAT_API_BASE = "https://api.thecatapi.com/v1"
_image_cache: dict[str, str] = {}


def _get_cat_api_headers() -> dict[str, str]:
    api_key = os.getenv("CAT_API_KEY")
    return {"x-api-key": api_key} if api_key else {}


async def _resolve_image_url(client: httpx.AsyncClient, breed: dict) -> str | None:
    """Obtiene la URL de imagen directa o la resuelve desde reference_image_id."""
    image_data = breed.get("image")
    if isinstance(image_data, dict) and image_data.get("url"):
        return image_data["url"]

    ref_id = breed.get("reference_image_id")
    if not ref_id:
        return None

    if ref_id in _image_cache:
        return _image_cache[ref_id]

    try:
        resp = await client.get(f"{THE_CAT_API_BASE}/images/{ref_id}")
        if resp.status_code == 200:
            url = resp.json().get("url")
            if isinstance(url, str) and url:
                _image_cache[ref_id] = url
                return url
    except httpx.HTTPError:
        return None

    return None


async def _fetch_cat_api(
    client: httpx.AsyncClient,
    path: str,
    params: dict[str, str | int],
) -> list[dict]:
    """Ejecuta una petición GET a The Cat API y maneja errores de red o estado."""
    try:
        response = await client.get(f"{THE_CAT_API_BASE}{path}", params=params)
    except httpx.TimeoutException:
        raise HTTPException(
            status_code=status.HTTP_504_GATEWAY_TIMEOUT,
            detail="Tiempo de espera agotado al consultar The Cat API",
        )
    except httpx.HTTPError:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="No se pudo establecer conexión con The Cat API",
        )

    if response.status_code != status.HTTP_200_OK:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"The Cat API respondió con estado {response.status_code}",
        )

    data = response.json()
    return data if isinstance(data, list) else []


async def _format_breeds(
    client: httpx.AsyncClient,
    raw_breeds: list[dict],
) -> list[schemas.CatBreedResponse]:
    """Resuelve imágenes en paralelo y normaliza cada raza al esquema de salida."""
    image_urls = await asyncio.gather(
        *(_resolve_image_url(client, breed) for breed in raw_breeds)
    )

    return [
        schemas.CatBreedResponse(
            id=str(breed.get("id", "")),
            name=str(breed.get("name", "Sin nombre")),
            origin=str(breed.get("origin") or ""),
            temperament=str(breed.get("temperament") or ""),
            description=str(breed.get("description") or ""),
            life_span=str(breed.get("life_span") or ""),
            image_url=image_url,
            wikipedia_url=breed.get("wikipedia_url"),
        )
        for breed, image_url in zip(raw_breeds, image_urls)
    ]


@router.get("/breeds", response_model=list[schemas.CatBreedResponse])
async def list_breeds(
    limit: int = Query(12, ge=1, le=50),
    page: int = Query(0, ge=0),
    _: models.User = Depends(get_current_user),
):
    """Lista razas de gatos desde The Cat API (requiere usuario autenticado)."""
    async with httpx.AsyncClient(headers=_get_cat_api_headers(), timeout=10.0) as client:
        raw_breeds = await _fetch_cat_api(
            client,
            "/breeds",
            {"limit": limit, "page": page},
        )
        return await _format_breeds(client, raw_breeds)


@router.get("/search", response_model=list[schemas.CatBreedResponse])
async def search_breeds(
    q: str = Query(..., min_length=1, max_length=60, description="Término de búsqueda"),
    limit: int = Query(12, ge=1, le=30),
    _: models.User = Depends(get_current_user),
):
    """Busca razas en tiempo real en The Cat API (requiere usuario autenticado)."""
    termino = q.strip()
    if not termino:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="El término de búsqueda no puede estar vacío",
        )

    async with httpx.AsyncClient(headers=_get_cat_api_headers(), timeout=10.0) as client:
        raw_breeds = await _fetch_cat_api(
            client,
            "/breeds/search",
            {"q": termino},
        )
        return await _format_breeds(client, raw_breeds[:limit])
