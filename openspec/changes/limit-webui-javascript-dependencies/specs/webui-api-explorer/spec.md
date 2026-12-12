# Spec Delta

## MODIFIED Requirements

### Requirement: The federator hosts an API explorer
When `bluebanquise_federator_api_explorer` is `true`, the federator SHALL serve an API explorer page
listing the OpenAPI description of each pack of `bluebanquise_webui_packs` that serves one, read
from that pack's `GET /api/openapi.yaml`. The page SHALL be reachable from the WebUI menu and SHALL
need viewer level.

#### Scenario: Browsing the slurm API
- **WHEN** the explorer is enabled, and a viewer opens it and selects the slurm pack
- **THEN** the page shows every slurm operation with its schemas, levels and examples

#### Scenario: A pack is stopped
- **WHEN** the explorer is enabled and the operation pack daemon is stopped
- **THEN** the explorer shows an error for that pack only, and the other packs stay browsable

## ADDED Requirements

### Requirement: The explorer can be turned off
`bluebanquise_federator_api_explorer` SHALL default to `true`. When it is `false`, the federator
role SHALL NOT install the Swagger UI files, and SHALL remove them if an earlier run installed
them; `GET /api-docs` SHALL answer 404, and the menu SHALL have no "API explorer" entry. Each pack
SHALL still serve its description at `GET /api/openapi.yaml`.

#### Scenario: Default deployment
- **WHEN** the federator is deployed without setting `bluebanquise_federator_api_explorer`
- **THEN** the explorer is installed, reachable from the menu, and works as before this change

#### Scenario: Explorer turned off
- **WHEN** the federator is deployed with `bluebanquise_federator_api_explorer: false`
- **THEN** `<lib_path>/webui/static/swagger-ui/` does not exist, `/webui/cluster/api-docs` answers 404, and the menu shows no "API explorer"

#### Scenario: Turning the explorer off later
- **WHEN** a federator deployed with the explorer on is redeployed with it off
- **THEN** the Swagger UI files are removed from the host, and the federator restarts without the route

#### Scenario: Reading the API without the explorer
- **WHEN** the explorer is off and an admin downloads `/webui/slurm/api/openapi.yaml` with a viewer login
- **THEN** the pack serves its full OpenAPI description, readable in any OpenAPI viewer
