# Contributing

Thanks for your interest in improving mealie-mcp. This guide covers the local
setup, the checks a change must pass, and the branch and commit conventions.

## Setup

You need Python 3.14 and [uv](https://docs.astral.sh/uv/). Then:

```sh
git clone https://github.com/alexander-wenzel-dev/mealie-mcp.git
cd mealie-mcp
uv sync
```

Install the git hooks once so lint and format run on commit:

```sh
uv run pre-commit install
```

## The generated client

The Mealie API client under `src/mealie_mcp/client/` is generated from Mealie's
OpenAPI spec and is not hand edited. The spec is cached at
`spec/mealie-openapi.json` and pinned in `pyproject.toml`. Regenerate it with:

```sh
uv run regen-client            # from the cached spec
uv run regen-client --update   # refetch from $MEALIE_BASE_URL/openapi.json and re-pin
```

## Checks

Run the checks that cover what you changed before opening a pull request:

```sh
uv run ruff format --check .
uv run ruff check .
uv run mypy src
uv run pytest             # unit tests
uv run pytest -m live     # live tests, need a running Mealie
```

Unit tests need nothing extra. Live tests run against a real Mealie instance. To
stand one up locally, see [`scripts/README.md`](scripts/README.md).

Every new tool ships with a live test, and a unit test where it has pure logic to
cover.

## Branches and commits

Do not commit to `main`. Work on a branch named `<scope>/<slug>`, where
`<scope>` matches the commit scope, or `<username>/<context>`.

The commit subject is `scope: description`, for example
`recipes: add bulk tag action`. The scope names the component in lower-case
letters, digits and hyphens. The description
is imperative and lower-case, with no trailing period and at most 72 characters
in total. A breaking change is stated in the body and the changelog, not marked
in the subject. A commit message states what the change leaves behind. The
`commit-msg` hook from `pre-commit` checks the commit message with gitlint.

## Opening issues and pull requests

Issues and pull requests open with a template. Fill in the required sections.
The pull request template asks you to disclose to what degree an AI assistant was
used. State it accurately: undisclosed or misleading AI usage may delay review or
lead to the pull request being closed.

## Security

Never commit real tokens, hostnames, or URLs. Use `mealie.example.com` and
placeholder values in examples. See [SECURITY.md](SECURITY.md) for reporting
vulnerabilities and handling your Mealie token.
