# Paper Terminal configuration

Set these options under the `paperterminal` plugin in `mkdocs.yml`.

## Plugin options

| Option | Type | Default | Description |
| --- | --- | --- | --- |
| `brand` | string | `site_name` | Name in the navigation rail. |
| `mark` | string | Initials from `site_name` | Short mark beside the brand. |
| `tagline` | string | `FIELD GUIDE` | Small label beneath the brand. |
| `default_scheme` | `system`, `light`, or `dark` | `system` | Initial color scheme. Readers can change it. |
| `palette` | mapping | Built-in palette | Accent and light/dark color tokens. |
| `audiences` | list of mappings | `[]` | Homepage entry paths. |

## Palette tokens

Every color uses six-digit hexadecimal notation.

### Shared

| Token | Default | Description |
| --- | --- | --- |
| `accent` | `#286D7F` | Shared project and portfolio accent. |

### Light and dark

| Token | Light default | Dark default | Description |
| --- | --- | --- | --- |
| `background` | `#F7F6F1` | `#11191D` | Page background. |
| `surface` | `#FFFFFF` | `#172328` | Cards, navigation, and code panels. |
| `surface_alt` | `#EFEEE7` | `#1D2B30` | Subtle control and table background. |
| `text` | `#233238` | `#E8EFEC` | Main text. |
| `muted` | `#5C6A6E` | `#A4B1B0` | Supporting text. |
| `line` | `#D8DEDB` | `#34444A` | Section dividers and subtle grouping. |
| `control` | `#7D8B89` | `#6A777B` | Input borders and interactive outlines. |

The plugin requires 4.5:1 contrast for text and link colors. Control outlines
must meet 3:1 contrast against their surfaces.

## Audience entry

Each `audiences` item requires a `name` and at least one `links` entry.
`description` and link `label` are optional.

```yaml
audiences:
  - name: Device users
    description: Set up and use the hardware.
    links:
      - label: Get started
        page: tutorials/first-hour.md
```

`page` is relative to `docs_dir` and must resolve to a page in the MkDocs
navigation.
