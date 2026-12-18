"""Recipe CRUD tools.

Mirrors `mealie_mcp.client.api.recipe_crud`. Exposes the recipe lifecycle
operations: list, create, read, duplicate, scrape from URL or raw payload,
patch the last-made timestamp, edit fields, set or delete the title image,
add an image asset from a URL, and delete.
"""

from __future__ import annotations

import datetime as dt
from http import HTTPStatus
from typing import Any, Literal

from fastmcp import FastMCP
from fastmcp.exceptions import ToolError

from mealie_mcp.client.api.recipe_crud import (
    create_one_api_recipes_post,
    create_recipe_asset_from_url_api_recipes_slug_assets_url_post,
    create_recipe_from_html_or_json_api_recipes_create_html_or_json_post,
    delete_one_api_recipes_slug_delete,
    delete_recipe_image_api_recipes_slug_image_delete,
    duplicate_one_api_recipes_slug_duplicate_post,
    get_all_api_recipes_get,
    get_one_api_recipes_slug_get,
    parse_recipe_url_api_recipes_create_url_post,
    patch_one_api_recipes_slug_patch,
    scrape_image_url_api_recipes_slug_image_post,
    suggest_recipes_api_recipes_suggestions_get,
    update_last_made_api_recipes_slug_last_made_patch,
)
from mealie_mcp.client.client import AuthenticatedClient
from mealie_mcp.client.models.category_draft import CategoryDraft
from mealie_mcp.client.models.recipe_create import RecipeCreate
from mealie_mcp.client.models.recipe_draft import RecipeDraft
from mealie_mcp.client.models.recipe_duplicate import RecipeDuplicate
from mealie_mcp.client.models.recipe_last_made import RecipeLastMade
from mealie_mcp.client.models.recipe_note import RecipeNote
from mealie_mcp.client.models.recipe_step import RecipeStep
from mealie_mcp.client.models.scrape_recipe import ScrapeRecipe
from mealie_mcp.client.models.scrape_recipe_data import ScrapeRecipeData
from mealie_mcp.client.models.tag_draft import TagDraft
from mealie_mcp.client.models.tool_draft import ToolDraft
from mealie_mcp.client_factory import ClientProvider
from mealie_mcp.tools._common import (
    ack_delete,
    expect_dict,
    expect_str,
    parse_order_direction,
    require_non_empty,
    require_pagination,
    to_unset,
)


def create_recipe(client: AuthenticatedClient, name: str) -> dict[str, str]:
    """Create a recipe with the given name. Returns ``{"slug": ...}``."""
    require_non_empty("name", name)

    response = create_one_api_recipes_post.sync_detailed(
        client=client, body=RecipeCreate(name=name)
    )
    slug = expect_str("create_recipe", response, HTTPStatus.CREATED)
    return {"slug": slug}


def get_recipe(client: AuthenticatedClient, slug_or_id: str) -> dict[str, Any]:
    """Fetch a recipe by slug or id. Returns the full recipe payload."""
    require_non_empty("slug_or_id", slug_or_id)

    response = get_one_api_recipes_slug_get.sync_detailed(slug_or_id, client=client)
    return expect_dict("get_recipe", response)


def delete_recipe(client: AuthenticatedClient, slug_or_id: str) -> dict[str, Any]:
    """Delete a recipe by slug or id. Returns ``{"id": slug_or_id, "deleted": True}``."""
    require_non_empty("slug_or_id", slug_or_id)

    response = delete_one_api_recipes_slug_delete.sync_detailed(slug_or_id, client=client)
    return ack_delete("delete_recipe", response, slug_or_id)


