# Spec Delta

## Purpose

Keeps the WebUI simple to maintain and safe to run on air-gapped clusters, by allowing no
third-party JavaScript framework or library apart from a short list of exceptions.

## ADDED Requirements

### Requirement: The WebUI uses only its own JavaScript
The WebUI pages of every pack SHALL load only JavaScript written in this repository. They SHALL NOT
depend on a third-party JavaScript framework or library (React, Vue, Angular, jQuery, a charting
library...), whether vendored, loaded from a CDN or installed with a package manager, except the
ones listed in the requirement "Exceptions are listed". Stylesheets, and tools used
only in CI or tests, are out of scope.

#### Scenario: A new page needs interactivity
- **WHEN** a change adds a WebUI page with dynamic content
- **THEN** it is written with the repository's own JavaScript (`bluebanquise-webui.js` and page scripts), with no new third-party script

#### Scenario: A proposal suggests a framework
- **WHEN** a proposal plans to add a JavaScript framework or library to the WebUI
- **THEN** it must modify this spec to add an exception, and show that the exception meets every condition of "Exceptions meet every condition"

### Requirement: Exceptions are listed
The only allowed third-party JavaScript SHALL be the libraries in this table. Adding one SHALL
need an OpenSpec change that modifies this requirement.

| Library | Used by | Purpose |
|---|---|---|
| Swagger UI (`swagger-ui-dist`) | federator, `/api-docs` | API explorer (debug and documentation) |

#### Scenario: Checking a library
- **WHEN** a reviewer finds third-party JavaScript in a WebUI change
- **THEN** it is accepted only if its library is in this table

### Requirement: Exceptions meet every condition
Each listed exception SHALL serve only a debug or documentation page, never a page needed to run
the cluster, and no other page, script or daemon SHALL depend on it. It SHALL be possible to turn
it off with a role variable. It SHALL be vendored unchanged from an official release, with its version,
source URL and checksum recorded next to it, and loaded only from the cluster, never from a CDN.
The role README SHALL document how to update it.

#### Scenario: Explorer disabled
- **WHEN** the federator is deployed with the API explorer off
- **THEN** no third-party JavaScript is installed on the cluster, and every WebUI page works

#### Scenario: Security release of an exception
- **WHEN** Swagger UI publishes a security release
- **THEN** a maintainer updates it by following the federator README, without changing any other file of the WebUI

### Requirement: CI enforces the rule
CI SHALL fail when a WebUI template or script of any pack loads a script that is neither a file
written in this repository nor one of the files of a listed exception, or loads any script from
outside the cluster's WebUI address.

#### Scenario: A CDN script is added
- **WHEN** a template gets `<script src="https://cdn.example.org/lib.js">`
- **THEN** the CI check fails and names the template and the URL

#### Scenario: A library is vendored without an exception
- **WHEN** a third-party `chart.min.js` is added to a pack's `static/` folder and loaded by a template
- **THEN** the CI check fails until the file is removed or an exception is added to this spec
