"""MkDocs plugin for validated Paper Terminal settings and homepage paths."""

from __future__ import annotations

import copy
import re
from pathlib import PurePosixPath

from mkdocs.config import config_options as c
from mkdocs.config.base import Config
from mkdocs.exceptions import PluginError
from mkdocs.plugins import BasePlugin


DEFAULT_ACCENT = "#286D7F"
ACCENT_PATTERN = re.compile(r"#[0-9a-fA-F]{6}\Z")
DEFAULT_PALETTE = {
    "accent": DEFAULT_ACCENT,
    "light": {
        "background": "#F7F6F1",
        "surface": "#FFFFFF",
        "surface_alt": "#EFEEE7",
        "text": "#233238",
        "muted": "#5C6A6E",
        "line": "#D8DEDB",
        "control": "#7D8B89",
    },
    "dark": {
        "background": "#11191D",
        "surface": "#172328",
        "surface_alt": "#1D2B30",
        "text": "#E8EFEC",
        "muted": "#A4B1B0",
        "line": "#34444A",
        "control": "#6A777B",
    },
}


class PaperTerminalConfig(Config):
    """Validated options exposed under `plugins.paperterminal`."""

    brand = c.Type(str, default="")
    mark = c.Type(str, default="")
    tagline = c.Type(str, default="FIELD GUIDE")
    palette = c.Type(dict, default={})
    default_scheme = c.Choice(("system", "light", "dark"), default="system")
    audiences = c.ListOfItems(c.Type(dict), default=[])


class PaperTerminalPlugin(BasePlugin[PaperTerminalConfig]):
    """Validate palette and homepage settings for the Paper Terminal theme."""

    def on_config(self, config):
        if "search" not in config.plugins:
            raise PluginError(
                "Paper Terminal uses MkDocs search. Add `search` to the plugins list."
            )

        palette = self._normalize_palette(self.config["palette"])
        audiences = copy.deepcopy(self.config["audiences"])
        self._validate_audiences(audiences)
        settings = {
            "brand": self.config["brand"] or config.site_name,
            "mark": self.config["mark"] or self._make_mark(config.site_name),
            "tagline": self.config["tagline"],
            "palette": palette,
            "default_scheme": self.config["default_scheme"],
            "audiences": audiences,
        }
        config.extra["paperterminal"] = settings
        return config

    def on_nav(self, nav, *, config, files):
        settings = config.extra["paperterminal"]
        pages = {page.file.src_uri: page for page in nav.pages}
        for audience in settings["audiences"]:
            for item in audience["links"]:
                page = pages.get(item["page"])
                if page is None:
                    raise PluginError(
                        f"Paper Terminal homepage page {item['page']!r} "
                        "is not included in MkDocs navigation."
                    )
                item["target"] = page
        return nav

    def on_page_markdown(self, markdown, page, *, config, files):
        if not page.meta.get("summary"):
            summary = _summary(markdown)
            if summary:
                page.meta["summary"] = summary
        return markdown

    @staticmethod
    def _make_mark(name):
        words = re.findall(r"[A-Za-z0-9]+", name)
        if not words:
            return ">>"
        if len(words) == 1:
            return words[0][:2].lower()
        return "".join(word[0] for word in words[:2]).lower()

    @staticmethod
    def _normalize_palette(palette):
        if not isinstance(palette, dict):
            raise PluginError("Paper Terminal palette must be a mapping.")

        normalized = copy.deepcopy(DEFAULT_PALETTE)
        unknown = set(palette) - set(normalized)
        if unknown:
            names = ", ".join(sorted(map(str, unknown)))
            raise PluginError(f"Unknown Paper Terminal palette option(s): {names}.")

        for key, value in palette.items():
            if key == "accent":
                if not isinstance(value, str) or not ACCENT_PATTERN.fullmatch(value):
                    raise PluginError(
                        f"Paper Terminal palette accent must be a six-digit hex color, got {value!r}."
                    )
                normalized[key] = value.upper()
                continue

            if not isinstance(value, dict):
                raise PluginError(f"Paper Terminal palette {key!r} must be a mapping.")
            unknown_tokens = set(value) - set(normalized[key])
            if unknown_tokens:
                names = ", ".join(sorted(map(str, unknown_tokens)))
                raise PluginError(f"Unknown {key} palette token(s): {names}.")
            for token, color in value.items():
                if not isinstance(color, str) or not ACCENT_PATTERN.fullmatch(color):
                    raise PluginError(
                        f"Paper Terminal palette {key}.{token} must be a six-digit hex color."
                    )
                normalized[key][token] = color.upper()
        PaperTerminalPlugin._validate_contrast(normalized)
        return normalized

    @staticmethod
    def _validate_contrast(palette):
        for mode in ("light", "dark"):
            colors = palette[mode]
            surfaces = (colors["background"], colors["surface"], colors["surface_alt"])
            for token in ("text", "muted"):
                for surface in surfaces:
                    if _contrast(colors[token], surface) < 4.5:
                        raise PluginError(
                            f"Paper Terminal palette {mode}.{token} needs 4.5:1 contrast "
                            f"against its {mode} surfaces."
                        )
            for surface in surfaces:
                if _contrast(colors["control"], surface) < 3:
                    raise PluginError(
                        f"Paper Terminal palette {mode}.control needs 3:1 contrast "
                        f"against its {mode} surfaces."
                    )

        light_surfaces = (
            palette["light"]["background"],
            palette["light"]["surface"],
            palette["light"]["surface_alt"],
        )
        for surface in light_surfaces:
            if _contrast(palette["accent"], surface) < 4.5:
                raise PluginError(
                    "Paper Terminal palette accent needs 4.5:1 contrast against light surfaces."
                )
        if _contrast("#FFFFFF", palette["accent"]) < 4.5:
            raise PluginError(
                "Paper Terminal palette accent needs 4.5:1 contrast with its light-mode action label."
            )

        dark_accent = _mix_with_white(palette["accent"], 0.52)
        dark_action = _mix_with_white(palette["accent"], 0.42)
        for surface in (
            palette["dark"]["background"],
            palette["dark"]["surface"],
            palette["dark"]["surface_alt"],
        ):
            if _contrast(dark_accent, surface) < 4.5:
                raise PluginError(
                    "Paper Terminal's dark-mode accent needs 4.5:1 contrast against dark surfaces."
                )
        if _contrast(dark_action, "#122025") < 4.5:
            raise PluginError(
                "Paper Terminal's dark-mode action color needs 4.5:1 contrast with its label."
            )

    @staticmethod
    def _validate_audiences(audiences):
        if not isinstance(audiences, list):
            raise PluginError("Paper Terminal audiences must be a list.")

        for position, audience in enumerate(audiences, 1):
            label = f"audiences[{position - 1}]"
            if not isinstance(audience, dict):
                raise PluginError(f"{label} must be a mapping.")
            if not isinstance(audience.get("name"), str) or not audience["name"].strip():
                raise PluginError(f"{label}.name must be a non-empty string.")
            if not isinstance(audience.get("description", ""), str):
                raise PluginError(f"{label}.description must be a string.")
            links = audience.get("links")
            if not isinstance(links, list) or not links:
                raise PluginError(f"{label}.links must contain at least one page.")

            for link_position, item in enumerate(links, 1):
                link_label = f"{label}.links[{link_position - 1}]"
                if not isinstance(item, dict):
                    raise PluginError(f"{link_label} must be a mapping.")
                page = item.get("page")
                if not isinstance(page, str) or not page.strip():
                    raise PluginError(f"{link_label}.page must be a docs-relative path.")
                path = PurePosixPath(page)
                if path.is_absolute() or ".." in path.parts:
                    raise PluginError(f"{link_label}.page must stay inside the docs folder.")
                if "label" in item and not isinstance(item["label"], str):
                    raise PluginError(f"{link_label}.label must be a string.")