def list_recipes(
    client: AuthenticatedClient,
    page: int = 1,
    per_page: int = 50,
    search: str | None = None,
    categories: list[str] | None = None,
    tags: list[str] | None = None,
    tools: list[str] | None = None,
    foods: list[str] | None = None,
    households: list[str] | None = None,
    cookbook: str | None = None,
    require_all_categories: bool = False,
    require_all_tags: bool = False,
    require_all_tools: bool = False,
    require_all_foods: bool = False,
    order_by: str | None = None,
    order_direction: Literal["asc", "desc"] | None = None,
) -> dict[str, Any]:
    """List recipes, paginated. Returns the pagination envelope."""
    require_pagination(page, per_page)
    response = get_all_api_recipes_get.sync_detailed(
        client=client,
        page=page,
        per_page=per_page,
        search=to_unset(search),
        categories=to_unset(categories),
        tags=to_unset(tags),
        tools=to_unset(tools),
        foods=to_unset(foods),
        households=to_unset(households),
        cookbook=to_unset(cookbook),
        require_all_categories=require_all_categories,
        require_all_tags=require_all_tags,
        require_all_tools=require_all_tools,
        require_all_foods=require_all_foods,
        order_by=to_unset(order_by),
        order_direction=parse_order_direction(order_direction),
    )
    return expect_dict("list_recipes", response)


def suggest_recipes(
    client: AuthenticatedClient,
    foods: list[str] | None = None,
    tools: list[str] | None = None,
    limit: int = 10,
    max_missing_foods: int = 5,
    max_missing_tools: int = 5,
    include_foods_on_hand: bool = True,
    include_tools_on_hand: bool = True,
    order_by: str | None = None,
    order_direction: Literal["asc", "desc"] | None = None,
) -> dict[str, Any]:
    """Suggest recipes matching the supplied foods and tools. Returns the items envelope."""
    response = suggest_recipes_api_recipes_suggestions_get.sync_detailed(
        client=client,
        foods=to_unset(foods),
        tools=to_unset(tools),
        limit=limit,
        max_missing_foods=max_missing_foods,
        max_missing_tools=max_missing_tools,
        include_foods_on_hand=include_foods_on_hand,
        include_tools_on_hand=include_tools_on_hand,
        order_by=to_unset(order_by),
        order_direction=parse_order_direction(order_direction),
    )
    return expect_dict("suggest_recipes", response)


def duplicate_recipe(
    client: AuthenticatedClient, slug_or_id: str, name: str | None = None
) -> dict[str, Any]:
    """Duplicate an existing recipe. Returns the new recipe payload."""
    require_non_empty("slug_or_id", slug_or_id)

    body = RecipeDuplicate(name=name) if name is not None else RecipeDuplicate()
    response = duplicate_one_api_recipes_slug_duplicate_post.sync_detailed(
        slug_or_id, client=client, body=body
    )
    return expect_dict("duplicate_recipe", response, HTTPStatus.CREATED)


def update_last_made(
    client: AuthenticatedClient, slug_or_id: str, timestamp: str
) -> dict[str, Any]:
    """Patch a recipe's last-made timestamp. Returns the updated recipe payload."""
    require_non_empty("slug_or_id", slug_or_id)
    require_non_empty("timestamp", timestamp)

    try:
        parsed_timestamp = dt.datetime.fromisoformat(timestamp)
    except ValueError as exc:
        raise ToolError(f"timestamp must be an ISO 8601 datetime: {exc}") from exc

    response = update_last_made_api_recipes_slug_last_made_patch.sync_detailed(
        slug_or_id, client=client, body=RecipeLastMade(timestamp=parsed_timestamp)
    )
    return expect_dict("update_last_made", response)


_UPDATE_RECIPE_FIELD_MAP: dict[str, str] = {
    "name": "name",
    "description": "description",
    "recipe_servings": "recipeServings",
    "recipe_yield_quantity": "recipeYieldQuantity",
    "recipe_yield": "recipeYield",
    "total_time": "totalTime",
    "prep_time": "prepTime",
    "perform_time": "performTime",
    "total_time_seconds": "totalTimeSeconds",
    "prep_time_seconds": "prepTimeSeconds",
    "perform_time_seconds": "performTimeSeconds",
    "recipe_ingredient": "recipeIngredient",
    "recipe_instructions": "recipeInstructions",
    "notes": "notes",
    "tags": "tags",
    "recipe_category": "recipeCategory",
    "tools": "tools",
    "org_url": "orgURL",
}

