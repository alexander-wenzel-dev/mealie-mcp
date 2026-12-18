from http import HTTPStatus
from typing import Any, cast

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.body_create_recipe_with_ai_stream_api_recipes_create_ai_stream_post import (
    BodyCreateRecipeWithAiStreamApiRecipesCreateAiStreamPost,
)
from ...models.http_validation_error import HTTPValidationError
from ...types import UNSET, Response, Unset


def _get_kwargs(
    *,
    body: BodyCreateRecipeWithAiStreamApiRecipesCreateAiStreamPost | Unset = UNSET,
    accept_language: str | Unset | None = UNSET,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}
    if not isinstance(accept_language, Unset):
        headers["accept-language"] = accept_language

    _kwargs: dict[str, Any] = {
        "method": "post",
        "url": "/api/recipes/create/ai/stream",
    }

    if not isinstance(body, Unset):
        _kwargs["files"] = body.to_multipart()

    headers["Content-Type"] = "multipart/form-data; boundary=+++"

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Any | HTTPValidationError | None:
    if response.status_code == 200:
        response_200 = cast(Any, None)
        return response_200

    if response.status_code == 422:
        response_422 = HTTPValidationError.from_dict(response.json())

        return response_422

    if client.raise_on_unexpected_status:
        raise errors.UnexpectedStatus(response.status_code, response.content)
    return None


def _build_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Response[Any | HTTPValidationError]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    *,
    client: AuthenticatedClient,
    body: BodyCreateRecipeWithAiStreamApiRecipesCreateAiStreamPost | Unset = UNSET,
    accept_language: str | Unset | None = UNSET,
) -> Response[Any | HTTPValidationError]:
    """Create Recipe With Ai Stream

     Create a recipe from any combination of content (HTML, JSON, or text), images, a URL, and
    uploaded documents, using AI, streaming progress via SSE

    Args:
        accept_language (None | str | Unset):
        body (BodyCreateRecipeWithAiStreamApiRecipesCreateAiStreamPost | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Any | HTTPValidationError]
    """

    kwargs = _get_kwargs(
        body=body,
        accept_language=accept_language,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    *,
    client: AuthenticatedClient,
    body: BodyCreateRecipeWithAiStreamApiRecipesCreateAiStreamPost | Unset = UNSET,
    accept_language: str | Unset | None = UNSET,
) -> Any | HTTPValidationError | None:
    """Create Recipe With Ai Stream

     Create a recipe from any combination of content (HTML, JSON, or text), images, a URL, and
    uploaded documents, using AI, streaming progress via SSE

    Args:
        accept_language (None | str | Unset):
        body (BodyCreateRecipeWithAiStreamApiRecipesCreateAiStreamPost | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Any | HTTPValidationError
    """

    return sync_detailed(
        client=client,
        body=body,
        accept_language=accept_language,
    ).parsed


async def asyncio_detailed(
    *,
    client: AuthenticatedClient,
    body: BodyCreateRecipeWithAiStreamApiRecipesCreateAiStreamPost | Unset = UNSET,
    accept_language: str | Unset | None = UNSET,
) -> Response[Any | HTTPValidationError]:
    """Create Recipe With Ai Stream

     Create a recipe from any combination of content (HTML, JSON, or text), images, a URL, and
    uploaded documents, using AI, streaming progress via SSE

    Args:
        accept_language (None | str | Unset):
        body (BodyCreateRecipeWithAiStreamApiRecipesCreateAiStreamPost | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Any | HTTPValidationError]
    """

    kwargs = _get_kwargs(
        body=body,
        accept_language=accept_language,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    *,
    client: AuthenticatedClient,
    body: BodyCreateRecipeWithAiStreamApiRecipesCreateAiStreamPost | Unset = UNSET,
    accept_language: str | Unset | None = UNSET,
) -> Any | HTTPValidationError | None:
    """Create Recipe With Ai Stream

     Create a recipe from any combination of content (HTML, JSON, or text), images, a URL, and
    uploaded documents, using AI, streaming progress via SSE

    Args:
        accept_language (None | str | Unset):
        body (BodyCreateRecipeWithAiStreamApiRecipesCreateAiStreamPost | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Any | HTTPValidationError
    """

    return (
        await asyncio_detailed(
            client=client,
            body=body,
            accept_language=accept_language,
        )
    ).parsed
