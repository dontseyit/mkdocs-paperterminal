# Theme architecture

Paper Terminal separates the shared documentation shell from project-specific
content. MkDocs remains responsible for Markdown conversion and site
generation.

## Shared package

The package provides a theme, a small plugin, and static assets. The theme
renders MkDocs navigation and page content. The plugin validates the palette,
derives page summaries, and resolves homepage entry paths to MkDocs pages.

The shared interface uses proportional text for reading. Monospace is reserved
for compact labels, commands, and code. Layout tokens define a narrow navigation
rail, a readable article measure, and a mobile navigation drawer.

## Project configuration

Each project supplies its own site name, brand mark, accent palette,
navigation, and audience paths. Device demonstrations and custom homepage
modules can override the default templates without changing the shared package.

The theme does not impose a documentation taxonomy. Each project can keep its
Diataxis folders and navigation labels.

## Why MkDocs owns content

MkDocs already converts Markdown, checks navigation, and builds static output.
Paper Terminal adds the visual system and reusable page shell rather than
reimplementing those jobs.