# Parsing each list item on its own lets the error name the offending index.
_UPDATE_RECIPE_ITEM_MODELS: dict[
    str, type[CategoryDraft | RecipeNote | RecipeStep | TagDraft | ToolDraft]
] = {
    "recipe_instructions": RecipeStep,
    "notes": RecipeNote,
    "tags": TagDraft,
    "recipe_category": CategoryDraft,
    "tools": ToolDraft,
}


def update_recipe(
    client: AuthenticatedClient,
    slug_or_id: str,
    *,
    name: str | None = None,
    description: str | None = None,
    recipe_servings: float | None = None,
    recipe_yield_quantity: float | None = None,
    recipe_yield: str | None = None,
    total_time: str | None = None,
    prep_time: str | None = None,
    perform_time: str | None = None,
    total_time_seconds: int | None = None,
    prep_time_seconds: int | None = None,
    perform_time_seconds: int | None = None,
    recipe_ingredient: list[dict[str, Any]] | None = None,
    recipe_instructions: list[dict[str, Any]] | None = None,
    notes: list[dict[str, Any]] | None = None,
    tags: list[dict[str, Any]] | None = None,
    recipe_category: list[dict[str, Any]] | None = None,
    tools: list[dict[str, Any]] | None = None,
    org_url: str | None = None,
) -> dict[str, Any]:
    """Patch selected fields on a recipe. Returns the updated recipe payload."""
    require_non_empty("slug_or_id", slug_or_id)

    supplied: dict[str, Any] = {
        "name": name,
        "description": description,
        "recipe_servings": recipe_servings,
        "recipe_yield_quantity": recipe_yield_quantity,
        "recipe_yield": recipe_yield,
        "total_time": total_time,
        "prep_time": prep_time,
        "perform_time": perform_time,
        "total_time_seconds": total_time_seconds,
        "prep_time_seconds": prep_time_seconds,
        "perform_time_seconds": perform_time_seconds,
        "recipe_ingredient": recipe_ingredient,
        "recipe_instructions": recipe_instructions,
        "notes": notes,
        "tags": tags,
        "recipe_category": recipe_category,
        "tools": tools,
        "org_url": org_url,
    }
    patch: dict[str, Any] = {
        _UPDATE_RECIPE_FIELD_MAP[key]: value for key, value in supplied.items() if value is not None
    }
    if not patch:
        raise ToolError("update_recipe requires at least one field to update")

    for field, model in _UPDATE_RECIPE_ITEM_MODELS.items():
        for index, item in enumerate(supplied[field] or []):
            try:
                model.from_dict(item)
            except (AttributeError, KeyError, TypeError, ValueError) as exc:
                raise ToolError(f"update_recipe {field}[{index}] invalid: {exc}") from exc

    try:
        body = RecipeDraft.from_dict(patch)
    except (AttributeError, KeyError, TypeError, ValueError) as exc:
        raise ToolError(f"update_recipe payload invalid: {exc}") from exc

    response = patch_one_api_recipes_slug_patch.sync_detailed(slug_or_id, client=client, body=body)
    return expect_dict("update_recipe", response)


def create_recipe_from_url(
    client: AuthenticatedClient,
    url: str,
    include_tags: bool = False,
    include_categories: bool = False,
) -> dict[str, str]:
    """Scrape a recipe from a URL and persist it. Returns ``{"slug": ...}``."""
    require_non_empty("url", url)

    response = parse_recipe_url_api_recipes_create_url_post.sync_detailed(
        client=client,
        body=ScrapeRecipe(
            url=url, include_tags=include_tags, include_categories=include_categories
        ),
    )
    slug = expect_str("create_recipe_from_url", response, HTTPStatus.CREATED)
    return {"slug": slug}


