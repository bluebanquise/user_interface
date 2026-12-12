# Proposal

## Why

The WebUI runs on cluster management hosts, often air-gapped, and is maintained by a small team.
Its pages use about 30 KB of JavaScript written in this repository and no JavaScript framework.
`add-openapi-specifications` vendored Swagger UI (about 2 MB, React inside) for the API explorer.
That is acceptable for a debug and documentation page that nothing else needs, but nothing in the
specs says it is an exception. The next change could take it as a precedent and add a framework to
an operational page, which brings updates, security advisories and build complexity to every
cluster.

## What Changes

- A project-wide rule, written in the specs and in `openspec/config.yaml` so that every future
  proposal sees it: the WebUI uses only its own JavaScript, and never relies on a third-party
  JavaScript framework or library.
- One listed exception, Swagger UI, with the conditions any exception must meet: debug or
  documentation use only, nothing else depends on it, can be turned off, vendored unchanged from an
  official release with its checksum, served from the cluster, documented update procedure.
- The API explorer can be turned off: a federator role variable, `bluebanquise_federator_api_explorer`,
  `true` by default. When it is off, the Swagger UI files are not installed (and are removed if an
  earlier run installed them), `/api-docs` answers 404, and the menu has no "API explorer" entry.
- A CI check fails when a WebUI template or script loads JavaScript that is neither the
  repository's own nor a listed exception.
- Unchanged: each pack still serves its OpenAPI description at `GET /api/openapi.yaml`, so any
  OpenAPI viewer on an admin's machine can still read the API when the explorer is off. The CI
  checks of the descriptions are unchanged.
- Out of scope: stylesheets (Bulma stays), and tools used only in CI or tests, which never reach a
  cluster.

## Capabilities

### New Capabilities
- `webui-frontend-dependencies`: the rule against third-party JavaScript in the WebUI, the list of
  exceptions and their conditions, and the check that enforces them.

### Modified Capabilities
- `webui-api-explorer`: the explorer is installed and served only when enabled.

## Impact

- `bluebanquise_federator`: a new variable in `defaults/main.yml` and its README row, the Swagger UI
  files installed by their own task (and removed when off), the route and the menu entry depending
  on a new setting. Nothing changes for existing deployments: the explorer stays on unless the
  variable is set to `false`.
- `tests/`: tests for both settings, and the JavaScript check.
- `collections/management/CHANGELOG.md`: the new variable to turn the explorer off.
