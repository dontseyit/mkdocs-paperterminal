# Configure the Paper Terminal palette

Use the `palette` option under `plugins.paperterminal` to set the portfolio
accent and adjust the light and dark neutral colors.

## Set the shared accent

Add a six-digit hexadecimal accent to `mkdocs.yml`:

```yaml
plugins:
  - search
  - paperterminal:
      palette:
        accent: "#286D7F"
```

The accent appears on links, selected navigation, focus indicators, and action
labels. Check its contrast against both the light and dark backgrounds before
publishing.

## Override neutral colors

Set any of the documented palette tokens. Unset tokens keep their defaults:

```yaml
plugins:
  - search
  - paperterminal:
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
```

Each color must use the `#RRGGBB` form. The plugin checks text and accent
contrast against backgrounds, then checks control outlines. Unknown or
inaccessible palette values stop the build with an error.

## Keep one identity across projects

Use the same accent and neutral values in each project's MkDocs configuration.
Set the project name and mark separately so every site keeps its own identity.

Refer to the [configuration reference](../reference/configuration.md) for all
palette tokens.