def create_recipe_from_html_or_json(
    client: AuthenticatedClient,
    data: str,
    include_tags: bool = False,
    include_categories: bool = False,
    url: str | None = None,
) -> dict[str, str]:
    """Persist a recipe from raw HTML or a JSON-LD string. Returns ``{"slug": ...}``."""
    require_non_empty("data", data)

    response = create_recipe_from_html_or_json_api_recipes_create_html_or_json_post.sync_detailed(
        client=client,
        body=ScrapeRecipeData(
            data=data,
            include_tags=include_tags,
            include_categories=include_categories,
            url=to_unset(url),
        ),
    )
    slug = expect_str("create_recipe_from_html_or_json", response, HTTPStatus.CREATED)
    return {"slug": slug}


def set_recipe_image_from_url(
    client: AuthenticatedClient, slug_or_id: str, url: str
) -> dict[str, Any]:
    """Set a recipe's title image from an image URL. Returns ``{"image": <key>}``."""
    require_non_empty("slug_or_id", slug_or_id)
    require_non_empty("url", url)

    response = scrape_image_url_api_recipes_slug_image_post.sync_detailed(
        slug_or_id, client=client, body=ScrapeRecipe(url=url)
    )
    return expect_dict("set_recipe_image_from_url", response)


def create_recipe_asset_from_url(
    client: AuthenticatedClient, slug_or_id: str, url: str
) -> dict[str, Any]:
    """Store an image from a URL as a recipe asset. Returns the asset payload."""
    require_non_empty("slug_or_id", slug_or_id)
    require_non_empty("url", url)

    response = create_recipe_asset_from_url_api_recipes_slug_assets_url_post.sync_detailed(
        slug_or_id, client=client, body=ScrapeRecipe(url=url)
    )
    return expect_dict("create_recipe_asset_from_url", response)


def delete_recipe_image(client: AuthenticatedClient, slug_or_id: str) -> dict[str, Any]:
    """Delete a recipe's image. Returns ``{"id": slug_or_id, "deleted": True}``."""
    require_non_empty("slug_or_id", slug_or_id)

    response = delete_recipe_image_api_recipes_slug_image_delete.sync_detailed(
        slug_or_id, client=client
    )
    return ack_delete("delete_recipe_image", response, slug_or_id)


