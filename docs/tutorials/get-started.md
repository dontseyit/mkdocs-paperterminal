# Build a site with Paper Terminal

In this tutorial, install the theme in a Python environment, configure a small
MkDocs site, and build it locally.

## Before you begin

- Python 3.9 or later
- MkDocs 1.6 or later
- A project with Markdown files under `docs/`

## Install Paper Terminal

From the theme checkout, install the package into the environment that runs
MkDocs:

```sh
python -m pip install -e /path/to/mkdocs-paperterminal
```

## Configure MkDocs

Set the theme and plugins in `mkdocs.yml`:

```yaml
theme:
  name: paperterminal

plugins:
  - search
  - paperterminal:
      palette:
        accent: "#286D7F"
      audiences:
        - name: Device users
          description: Set up and use the hardware.
          links:
            - label: Get started
              page: tutorials/first-hour.md
        - name: Contributors
          description: Build the firmware and add a feature.
          links:
            - label: Build and flash
              page: how-to/build-and-flash.md
```

Each homepage path must name a Markdown page included in MkDocs navigation.
The theme resolves each page to its generated URL.

## Build the site

Run MkDocs from the project directory:

```sh
mkdocs build --strict
```

Open the generated `site/index.html` to check the homepage. Resize the browser
to check the mobile navigation and reading layout.

## What you've built

The site now uses the shared Paper Terminal shell and offers distinct entry
points for device users and contributors.

## Next steps

- [Configure the palette](../how-to/configure-palette.md)
- [Read the configuration reference](../reference/configuration.md)
