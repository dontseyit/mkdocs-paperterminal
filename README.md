# MkDocs Paper Terminal

Paper Terminal is a reusable MkDocs theme for project documentation. It uses a
compact text-led shell, readable article typography, responsive navigation, and
a configurable shared color palette.

The homepage can give separate entry paths to device users and contributors.
Markdown stays the source of truth; the theme reads MkDocs navigation and page
content.

## Install for local development

From this directory, install the package into the Python environment used to
build the site:

```sh
python -m pip install -e .
```

The package is not published yet. Once it has a public source, project sites can
pin that source in their documentation build instead of installing the local
path.

## Configure a site

See [`example/mkdocs.yml`](example/mkdocs.yml) for a complete configuration.
The minimum setup is:

```yaml
theme:
  name: paperterminal

plugins:
  - search
  - paperterminal:
      palette:
        accent: "#286D7F"
      default_scheme: system
```

The `paperterminal` plugin needs MkDocs' built-in `search` plugin for full-text
search. List both plugins when setting `plugins` explicitly.

## Configure the shared identity

Set plugin options for the site brand and homepage:

```yaml
plugins:
  - search
  - paperterminal:
      brand: P4ware
      mark: p4/
      tagline: FIELD GUIDE
      palette:
        accent: "#286D7F"
        light:
          background: "#F7F6F1"
          surface: "#FFFFFF"
          surface_alt: "#EFEEE7"
          text: "#233238"
          muted: "#5C6A6E"
          line: "#D8DEDB"
          control: "#7D8B89"
        dark:
          background: "#11191D"
          surface: "#172328"
          surface_alt: "#1D2B30"
          text: "#E8EFEC"
          muted: "#A4B1B0"
          line: "#34444A"
          control: "#6A777B"
      default_scheme: system
      audiences:
        - name: Device users
          description: Set up, use, and troubleshoot the device.
          links:
            - label: Your first hour
              page: tutorials/first-hour.md
        - name: Contributors
          description: Build the firmware and add a feature.
          links:
            - label: Build and flash
              page: how-to/build-and-flash.md
```

Palette values must be six-digit hexadecimal colors. Omitted palette values use
the defaults shown above. Check the contrast of accent text against both
surfaces before publishing.

Each homepage link must point to a Markdown page included in MkDocs navigation.
The theme resolves it to the correct output URL, including when directory URLs
are enabled. `brand` defaults to `site_name`; `mark` defaults to initials from
the site name.

`default_scheme` accepts `system`, `light`, or `dark`. Readers can change the
theme, and their choice is kept in local storage.

## Run the example

```sh
mkdocs serve -f example/mkdocs.yml
```

The example shows the two homepage paths, nested Diataxis navigation, article
contents, code, tables, and search.

## Extend the theme

MkDocs `custom_dir` can override `main.html`, `home.html`, or the stylesheet.
Keep project-specific demonstrations and hardware controls in those overrides;
the shared package owns the page shell, reading styles, navigation, search, and
responsive behavior.