def register(mcp: FastMCP, get_client: ClientProvider) -> None:
    """Register the recipe CRUD tools on the given FastMCP instance."""

    @mcp.tool(name="mealie_create_recipe")
    def _create_recipe(name: str) -> dict[str, str]:
        """Create a recipe in Mealie.

        Args:
            name: Human readable recipe name. Required, must be non-empty.

        Returns:
            ``{"slug": <slug>}`` where ``slug`` is the URL-safe identifier
            Mealie assigned to the new recipe.
        """
        return create_recipe(get_client(), name=name)

    @mcp.tool(name="mealie_get_recipe")
    def _get_recipe(slug_or_id: str) -> dict[str, Any]:
        """Fetch a single recipe from Mealie by slug or id.

        Args:
            slug_or_id: A recipe slug (e.g. ``"my-recipe"``) or UUID.

        Returns:
            The full Mealie recipe payload as a JSON-compatible dict.
        """
        return get_recipe(get_client(), slug_or_id=slug_or_id)

    @mcp.tool(name="mealie_delete_recipe")
    def _delete_recipe(slug_or_id: str) -> dict[str, Any]:
        """Delete a recipe from Mealie by slug or id.

        Args:
            slug_or_id: A recipe slug or UUID.

        Returns:
            A canonical acknowledgement ``{"id": <slug_or_id>, "deleted": True}``.
        """
        return delete_recipe(get_client(), slug_or_id=slug_or_id)

    @mcp.tool(name="mealie_list_recipes")
    def _list_recipes(
        page: int = 1,
        per_page: int = 50,
        search: str | None = None,
        categories: list[str] | None = None,
        tags: list[str] | None = None,
        tools: list[str] | None = None,
        foods: list[str] | None = None,
        households: list[str] | None = None,
        cookbook: str | None = None,
        require_all_categories: bool = False,
        require_all_tags: bool = False,
        require_all_tools: bool = False,
        require_all_foods: bool = False,
        order_by: str | None = None,
        order_direction: Literal["asc", "desc"] | None = None,
    ) -> dict[str, Any]:
        """List recipes from Mealie, paginated and optionally filtered.

        By default a recipe matches when it carries any one of the supplied
        ``categories``/``tags``/``tools``/``foods`` values; set the matching
        ``require_all_*`` flag to require every supplied value instead.

        Args:
            page: 1-indexed page number. Defaults to 1.
            per_page: Page size, 1 to 100. Defaults to 50.
            search: Optional free-text search.
            categories: Optional list of category slugs to filter by.
            tags: Optional list of tag slugs to filter by.
            tools: Optional list of tool (equipment) slugs to filter by.
            foods: Optional list of food ids to filter by. Foods have no slug,
                so this filter takes the food id (a UUID).
            households: Optional list of household slugs to filter by.
            cookbook: Optional cookbook slug or id. Restricts results to the
                recipes that cookbook's saved filter selects.
            require_all_categories: Require every value in ``categories`` rather
                than any. Defaults to False.
            require_all_tags: Require every value in ``tags`` rather than any.
                Defaults to False.
            require_all_tools: Require every value in ``tools`` rather than any.
                Defaults to False.
            require_all_foods: Require every value in ``foods`` rather than any.
                Defaults to False.
            order_by: Optional column name to sort on.
            order_direction: ``"asc"`` or ``"desc"``.

        Returns:
            A pagination envelope with ``items`` and pagination metadata.
        """
        return list_recipes(
            get_client(),
            page=page,
            per_page=per_page,
            search=search,
            categories=categories,
            tags=tags,
            tools=tools,
            foods=foods,
            households=households,
            cookbook=cookbook,
            require_all_categories=require_all_categories,
            require_all_tags=require_all_tags,
            require_all_tools=require_all_tools,
            require_all_foods=require_all_foods,
            order_by=order_by,
            order_direction=order_direction,
        )

    @mcp.tool(name="mealie_suggest_recipes")
    def _suggest_recipes(
        foods: list[str] | None = None,
        tools: list[str] | None = None,
        limit: int = 10,
        max_missing_foods: int = 5,
        max_missing_tools: int = 5,
        include_foods_on_hand: bool = True,
        include_tools_on_hand: bool = True,
        order_by: str | None = None,
        order_direction: Literal["asc", "desc"] | None = None,
    ) -> dict[str, Any]:
        """Suggest recipes you can make from a set of foods on hand.

        Mealie ranks recipes by how well their ingredients match the supplied
        ``foods`` (and optionally ``tools``), tolerating a bounded number of
        missing items. Use this for "what can I make from what I have" rather
        than browsing the full recipe list.

        With no ``foods``, no ``tools`` and ``include_foods_on_hand`` true,
        Mealie takes the household's On Hand foods as the foods supplied. Only
        recipes with at least one On Hand food are returned, and none when the
        household has no On Hand foods.

        Args:
            foods: Optional list of food ids (UUIDs) on hand. Foods have no
                slug, so this takes the food id.
            tools: Optional list of tool (equipment) ids (UUIDs) on hand.
            limit: Maximum number of suggestions to return. Defaults to 10.
            max_missing_foods: Largest number of unmatched foods a recipe may
                require and still be suggested. Defaults to 5.
            max_missing_tools: Largest number of unmatched tools a recipe may
                require and still be suggested. Defaults to 5.
            include_foods_on_hand: Count the household's On Hand foods as
                available, in addition to ``foods``. Defaults to True.
            include_tools_on_hand: Count the household's On Hand tools as
                available, in addition to ``tools``. Defaults to True.
            order_by: Optional column name to sort on.
            order_direction: ``"asc"`` or ``"desc"``.

        Returns:
            A dict with ``items``, each carrying the matched ``recipe`` summary
            plus its ``missingFoods``, ``missingTools`` and
            ``substitutedFoods``. A substituted food names a food the recipe
            calls for that is missing, and the food recorded as its stand-in.
        """
        return suggest_recipes(
            get_client(),
            foods=foods,
            tools=tools,
            limit=limit,
            max_missing_foods=max_missing_foods,
            max_missing_tools=max_missing_tools,
            include_foods_on_hand=include_foods_on_hand,
            include_tools_on_hand=include_tools_on_hand,
            order_by=order_by,
            order_direction=order_direction,
        )

    @mcp.tool(name="mealie_duplicate_recipe")
    def _duplicate_recipe(slug_or_id: str, name: str | None = None) -> dict[str, Any]:
        """Duplicate an existing recipe under an optional new name.

        Args:
            slug_or_id: Recipe slug or UUID to duplicate.
            name: Optional name for the new copy. If omitted, Mealie appends a
                suffix to the original name.

        Returns:
            The newly created recipe payload as a JSON-compatible dict.
        """
        return duplicate_recipe(get_client(), slug_or_id=slug_or_id, name=name)

    @mcp.tool(name="mealie_update_recipe")
    def _update_recipe(
        slug_or_id: str,
        name: str | None = None,
        description: str | None = None,
        recipe_servings: float | None = None,
        recipe_yield_quantity: float | None = None,
        recipe_yield: str | None = None,
        total_time: str | None = None,
        prep_time: str | None = None,
        perform_time: str | None = None,
        total_time_seconds: int | None = None,
        prep_time_seconds: int | None = None,
        perform_time_seconds: int | None = None,
        recipe_ingredient: list[dict[str, Any]] | None = None,
        recipe_instructions: list[dict[str, Any]] | None = None,
        notes: list[dict[str, Any]] | None = None,
        tags: list[dict[str, Any]] | None = None,
        recipe_category: list[dict[str, Any]] | None = None,
        tools: list[dict[str, Any]] | None = None,
        org_url: str | None = None,
    ) -> dict[str, Any]:
        """Edit fields on an existing Mealie recipe.

        Only the fields supplied are sent; omitted fields are left unchanged.
        At least one field beyond ``slug_or_id`` must be provided. List fields
        replace the existing value wholesale; there is no per-item merge.

        ``tags``, ``recipe_category`` and ``tools`` items resolve against the
        catalogue: an ``id`` of an existing entry links that entry and ignores
        the ``name`` sent with it, otherwise the entry with that ``name`` is
        linked, and a ``name`` no entry has creates a new one. An item with an
        empty ``name`` is dropped. The catalogue entry itself never changes;
        rename it through ``mealie_update_tag``, ``mealie_update_category`` or
        ``mealie_update_tool``.

        Each recipe time is a duration in seconds plus an optional free text
        that Mealie displays after it, as in ``5400`` with ``"plus overnight"``.
        Set the duration through the ``*_time_seconds`` fields; a text such as
        ``"30 minutes"`` beside a stored duration displays both. Mealie does not
        derive ``total_time_seconds`` from the other two.

        ``recipe_ingredient`` items and ``recipe_instructions`` steps are linked
        by ``referenceId``. Read the current ids from ``mealie_get_recipe`` and
        send each ingredient's back. An ingredient sent without one gets a new
        id, the steps keep the old one, and the links break with no error. A
        generated id is not stored either: the next response carries a different
        one, so it cannot link a step. Give new ingredients a ``referenceId`` of
        your own, in the same call as the steps that reference them.

        Args:
            slug_or_id: Recipe slug or UUID.
            name: New human-readable recipe name. Changing the name causes
                Mealie to reslug the recipe; subsequent calls must use the
                returned slug.
            description: New free-text description.
            recipe_servings: Number of people the recipe feeds. Mealie scales
                ingredient amounts against this. ``0`` clears it.
            recipe_yield_quantity: Number of items produced, paired with
                ``recipe_yield`` for the noun (``12`` plus ``"Muffins"``).
                Mealie scales against this when ``recipe_servings`` is ``0``,
                and ``0`` clears it.
            recipe_yield: Human-readable yield (e.g. ``"4 servings"``).
            total_time: Free text displayed after the total duration.
            prep_time: Free text displayed after the preparation duration.
            perform_time: Free text displayed after the cooking duration,
                which Mealie labels "Cook Time".
            total_time_seconds: Total duration in seconds, ``0`` or more.
            prep_time_seconds: Preparation duration in seconds, ``0`` or more.
            perform_time_seconds: Cooking duration in seconds, ``0`` or more.
            recipe_ingredient: Full ingredient list as Mealie ingredient dicts.
                Each item accepts ``note``, ``quantity``, ``unit``, ``food``,
                ``title``, ``display``, ``originalText`` and ``referenceId``.
                ``food`` and ``unit`` each need both the ``id`` and the ``name``
                of an existing record; either alone is rejected. Fetch them via
                ``mealie_list_foods`` and ``mealie_list_units``.
            recipe_instructions: Full step list. Each item must have ``text``
                and may include ``title``, ``summary``, ``durationSeconds`` and
                ``ingredientReferences``, a list of ``{"referenceId": ...}``
                drawn from ``recipe_ingredient``. ``title`` renders as a section
                heading above the step, ``summary`` as the step's own heading in
                place of its ``Step: N`` label. ``durationSeconds`` is the
                step's own duration; a step sent without it has none.
            notes: Full notes list. Each item must have ``title`` and ``text``.
            tags: Full tag list. Each item needs ``name`` and may carry
                ``id``. Fetch existing tags via ``mealie_list_tags``.
            recipe_category: Full category list, shaped like ``tags``. Fetch
                existing categories via ``mealie_list_categories``.
            tools: Full equipment list, shaped like ``tags``. Fetch existing
                tools via ``mealie_list_tools``.
            org_url: Source URL of the recipe (e.g.
                ``"https://example.com/recipes/stew"``).

        Returns:
            The updated recipe payload as a JSON-compatible dict.
        """
        return update_recipe(
            get_client(),
            slug_or_id=slug_or_id,
            name=name,
            description=description,
            recipe_servings=recipe_servings,
            recipe_yield_quantity=recipe_yield_quantity,
            recipe_yield=recipe_yield,
            total_time=total_time,
            prep_time=prep_time,
            perform_time=perform_time,
            total_time_seconds=total_time_seconds,
            prep_time_seconds=prep_time_seconds,
            perform_time_seconds=perform_time_seconds,
            recipe_ingredient=recipe_ingredient,
            recipe_instructions=recipe_instructions,
            notes=notes,
            tags=tags,
            recipe_category=recipe_category,
            tools=tools,
            org_url=org_url,
        )

    @mcp.tool(name="mealie_update_last_made")
    def _update_last_made(slug_or_id: str, timestamp: str) -> dict[str, Any]:
        """Set a recipe's last-made timestamp.

        Mealie stores the timestamp per household, so the returned recipe
        payload carries no ``lastMade`` field. Read it back with
        ``mealie_get_household_recipe``.

        Args:
            slug_or_id: Recipe slug or UUID.
            timestamp: ISO 8601 datetime string (e.g. ``"2026-06-01T12:00:00Z"``).

        Returns:
            The updated recipe payload as a JSON-compatible dict.
        """
        return update_last_made(get_client(), slug_or_id=slug_or_id, timestamp=timestamp)

    @mcp.tool(name="mealie_create_recipe_from_url")
    def _create_recipe_from_url(
        url: str, include_tags: bool = False, include_categories: bool = False
    ) -> dict[str, str]:
        """Scrape a recipe from a URL and persist it in Mealie.

        Args:
            url: URL of a recipe page Mealie can scrape.
            include_tags: Persist tags found in the scrape. Defaults to False.
            include_categories: Persist categories found in the scrape.
                Defaults to False.

        Returns:
            ``{"slug": <slug>}`` for the newly created recipe.
        """
        return create_recipe_from_url(
            get_client(),
            url=url,
            include_tags=include_tags,
            include_categories=include_categories,
        )

    @mcp.tool(name="mealie_create_recipe_from_html_or_json")
    def _create_recipe_from_html_or_json(
        data: str,
        include_tags: bool = False,
        include_categories: bool = False,
        url: str | None = None,
    ) -> dict[str, str]:
        """Persist a recipe from raw HTML or a JSON-LD string.

        Args:
            data: HTML page source or a schema.org/Recipe JSON-LD string.
            include_tags: Persist tags found in the parsed content. Defaults to
                False.
            include_categories: Persist categories found in the parsed content.
                Defaults to False.
            url: Optional source URL to record alongside the recipe.

        Returns:
            ``{"slug": <slug>}`` for the newly created recipe.
        """
        return create_recipe_from_html_or_json(
            get_client(),
            data=data,
            include_tags=include_tags,
            include_categories=include_categories,
            url=url,
        )

    @mcp.tool(name="mealie_set_recipe_image_from_url")
    def _set_recipe_image_from_url(slug_or_id: str, url: str) -> dict[str, Any]:
        """Set a recipe's title image from an image URL.

        Mealie fetches the image from ``url`` server-side, so the URL must
        point at an image Mealie's instance can reach. Mealie refuses a URL
        that resolves to a private or internal address with a 400 unless its
        ``HTTP_ALLOW_LIST`` names the host. This sets the recipe's own title
        image; it does not scrape a recipe page.

        Args:
            slug_or_id: Recipe slug or UUID.
            url: URL of an image Mealie can fetch.

        Returns:
            ``{"image": <key>}``, the recipe's new image key. Each call yields a
            new key, which is what makes cached copies of the old image stale.
        """
        return set_recipe_image_from_url(get_client(), slug_or_id=slug_or_id, url=url)

    @mcp.tool(name="mealie_create_recipe_asset_from_url")
    def _create_recipe_asset_from_url(slug_or_id: str, url: str) -> dict[str, Any]:
        """Attach an image from a URL to a recipe as an asset.

        Mealie fetches the image from ``url`` server-side and adds it to the
        recipe's ``assets``; the title image stays unchanged. Each call adds a
        new asset, so a repeated URL gets a suffixed ``fileName``. Mealie
        rejects a URL that does not serve an image, points at an SVG, or serves
        an image larger than 5 MB with a 400. It refuses a URL that resolves to
        a private or internal address with a 400 unless its ``HTTP_ALLOW_LIST``
        names the host.

        Args:
            slug_or_id: Recipe slug or UUID.
            url: URL of an image Mealie can fetch.

        Returns:
            ``{"name": <URL file stem>, "icon": "mdi-file-image", "fileName":
            <stored file>}``. ``name`` is ``"image"`` when the stem holds no
            letter or digit. Mealie serves the file at
            ``/api/media/recipes/<recipe id>/assets/<fileName>``.
        """
        return create_recipe_asset_from_url(get_client(), slug_or_id=slug_or_id, url=url)

    @mcp.tool(name="mealie_delete_recipe_image")
    def _delete_recipe_image(slug_or_id: str) -> dict[str, Any]:
        """Delete a recipe's title image in Mealie.

        Args:
            slug_or_id: Recipe slug or UUID.

        Returns:
            A canonical acknowledgement ``{"id": <slug_or_id>, "deleted": True}``.
        """
        return delete_recipe_image(get_client(), slug_or_id=slug_or_id)
