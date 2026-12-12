# Tasks

## 1. The rule

- [ ] 1.1 Add the `context` rule to `openspec/config.yaml` (no third-party JavaScript in the WebUI, exceptions listed in `webui-frontend-dependencies`). Verify `openspec validate --all` passes.
- [ ] 1.2 Add a short "JavaScript dependencies" paragraph to the "Development" section of the root `README.md`: the rule, the Swagger UI exception, and a link to `openspec/specs/webui-frontend-dependencies/spec.md`. Verify the link resolves once the change is archived.

## 2. API explorer switch

- [ ] 2.1 Add `bluebanquise_federator_api_explorer: true` to the federator `defaults/main.yml`, with a comment, and a row in the "Variables" table of the federator README. Verify `ansible-lint` and `yamllint` pass.
- [ ] 2.2 Install the Swagger UI files with their own task, only when the variable is `true`, and remove `<lib_path>/webui/static/swagger-ui/` when it is `false` (the `copy <|> Copy WebUI files` task must no longer copy them). Notify the federator restart in both cases. Verify both ways on a test host: on, the files are there; off again, they are gone.
- [ ] 2.3 Write the setting (`api_explorer`) into `bluebanquise-federator.yml.j2`. In the daemon, register `GET /api-docs` and the "API explorer" entry of `pack_menu` only when it is true. Verify with unit tests: with the setting off, `/api-docs` answers 404 and no page shows the menu entry; with it on, the existing explorer tests pass unchanged.
- [ ] 2.4 Update the federator README "API explorer" section (how to turn it off, and that the API stays readable through `GET /api/openapi.yaml`) and add an entry for the new variable to `collections/management/CHANGELOG.md`.

## 3. CI check

- [ ] 3.1 Add a test (in `tests/`, run by the existing unit tests job) that reads every pack's `webui/templates/*.html` and `webui/static/*.js`, lists the scripts they load (`<script src>`, dynamic `import`, `document.createElement('script')`), and fails on any URL outside the WebUI address and on any local file that is not the repository's own or a file of a listed exception (today `static/swagger-ui/swagger-ui-bundle.js`, federator only). Verify it passes now, and fails with the template and URL named when a CDN script or an unlisted vendored script is added in a scratch copy.

## Workflow follow-up

- Archive this change once implemented and verified.