def _summary(markdown):
    """Return a short plain-text summary from the first prose paragraph."""
    for block in markdown.split("\n\n"):
        text = block.strip()
        if (
            not text
            or text.startswith(("#", ">", "```", "|", "<"))
            or re.match(r"[-*+]\s|\d+\.\s", text)
        ):
            continue
        text = re.sub(r"!\[([^\]]*)\]\([^)]+\)", r"\1", text)
        text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
        text = re.sub(r"[`*_~]", "", text)
        text = re.sub(r"\s+", " ", text).strip()
        sentence = re.split(r"(?<=[.!?])\s", text, maxsplit=1)[0]
        return sentence[:240].rstrip()
    return ""


def _luminance(color):
    channels = [int(color[index:index + 2], 16) / 255 for index in (1, 3, 5)]
    linear = [
        channel / 12.92 if channel <= 0.04045 else ((channel + 0.055) / 1.055) ** 2.4
        for channel in channels
    ]
    return sum(channel * weight for channel, weight in zip(linear, (0.2126, 0.7152, 0.0722)))


def _contrast(first, second):
    light, dark = sorted((_luminance(first), _luminance(second)), reverse=True)
    return (light + 0.05) / (dark + 0.05)


def _mix_with_white(color, amount):
    """Mix a color with a given proportion of white, matching CSS color-mix."""
    channels = [int(color[index:index + 2], 16) for index in (1, 3, 5)]
    mixed = [round(channel + (255 - channel) * amount) for channel in channels]
    return "#" + "".join(f"{channel:02X}" for channel in mixed)
